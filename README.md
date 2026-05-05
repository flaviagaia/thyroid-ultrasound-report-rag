# thyroid-ultrasound-report-rag

## Português

### Visão geral
Este projeto implementa um **assistente de laudo de ultrassom de tireoide com RAG e scoring TI-RADS**, desenhado para gerar uma **minuta de laudo pronta para revisão médica**.

O sistema recebe achados estruturados do nódulo, calcula automaticamente:
- pontuação TI-RADS;
- categoria de risco;
- recomendação baseada em tamanho;

e, em paralelo, usa recuperação de casos semelhantes e templates de conhecimento para montar um texto clínico consistente em:
- `technique`
- `findings`
- `impression`

O objetivo não é substituir o radiologista. O objetivo é **padronizar a redação, acelerar a produção do laudo e manter o médico no loop**.

### Base pública recomendada
A base pública mais aderente para esse tipo de projeto é a **Thyroid Ultrasound-Image Dataset** descrita por Sharifi et al., porque ela traz:
- imagens de ultrassom de tireoide;
- ROI do nódulo;
- **features ACR TI-RADS fornecidas por especialistas em XML**;
- categorização em grupos TI-RADS.

Referências:
- [Thyroid Ultrasound-Image Dataset](https://journals.sagepub.com/doi/10.3233/SHTI220482)
- [ACR TI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS)

### Por que essa base foi escolhida
Para um sistema de **RAG + geração de laudo**, datasets apenas de segmentação não bastam. O projeto precisa de:
- achados estruturados;
- atributos TI-RADS;
- sinal de risco;
- proximidade com linguagem de laudo.

Por isso, essa base é mais útil que uma base puramente visual.

### Caminho de evolução
Como upgrade multimodal e visual:
- `TN3K`
- `DDTI`

Essas bases são ótimas para evoluir a parte de:
- segmentação automática do nódulo;
- detecção visual;
- retrieval multimodal imagem + achados.

### Arquitetura
#### 1. Entrada estruturada
O sistema recebe:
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

#### 2. Motor TI-RADS
Em [tirads.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/tirads.py), o projeto implementa:
- mapeamento de pontos por atributo;
- cálculo da pontuação total;
- conversão para categoria;
- recomendação por categoria e tamanho.

#### 3. Corpus e knowledge base
Em [data_factory.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/data_factory.py), o projeto cria:
- casos locais `TI-RADS style`;
- base de conhecimento com templates e guidelines;
- referência formal à base pública.

#### 4. Retrieval
Em [retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/retrieval.py), cada caso e documento é indexado com:
- `TfidfVectorizer`
- `cosine_similarity`

O espaço de busca mistura:
- indicação clínica;
- localização;
- atributos TI-RADS;
- `findings`
- `impression`
- `recommendation`

#### 5. Geração da minuta
Em [generation.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/generation.py), o sistema:
- usa o scoring TI-RADS calculado em tempo real;
- recupera casos semelhantes;
- usa o melhor caso como âncora;
- monta `findings` e `impression`;
- devolve confiança, casos de referência e evidências.

#### 6. Orquestração
Em [pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/pipeline.py), o pipeline integra:
- entrada estruturada;
- scoring clínico;
- retrieval;
- minuta do laudo.

### Ferramentas e bibliotecas
- `Python`
- `scikit-learn`
  - `TfidfVectorizer`
  - `cosine_similarity`
- `FastAPI`
- `Streamlit`
- `pydantic`
- `unittest`

### Contrato da saída
O pipeline retorna:
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`
- `confidence`
- `best_similarity`
- `draft_report`
- `suggested_patterns`
- `reference_case_ids`
- `evidence`

### Interface
- API em [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/app.py)
- demo em [streamlit_app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/streamlit_app.py)

### Execução
```bash
python3 main.py
python3 -m unittest discover -s tests -v
streamlit run streamlit_app.py
uvicorn app:app --reload
```

### Limitações
- ainda não faz segmentação automática da imagem;
- usa corpus local inspirado em datasets públicos;
- não faz OCR nem parsing de laudo real;
- não substitui revisão médica.

### Próximos passos
- integração com embeddings médicos;
- módulo visual com `MONAI` ou `PyTorch`;
- retrieval multimodal;
- extração automática de atributos do nódulo;
- editor clínico com aprovação.

## English

### Overview
This repository implements a **thyroid ultrasound report assistant with RAG and TI-RADS scoring**, designed to generate a **draft report ready for physician review**.

The system receives structured thyroid nodule findings and automatically computes:
- TI-RADS points;
- TI-RADS category;
- size-based management recommendation;

while also retrieving similar cases and reporting templates to generate clinically consistent:
- `technique`
- `findings`
- `impression`

The goal is not to replace the radiologist. The goal is to **standardize wording, accelerate reporting, and keep the physician in the loop**.

### Recommended public dataset
The best public dataset for this kind of project is the **Thyroid Ultrasound-Image Dataset** described by Sharifi et al., because it includes:
- thyroid ultrasound images;
- nodule ROI;
- **expert-provided ACR TI-RADS features in XML**;
- TI-RADS grouping.

References:
- [Thyroid Ultrasound-Image Dataset](https://journals.sagepub.com/doi/10.3233/SHTI220482)
- [ACR TI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS)

### Why this dataset was selected
For a **RAG + report generation** system, segmentation-only datasets are not enough. The project needs:
- structured findings;
- TI-RADS attributes;
- risk signal;
- proximity to real reporting language.

That is why this dataset is more useful than a purely visual benchmark for the first version.

### Upgrade path
For a stronger multimodal imaging layer:
- `TN3K`
- `DDTI`

These datasets are excellent for:
- nodule segmentation;
- imaging-side detection;
- multimodal image + finding retrieval.

### Architecture
#### 1. Structured input
The system receives:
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

#### 2. TI-RADS engine
In [tirads.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/tirads.py), the repository implements:
- feature-to-points mapping;
- total score calculation;
- category assignment;
- category/size-based recommendation logic.

#### 3. Case corpus and knowledge base
In [data_factory.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/data_factory.py), the project builds:
- local `TI-RADS style` cases;
- a reporting knowledge base;
- a formal public dataset reference artifact.

#### 4. Retrieval
In [retrieval.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/retrieval.py), cases and knowledge documents are indexed with:
- `TfidfVectorizer`
- `cosine_similarity`

The retrieval space mixes:
- clinical indication;
- laterality and location;
- TI-RADS attributes;
- `findings`
- `impression`
- `recommendation`

#### 5. Draft generation
In [generation.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/generation.py), the system:
- uses real-time TI-RADS scoring;
- retrieves similar cases;
- uses the best case as a reporting anchor;
- builds `findings` and `impression`;
- returns confidence, reference cases, and supporting evidence.

#### 6. Orchestration
In [pipeline.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/src/pipeline.py), the pipeline combines:
- structured input;
- clinical scoring;
- retrieval;
- report drafting.

### Tools and libraries
- `Python`
- `scikit-learn`
  - `TfidfVectorizer`
  - `cosine_similarity`
- `FastAPI`
- `Streamlit`
- `pydantic`
- `unittest`

### Output contract
The pipeline returns:
- `tirads_points`
- `tirads_category`
- `size_based_recommendation`
- `confidence`
- `best_similarity`
- `draft_report`
- `suggested_patterns`
- `reference_case_ids`
- `evidence`

### Interfaces
- API in [app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/app.py)
- demo in [streamlit_app.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/thyroid-ultrasound-report-rag/streamlit_app.py)

### Run
```bash
python3 main.py
python3 -m unittest discover -s tests -v
streamlit run streamlit_app.py
uvicorn app:app --reload
```

### Limitations
- no automatic image segmentation yet;
- local corpus inspired by public datasets;
- no real report OCR/parsing;
- no replacement for physician review.

### Next steps
- medical embeddings;
- visual module with `MONAI` or `PyTorch`;
- multimodal retrieval;
- automatic attribute extraction;
- physician approval editor.
