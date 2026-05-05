from __future__ import annotations

from pathlib import Path

from .data_factory import build_case_corpus, build_knowledge_base, write_public_dataset_reference
from .generation import generate_report
from .retrieval import ThyroidRetriever
from .tirads import (
    COMPOSITION_POINTS,
    ECHOGENICITY_POINTS,
    ECHO_FOCI_POINTS,
    MARGIN_POINTS,
    SHAPE_POINTS,
    calculate_tirads_points,
    points_to_category,
    recommendation_from_category,
    validate_feature_value,
)


DISPLAY = {
    "composition": {
        "cystic_or_spongiform": "cystic/spongiform",
        "mixed_cystic_solid": "mixed cystic and solid",
        "solid_or_almost_solid": "solid or almost solid",
    },
    "echogenicity": {
        "anechoic": "anechoic",
        "hyperechoic_or_isoechoic": "hyperechoic/isoechoic",
        "hypoechoic": "hypoechoic",
        "very_hypoechoic": "very hypoechoic",
    },
    "shape": {
        "wider_than_tall": "wider-than-tall",
        "taller_than_wide": "taller-than-wide",
    },
    "margin": {
        "smooth_or_ill_defined": "smooth or ill-defined",
        "lobulated_or_irregular": "lobulated/irregular",
        "extrathyroidal_extension": "extrathyroidal extension",
    },
    "echogenic_foci": {
        "none_or_large_comet_tail": "none or large comet-tail artifact",
        "macrocalcifications": "macrocalcifications",
        "peripheral_rim_calcifications": "peripheral rim calcifications",
        "punctate_echogenic_foci": "punctate echogenic foci",
    },
}


class ThyroidUltrasoundReportRAGPipeline:
    def __init__(self, project_root: Path | None = None) -> None:
        self.project_root = Path(project_root or Path(__file__).resolve().parents[1])
        self.case_corpus = build_case_corpus()
        self.knowledge_base = build_knowledge_base()
        self.retriever = ThyroidRetriever(self.case_corpus, self.knowledge_base)
        self.dataset_reference_path = write_public_dataset_reference(self.project_root / "data" / "raw")

    def run(
        self,
        indication: str,
        laterality: str,
        location: str,
        max_size_mm: int,
        composition: str,
        echogenicity: str,
        shape: str,
        margin: str,
        echogenic_foci: str,
        extra_notes: str = "",
        top_k: int = 5,
    ) -> dict:
        validate_feature_value("composition", composition, set(COMPOSITION_POINTS))
        validate_feature_value("echogenicity", echogenicity, set(ECHOGENICITY_POINTS))
        validate_feature_value("shape", shape, set(SHAPE_POINTS))
        validate_feature_value("margin", margin, set(MARGIN_POINTS))
        validate_feature_value("echogenic_foci", echogenic_foci, set(ECHO_FOCI_POINTS))

        tirads_points = calculate_tirads_points(
            composition=composition,
            echogenicity=echogenicity,
            shape=shape,
            margin=margin,
            echogenic_foci=echogenic_foci,
        )
        tirads_category = points_to_category(tirads_points)
        size_based_recommendation = recommendation_from_category(tirads_category, max_size_mm)

        structured_summary = {
            "laterality": laterality,
            "location": location,
            "max_size_mm": max_size_mm,
            "composition_display": DISPLAY["composition"][composition],
            "echogenicity_display": DISPLAY["echogenicity"][echogenicity],
            "shape_display": DISPLAY["shape"][shape],
            "margin_display": DISPLAY["margin"][margin],
            "echogenic_foci_display": DISPLAY["echogenic_foci"][echogenic_foci],
        }

        structured_terms = [
            indication,
            laterality,
            location,
            composition,
            echogenicity,
            shape,
            margin,
            echogenic_foci,
            tirads_category,
            extra_notes,
        ]
        question = (
            f"Draft a thyroid ultrasound report for a {max_size_mm} mm {laterality} {location} nodule "
            f"with {composition}, {echogenicity}, {shape}, {margin}, and {echogenic_foci}."
        )
        retrieved = self.retriever.search(question=question, structured_terms=structured_terms, top_k=top_k)
        generated = generate_report(
            question=question,
            retrieved_items=retrieved,
            structured_summary=structured_summary,
            tirads_points=tirads_points,
            tirads_category=tirads_category,
            recommendation=size_based_recommendation,
        )
        return {
            "dataset_source": "thyroid_ultrasound_tirads_style_local_sample",
            "public_dataset_reference": str(self.dataset_reference_path),
            "case_count": len(self.case_corpus),
            "knowledge_doc_count": len(self.knowledge_base),
            "tirads_points": tirads_points,
            "tirads_category": tirads_category,
            "size_based_recommendation": size_based_recommendation,
            "retrieved_count": len(retrieved),
            **generated,
        }
