# thyroid-ultrasound-report-rag

## Português

### Visão geral
Este projeto implementa um **assistente de laudo de ultrassom de tireoide com RAG e lógica clínica baseada em ACR TI-RADS**, desenhado para gerar uma **minuta de laudo pronta para revisão médica**.

O sistema combina duas capacidades principais:

1. **scoring estruturado do nódulo**
   - pontuação TI-RADS
   - categoria de risco
   - recomendação baseada em tamanho

2. **recuperação de contexto clínico**
   - casos semelhantes
   - templates de laudo
   - diretrizes curtas de reporting

Na prática, ele recebe achados estruturados do nódulo, calcula o risco, recupera casos comparáveis e gera um texto clínico consistente em:
- `technique`
- `findings`
- `impression`

O projeto foi desenhado para ser:
- **reproduzível localmente**
- **explicável**
- **clinicamente conservador**
- **evolutivo para multimodalidade**

O objetivo não é substituir o radiologista. O objetivo é:
- padronizar a redação;
- reduzir tempo de laudo;
- apoiar decisões de wording e recomendação;
- manter o médico no loop.

---

### Problema que o projeto resolve
Laudos de ultrassom de tireoide exigem consistência entre:
- achados estruturados do nódulo;
- categoria de risco;
- recomendação por tamanho;
- linguagem final do laudo.

Na prática, isso gera algumas dores comuns:
- variação de redação entre profissionais;
- inconsistência entre achado e impressão;
- perda de tempo para redigir laudos padronizados;
- dificuldade de reaproveitar linguagem de casos semelhantes;
- necessidade de explicar de forma clara por que o nódulo foi classificado como `TR3`, `TR4` ou `TR5`.

Este projeto resolve esse espaço com uma arquitetura híbrida:
- **lógica clínica determinística** para TI-RADS
- **RAG textual** para apoiar a montagem da minuta

Em termos de produto, ele responde à pergunta:

**“Dado um conjunto estruturado de características de um nódulo tireoidiano, como calcular o TI-RADS, recuperar exemplos semelhantes e gerar uma minuta de laudo clinicamente coerente para o médico apenas revisar?”**

---

### Base pública recomendada
A base pública mais aderente para esse tipo de projeto é a **Thyroid Ultrasound-Image Dataset** descrita por Sharifi et al.

#### Por que ela é a melhor escolha para este caso
Ela inclui:
- imagens de ultrassom de tireoide;
- ROI dos nódulos;
- **features ACR TI-RADS fornecidas por especialistas em XML**;
- agrupamento TI-RADS.

Isso é especialmente importante porque o projeto não precisa apenas de imagem. Ele precisa de:
- achados estruturados;
- atributos padronizados;
- sinal clínico/radiológico próximo do workflow real;
- possibilidade de conectar imagem, scoring e laudo.

#### Referências
- [Thyroid Ultrasound-Image Dataset](https://journals.sagepub.com/doi/10.3233/SHTI220482)
- [ACR TI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS)

#### Nota importante sobre o runtime do repositório
Este repositório **não distribui a base pública completa**. Em vez disso, ele usa uma **amostra local `TI-RADS style`**, criada para:
- manter o projeto leve;
- permitir execução imediata no GitHub;
- preservar reprodutibilidade completa do pipeline.

O mapeamento da base pública recomendada está documentado em [public_dataset_reference.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/data/raw/public_dataset_reference.json).

---

### Caminho de evolução
Para evoluir a parte visual e multimodal do projeto, as melhores trilhas são:
- `TN3K`
- `DDTI`

#### Papel desses datasets no roadmap
- **TN3K**
  - nódulos tireoidianos com foco forte em segmentação/visão
- **DDTI**
  - dataset de ultrassom de tireoide com anotação útil para a camada visual

Esses datasets são ideais para expandir o projeto em:
- segmentação automática do nódulo;
- classificação visual auxiliar;
- retrieval multimodal imagem + estruturação clínica;
- extração automatizada de atributos do nódulo antes da geração do laudo.

Ou seja:
- a base recomendada atual é melhor para o **MVP clínico estruturado**
- TN3K/DDTI são melhores para a **evolução multimodal**

---

### Arquitetura do projeto

#### 1. Camada de entrada estruturada
O sistema recebe os principais atributos usados em reporting de nódulos tireoidianos:
- `indication`
- `laterality`
- `location`
- `max_size_mm`
- `composition`
- `echogenicity`
- `shape`
- `margin`
- `echogenic_foci`
- `extra_notes`

Essa escolha é importante porque aproxima o projeto de um fluxo real de ultrassom, no qual:
- parte do achado já pode vir estruturada;
- o médico ou o sistema visual preenchem os atributos;
- o pipeline transforma isso em categoria e texto clínico.

#### 2. Motor TI-RADS determinístico
Arquivo principal: [tirads.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/tirads.py)

Essa camada implementa:
- mapeamento atributo -> pontos;
- cálculo da pontuação total;
- conversão da pontuação em categoria;
- recomendação baseada em categoria e maior diâmetro.

#### Pontuação implementada
O projeto modela:
- `composition`
- `echogenicity`
- `shape`
- `margin`
- `echogenic_foci`

Isso torna a parte mais sensível do raciocínio:
- **auditável**
- **determinística**
- **fácil de validar em teste**

Esse ponto é muito forte em saúde, porque reduz a necessidade de delegar ao modelo generativo uma decisão que pode ser tratada por regra clínica explícita.

#### 3. Corpus clínico local e knowledge base
Arquivo principal: [data_factory.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/data_factory.py)

Essa camada cria dois conjuntos:

##### A. Casos locais `TI-RADS style`
Cada caso inclui:
- atributos estruturados;
- `findings`
- `impression`
- `recommendation`
- `tirads_points`
- `tirads_category`

##### B. Base de conhecimento curta
Inclui:
- estrutura de laudo;
- wording de nódulo suspeito;
- wording de nódulo benigno;
- separação entre classificação e recomendação.

Isso dá ao projeto uma arquitetura híbrida de RAG:
- **case-based retrieval**
- **template/guideline retrieval**

#### 4. Camada de retrieval
Arquivo principal: [retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/retrieval.py)

O índice textual é construído com:
- `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))`
- `cosine_similarity`

##### Espaço de busca
Cada documento indexado mistura:
- indicação clínica;
- lateralidade;
- localização;
- composição;
- ecogenicidade;
- shape;
- margin;
- echogenic foci;
- texto de `findings`;
- texto de `impression`;
- texto de `recommendation`;
- categoria TI-RADS.

Esse desenho é melhor do que usar só o laudo final, porque aproxima o retrieval de:
- achado estruturado;
- linguagem clínica;
- recomendação final.

#### Tipos de documento recuperados
- `case`
  - exemplos históricos locais no estilo do exame
- `knowledge`
  - snippets de template/guideline

Isso permite que a minuta final seja influenciada por:
- semelhança com casos
- consistência com boas práticas de redação

#### 5. Geração da minuta
Arquivo principal: [generation.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/generation.py)

A geração combina:
- o resultado do motor TI-RADS;
- o melhor caso semelhante;
- os padrões mais frequentes entre os top casos recuperados.

##### Estratégia atual
Nesta versão, o projeto **não chama um LLM remoto**. A geração é uma forma de:
- **template-assisted drafting**
- orientada por retrieval
- com lógica clínica determinística no centro

Isso tem vantagens importantes:
- execução totalmente reproduzível;
- comportamento previsível;
- base sólida antes de introduzir uma camada generativa mais aberta.

##### Saída gerada
O sistema monta:
- `technique`
- `findings`
- `impression`

e também retorna:
- confiança
- casos de referência
- padrões sugeridos
- evidências recuperadas

#### 6. Orquestração
Arquivo principal: [pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/pipeline.py)

O pipeline:
1. recebe a entrada estruturada
2. calcula a pontuação TI-RADS
3. determina categoria e recomendação por tamanho
4. constrói consulta expandida para o retriever
5. recupera casos e conhecimento
6. gera a minuta final

O contrato da saída inclui:
- `dataset_source`
- `public_dataset_reference`
- `case_count`
- `knowledge_doc_count`
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`
- `retrieved_count`
- `confidence`
- `best_similarity`
- `draft_report`
- `suggested_patterns`
- `reference_case_ids`
- `recommendation`
- `evidence`

---

### Estratégia de RAG usada neste projeto
Este projeto usa um RAG **orientado a achados estruturados e decisão clínica**.

#### Input
- instrução clínica
- atributos do nódulo
- observações adicionais

#### Retrieval
- consulta textual expandida com:
  - atributos TI-RADS
  - localização
  - laterality
  - recomendação esperada

#### Augmentation
- recuperação de casos mais próximos
- recuperação de templates/guidelines
- uso do caso principal como âncora de redação

#### Generation
- composição de minuta clínica coerente com:
  - pontos
  - categoria
  - tamanho
  - contexto semelhante recuperado

#### Human review
- recomendação explícita de revisão médica
- evidências retornadas para suporte

Esse design é particularmente adequado para saúde porque:
- a parte regulada/estruturada fica em regra;
- a parte textual se beneficia de exemplos;
- o sistema continua explicável.

---

### Contrato técnico da saída
O objeto `draft_report` segue a estrutura:

```json
{
  "technique": "Targeted thyroid ultrasound performed.",
  "findings": "...",
  "impression": "..."
}
```

#### Semântica dos campos
- `technique`
  descreve o tipo de exame realizado
- `findings`
  detalha os achados ultrassonográficos do nódulo
- `impression`
  resume a classificação e a recomendação principal

Além disso, o pipeline devolve componentes auxiliares críticos:
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`

Isso torna a minuta:
- explicável;
- testável;
- fácil de integrar em uma futura UI de aprovação.

---

### Interfaces

#### API
Arquivo: [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/app.py)

Endpoints:
- `GET /health`
- `POST /draft-report`

Payload esperado:

```json
{
  "indication": "Palpable thyroid nodule",
  "laterality": "right",
  "location": "mid pole",
  "max_size_mm": 22,
  "composition": "solid_or_almost_solid",
  "echogenicity": "hypoechoic",
  "shape": "wider_than_tall",
  "margin": "smooth_or_ill_defined",
  "echogenic_foci": "punctate_echogenic_foci",
  "extra_notes": "No suspicious lymph node described",
  "top_k": 5
}
```

#### Streamlit demo
Arquivo: [streamlit_app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/streamlit_app.py)

A demo expõe:
- formulário estruturado do nódulo;
- geração da minuta;
- categoria TI-RADS;
- pontuação;
- recomendação;
- evidências recuperadas.

---

### Ferramentas e bibliotecas

#### Runtime principal
- `Python`
- `scikit-learn`
- `FastAPI`
- `Streamlit`
- `pydantic`

#### Componentes usados do scikit-learn
- `TfidfVectorizer`
  - indexação textual com unigramas e bigramas
- `cosine_similarity`
  - ranking dos documentos recuperados

#### Standard library relevante
- `json`
- `pathlib`
- `dataclasses`
- `typing`
- `collections.Counter`

#### Testes
- `unittest`

---

### Como executar
```bash
python3 main.py
python3 -m unittest discover -s tests -v
streamlit run streamlit_app.py
uvicorn app:app --reload
```

---

### Resultado atual do exemplo padrão
O exemplo principal do projeto produz:

- `dataset_source = thyroid_ultrasound_tirads_style_local_sample`
- `tirads_points = 7`
- `tirads_category = TR5`
- `size_based_recommendation = Consider FNA threshold met for TR5 based on size.`
- `best_similarity = 0.6704`
- `confidence = high`

Impressão esperada:

```text
Right mid pole thyroid nodule, ACR TI-RADS TR5 (7 points). Consider FNA threshold met for TR5 based on size.
```

Isso mostra que o pipeline:
- calcula corretamente a categoria;
- recupera casos coerentes;
- gera uma impressão alinhada com achado, risco e tamanho.

---

### Validação
O projeto foi validado com:

```bash
python3 main.py
python3 -m unittest discover -s tests -v
python3 -m py_compile main.py app.py streamlit_app.py src/tirads.py src/data_factory.py src/retrieval.py src/generation.py src/pipeline.py tests/test_project.py
```

Testes cobertos em [test_project.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/tests/test_project.py):
- cálculo de pontuação de caso altamente suspeito;
- lógica de recomendação por tamanho;
- coerência da saída do pipeline para caso `TR5`.

---

### Limitações atuais
Este MVP ainda tem limites importantes:

- não realiza segmentação automática do nódulo;
- não extrai atributos diretamente da imagem;
- não usa embeddings médicos ou encoders multimodais;
- não faz parsing de laudos reais;
- usa corpus local inspirado em base pública;
- não substitui revisão médica.

Portanto, este repositório é melhor entendido como:

**um MVP de arquitetura clínica para geração assistida de laudo, não um sistema diagnóstico final.**

---

### Próximos passos técnicos recomendados
1. Integrar embeddings médicos ou multimodais.
2. Adicionar camada visual com `MONAI` ou `PyTorch`.
3. Separar índices para:
   - casos históricos
   - guidelines
   - templates institucionais
4. Extrair automaticamente atributos do nódulo a partir da imagem.
5. Adicionar verificações de segurança:
   - inconsistência entre achado e impressão
   - recomendação incompatível com categoria/tamanho
   - ausência de campos obrigatórios
6. Criar editor clínico com aprovação e histórico.

---

### Como defender este projeto em entrevista
Uma síntese forte seria:

> Construí um assistente de laudo de ultrassom de tireoide que combina lógica clínica determinística baseada em ACR TI-RADS com um pipeline de RAG. O sistema recebe os atributos estruturados do nódulo, calcula a pontuação e categoria, recupera casos e templates semelhantes e gera uma minuta de laudo pronta para revisão médica. O MVP é local e reproduzível, mas foi desenhado para evoluir para uma versão multimodal com datasets públicos como TN3K e DDTI.

---

## English

### Overview
This repository implements a **thyroid ultrasound report assistant with RAG and ACR TI-RADS-based clinical logic**, designed to generate a **draft report ready for physician review**.

The system combines two main capabilities:

1. **structured nodule scoring**
   - TI-RADS point calculation
   - risk category assignment
   - size-based recommendation

2. **clinical context retrieval**
   - similar historical cases
   - reporting templates
   - short guideline snippets

In practice, the repository takes structured thyroid nodule findings, computes risk, retrieves comparable cases, and generates clinically consistent:
- `technique`
- `findings`
- `impression`

The project is intentionally:
- **locally reproducible**
- **explainable**
- **clinically conservative**
- **ready to evolve toward multimodality**

The goal is not to replace the radiologist. The goal is to:
- standardize wording;
- reduce reporting time;
- support risk classification wording;
- keep the physician in the loop.

---

### Problem statement
Thyroid ultrasound reporting requires consistency across:
- structured sonographic findings;
- risk category assignment;
- size-based recommendation;
- final reporting language.

In real workflows, this creates common problems:
- wording variability across physicians;
- mismatch between findings and impression;
- time spent drafting repetitive reports;
- limited reuse of similar prior-case language;
- the need to clearly justify why a nodule was classified as `TR3`, `TR4`, or `TR5`.

This project addresses that space through a hybrid architecture:
- **deterministic clinical logic** for TI-RADS
- **textual RAG** for draft support

In product terms, it answers:

**“Given a structured set of thyroid nodule characteristics, how can we compute TI-RADS, retrieve similar cases, and generate a clinically coherent draft report for physician approval?”**

---

### Recommended public dataset
The most relevant public dataset for this use case is the **Thyroid Ultrasound-Image Dataset** described by Sharifi et al.

#### Why it is the best fit here
It includes:
- thyroid ultrasound images;
- nodule ROI;
- **expert-provided ACR TI-RADS features in XML**;
- TI-RADS grouping.

That matters because this project does not need only imaging. It needs:
- structured findings;
- standardized attributes;
- clinically meaningful risk signals;
- proximity to real reporting workflows.

#### References
- [Thyroid Ultrasound-Image Dataset](https://journals.sagepub.com/doi/10.3233/SHTI220482)
- [ACR TI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS)

#### Important runtime note
This repository does **not** redistribute the full public dataset. Instead, it uses a **local TI-RADS-style sample corpus** so the project stays:
- lightweight;
- executable out of the box;
- fully reproducible in GitHub.

The mapping to the recommended public dataset is documented in [public_dataset_reference.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/data/raw/public_dataset_reference.json).

---

### Upgrade path
For visual and multimodal expansion, the strongest paths are:
- `TN3K`
- `DDTI`

#### Role of these datasets in the roadmap
- **TN3K**
  - strong thyroid nodule dataset for vision-heavy segmentation tasks
- **DDTI**
  - annotated thyroid ultrasound dataset useful for imaging-side experiments

These are ideal for expanding into:
- automated nodule segmentation;
- auxiliary visual classification;
- multimodal image + structured finding retrieval;
- automated attribute extraction before draft generation.

So:
- the current recommended dataset is better for the **structured clinical MVP**
- TN3K/DDTI are better for the **future multimodal layer**

---

### Project architecture

#### 1. Structured input layer
The system receives the main attributes used in thyroid nodule reporting:
- `indication`
- `laterality`
- `location`
- `max_size_mm`
- `composition`
- `echogenicity`
- `shape`
- `margin`
- `echogenic_foci`
- `extra_notes`

This is an important design choice because it mirrors realistic ultrasound workflows where:
- part of the exam may already be structured;
- physicians or upstream visual systems populate the attributes;
- the downstream pipeline converts those attributes into risk classification and reporting text.

#### 2. Deterministic TI-RADS engine
Primary file: [tirads.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/tirads.py)

This layer implements:
- feature-to-points mapping;
- total point calculation;
- category assignment;
- category/size-based recommendation logic.

#### Scoring dimensions implemented
The project explicitly models:
- `composition`
- `echogenicity`
- `shape`
- `margin`
- `echogenic_foci`

That makes the most clinically sensitive reasoning:
- **auditable**
- **deterministic**
- **easy to test**

This is particularly strong for healthcare use cases because it avoids delegating structured risk scoring to an unconstrained generative component.

#### 3. Local clinical corpus and knowledge base
Primary file: [data_factory.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/data_factory.py)

This layer creates two groups:

##### A. Local `TI-RADS style` cases
Each case includes:
- structured attributes;
- `findings`
- `impression`
- `recommendation`
- `tirads_points`
- `tirads_category`

##### B. Lightweight knowledge base
It includes:
- report structure guidance;
- suspicious nodule wording;
- benign nodule wording;
- classification vs management phrasing.

This gives the project a hybrid RAG architecture:
- **case-based retrieval**
- **template/guideline retrieval**

#### 4. Retrieval layer
Primary file: [retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/retrieval.py)

The textual index is built with:
- `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))`
- `cosine_similarity`

##### Retrieval space
Each indexed document mixes:
- clinical indication;
- laterality;
- location;
- composition;
- echogenicity;
- shape;
- margin;
- echogenic foci;
- `findings`;
- `impression`;
- `recommendation`;
- TI-RADS category.

This is stronger than indexing only the final report because it ties retrieval to:
- structured attributes;
- report language;
- downstream management wording.

#### Retrieved document types
- `case`
  - historical local examples
- `knowledge`
  - template/guideline snippets

This allows the final draft to be informed by:
- case similarity
- reporting best practices

#### 5. Draft generation layer
Primary file: [generation.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/generation.py)

Generation combines:
- the deterministic TI-RADS result;
- the highest-ranked similar case;
- the most frequent structured patterns from top retrieved cases.

##### Current generation strategy
This version does **not** call a remote LLM. It uses:
- **template-assisted drafting**
- guided by retrieval
- anchored in deterministic clinical logic

This has important advantages:
- full reproducibility;
- predictable behavior;
- a solid foundation before adding a more open-ended generative layer.

##### Generated output
The system builds:
- `technique`
- `findings`
- `impression`

and also returns:
- confidence
- reference cases
- suggested patterns
- supporting evidence

#### 6. Orchestration layer
Primary file: [pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/pipeline.py)

The pipeline:
1. accepts structured input
2. computes TI-RADS points
3. derives category and size-based recommendation
4. builds the expanded retrieval query
5. retrieves cases and knowledge snippets
6. assembles the final draft

The output contract includes:
- `dataset_source`
- `public_dataset_reference`
- `case_count`
- `knowledge_doc_count`
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`
- `retrieved_count`
- `confidence`
- `best_similarity`
- `draft_report`
- `suggested_patterns`
- `reference_case_ids`
- `recommendation`
- `evidence`

---

### RAG strategy used in this repository
This repository uses a **structured-finding-driven clinical RAG pattern**.

#### Input
- clinical instruction
- nodule attributes
- additional notes

#### Retrieval
- expanded textual query built from:
  - TI-RADS attributes
  - location
  - laterality
  - expected management context

#### Augmentation
- retrieval of nearest cases
- retrieval of guideline/template snippets
- use of the top case as the report anchor

#### Generation
- assembly of a report draft consistent with:
  - points
  - category
  - size
  - retrieved similar context

#### Human review
- explicit physician-review messaging
- evidence surfaced for support

This design is particularly suitable for healthcare because:
- the regulated/structured logic stays rule-based;
- the textual layer benefits from retrieval;
- the system remains explainable.

---

### Technical output contract
The `draft_report` object follows this structure:

```json
{
  "technique": "Targeted thyroid ultrasound performed.",
  "findings": "...",
  "impression": "..."
}
```

#### Field semantics
- `technique`
  describes the type of exam performed
- `findings`
  contains the sonographic nodule description
- `impression`
  summarizes the risk category and main management wording

The pipeline also returns critical structured outputs:
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`

That makes the draft:
- explainable;
- testable;
- easy to integrate into a future approval UI.

---

### Interfaces

#### API
File: [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/app.py)

Endpoints:
- `GET /health`
- `POST /draft-report`

Expected payload:

```json
{
  "indication": "Palpable thyroid nodule",
  "laterality": "right",
  "location": "mid pole",
  "max_size_mm": 22,
  "composition": "solid_or_almost_solid",
  "echogenicity": "hypoechoic",
  "shape": "wider_than_tall",
  "margin": "smooth_or_ill_defined",
  "echogenic_foci": "punctate_echogenic_foci",
  "extra_notes": "No suspicious lymph node described",
  "top_k": 5
}
```

#### Streamlit demo
File: [streamlit_app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/streamlit_app.py)

The demo exposes:
- structured nodule form entry;
- report draft generation;
- TI-RADS category;
- points;
- recommendation;
- retrieved evidence.

---

### Tools and libraries

#### Main runtime
- `Python`
- `scikit-learn`
- `FastAPI`
- `Streamlit`
- `pydantic`

#### scikit-learn components used
- `TfidfVectorizer`
  - unigram/bigram textual indexing
- `cosine_similarity`
  - retrieved document ranking

#### Relevant standard library modules
- `json`
- `pathlib`
- `dataclasses`
- `typing`
- `collections.Counter`

#### Testing
- `unittest`

---

### Run
```bash
python3 main.py
python3 -m unittest discover -s tests -v
streamlit run streamlit_app.py
uvicorn app:app --reload
```

---

### Current default example output
The primary example currently produces:

- `dataset_source = thyroid_ultrasound_tirads_style_local_sample`
- `tirads_points = 7`
- `tirads_category = TR5`
- `size_based_recommendation = Consider FNA threshold met for TR5 based on size.`
- `best_similarity = 0.6704`
- `confidence = high`

Expected impression:

```text
Right mid pole thyroid nodule, ACR TI-RADS TR5 (7 points). Consider FNA threshold met for TR5 based on size.
```

This shows that the pipeline:
- computes the category correctly;
- retrieves coherent comparison cases;
- generates an impression aligned with findings, risk, and size.

---

### Validation
The repository was validated with:

```bash
python3 main.py
python3 -m unittest discover -s tests -v
python3 -m py_compile main.py app.py streamlit_app.py src/tirads.py src/data_factory.py src/retrieval.py src/generation.py src/pipeline.py tests/test_project.py
```

Tests covered in [test_project.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/tests/test_project.py):
- high-risk TI-RADS point calculation;
- size-threshold recommendation logic;
- output coherence for a `TR5` example case.

---

### Current limitations
This MVP still has important limitations:

- no automatic nodule segmentation;
- no direct attribute extraction from the image;
- no medical embeddings or multimodal encoders;
- no parsing of real historical reports;
- local corpus inspired by public datasets;
- no replacement for physician review.

So this repository should be understood as:

**a clinical AI architecture MVP for assisted reporting, not a production diagnostic system.**

---

### Recommended next technical steps
1. Add medical or multimodal embeddings.
2. Add a visual layer with `MONAI` or `PyTorch`.
3. Separate retrieval indices for:
   - historical cases
   - guidelines
   - institutional templates
4. Automatically extract nodule attributes from image inputs.
5. Add safety checks for:
   - findings/impression inconsistency
   - recommendation/category mismatch
   - missing required structured fields
6. Build a physician approval UI with editing and version history.

---

### How to position this project in an interview
A strong summary would be:

> I built a thyroid ultrasound reporting assistant that combines deterministic ACR TI-RADS clinical logic with a RAG pipeline. The system takes structured nodule attributes, computes points and category, retrieves similar cases and templates, and generates a report draft ready for physician review. The MVP is fully local and reproducible, but it is designed to evolve toward a multimodal version using public datasets such as TN3K and DDTI.
