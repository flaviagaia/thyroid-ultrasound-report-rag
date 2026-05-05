from __future__ import annotations

import streamlit as st

from src.pipeline import ThyroidUltrasoundReportRAGPipeline


pipeline = ThyroidUltrasoundReportRAGPipeline()
st.set_page_config(page_title="Assistente de Laudo de Tireoide", layout="wide")

st.title("Assistente de Laudo de Ultrassom de Tireoide")
st.write(
    "Este sistema usa achados estruturados em estilo TI-RADS, recupera casos semelhantes e gera uma minuta de laudo para revisão médica."
)

with st.form("thyroid_form"):
    indication = st.text_input("Indicação clínica", value="Nódulo palpável em tireoide")
    col1, col2, col3 = st.columns(3)
    laterality = col1.selectbox("Lado", ["right", "left", "isthmus"])
    location = col2.selectbox("Localização", ["upper pole", "mid pole", "lower pole", "isthmus"])
    max_size_mm = col3.number_input("Maior diâmetro (mm)", min_value=1, max_value=100, value=22)

    composition = st.selectbox(
        "Composição",
        ["solid_or_almost_solid", "mixed_cystic_solid", "cystic_or_spongiform"],
    )
    echogenicity = st.selectbox(
        "Ecogenicidade",
        ["hypoechoic", "very_hypoechoic", "hyperechoic_or_isoechoic", "anechoic"],
    )
    shape = st.selectbox("Shape", ["wider_than_tall", "taller_than_wide"])
    margin = st.selectbox(
        "Margem",
        ["smooth_or_ill_defined", "lobulated_or_irregular", "extrathyroidal_extension"],
    )
    echogenic_foci = st.selectbox(
        "Focos ecogênicos",
        [
            "none_or_large_comet_tail",
            "macrocalcifications",
            "peripheral_rim_calcifications",
            "punctate_echogenic_foci",
        ],
    )
    extra_notes = st.text_area("Observações adicionais", value="Sem linfonodos suspeitos descritos.")
    submitted = st.form_submit_button("Gerar minuta")

if submitted:
    result = pipeline.run(
        indication=indication,
        laterality=laterality,
        location=location,
        max_size_mm=int(max_size_mm),
        composition=composition,
        echogenicity=echogenicity,
        shape=shape,
        margin=margin,
        echogenic_foci=echogenic_foci,
        extra_notes=extra_notes,
    )

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Categoria TI-RADS", result["tirads_category"])
    col_b.metric("Pontos", result["tirads_points"])
    col_c.metric("Confiança RAG", result["confidence"].capitalize())

    st.subheader("Minuta sugerida")
    st.markdown(f"**Technique**: {result['draft_report']['technique']}")
    st.markdown(f"**Findings**: {result['draft_report']['findings']}")
    st.markdown(f"**Impression**: {result['draft_report']['impression']}")

    st.subheader("Recomendação")
    st.write(result["size_based_recommendation"])
    st.write(result["recommendation"])

    with st.expander("Casos e documentos recuperados"):
        for item in result["evidence"]:
            st.write(
                f"- {item['source_type']} | {item['source_id']} | {item['title']} | similarity={item['similarity']}"
            )

    with st.expander("Base pública sugerida"):
        st.code(result["public_dataset_reference"])
