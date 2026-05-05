from __future__ import annotations

from pathlib import Path
import json


def build_case_corpus() -> list[dict]:
    return [
        {
            "case_id": "THY-1001",
            "indication": "Palpable thyroid nodule.",
            "laterality": "right",
            "location": "mid pole",
            "max_size_mm": 24,
            "composition": "solid_or_almost_solid",
            "echogenicity": "hypoechoic",
            "shape": "wider_than_tall",
            "margin": "smooth_or_ill_defined",
            "echogenic_foci": "punctate_echogenic_foci",
            "tirads_points": 7,
            "tirads_category": "TR5",
            "findings": (
                "There is a 24 mm predominantly solid hypoechoic nodule in the right mid thyroid lobe. "
                "Margins are smooth. Punctate echogenic foci are present. Shape is wider-than-tall."
            ),
            "impression": "Right mid-pole thyroid nodule, ACR TI-RADS TR5.",
            "recommendation": "Consider FNA threshold met for TR5 based on size.",
        },
        {
            "case_id": "THY-1002",
            "indication": "Incidental thyroid nodule follow-up.",
            "laterality": "left",
            "location": "lower pole",
            "max_size_mm": 18,
            "composition": "mixed_cystic_solid",
            "echogenicity": "hyperechoic_or_isoechoic",
            "shape": "wider_than_tall",
            "margin": "smooth_or_ill_defined",
            "echogenic_foci": "none_or_large_comet_tail",
            "tirads_points": 2,
            "tirads_category": "TR3",
            "findings": (
                "There is an 18 mm mixed cystic and solid isoechoic nodule in the left lower thyroid pole. "
                "Margins are smooth and shape is wider-than-tall. No suspicious echogenic foci are seen."
            ),
            "impression": "Left lower-pole thyroid nodule, ACR TI-RADS TR3.",
            "recommendation": "Consider ultrasound follow-up threshold met for TR3.",
        },
        {
            "case_id": "THY-1003",
            "indication": "Thyroid fullness.",
            "laterality": "isthmus",
            "location": "isthmus",
            "max_size_mm": 9,
            "composition": "solid_or_almost_solid",
            "echogenicity": "very_hypoechoic",
            "shape": "taller_than_wide",
            "margin": "lobulated_or_irregular",
            "echogenic_foci": "punctate_echogenic_foci",
            "tirads_points": 13,
            "tirads_category": "TR5",
            "findings": (
                "A 9 mm solid very hypoechoic nodule is seen in the isthmus. "
                "Margins are lobulated/irregular. Shape is taller-than-wide. Punctate echogenic foci are present."
            ),
            "impression": "Isthmic thyroid nodule with highly suspicious sonographic features, ACR TI-RADS TR5.",
            "recommendation": "Consider ultrasound follow-up threshold met for TR5.",
        },
        {
            "case_id": "THY-1004",
            "indication": "Multinodular goiter surveillance.",
            "laterality": "right",
            "location": "upper pole",
            "max_size_mm": 12,
            "composition": "cystic_or_spongiform",
            "echogenicity": "anechoic",
            "shape": "wider_than_tall",
            "margin": "smooth_or_ill_defined",
            "echogenic_foci": "none_or_large_comet_tail",
            "tirads_points": 0,
            "tirads_category": "TR1_TR2",
            "findings": (
                "There is a 12 mm cystic/spongiform anechoic nodule in the right upper pole. "
                "Margins are smooth and shape is wider-than-tall. No suspicious echogenic foci are present."
            ),
            "impression": "Benign-appearing right upper-pole thyroid nodule, ACR TI-RADS TR1/TR2 range.",
            "recommendation": "No biopsy recommendation from TI-RADS. Routine clinical follow-up if needed.",
        },
        {
            "case_id": "THY-1005",
            "indication": "Abnormal thyroid exam.",
            "laterality": "left",
            "location": "mid pole",
            "max_size_mm": 14,
            "composition": "solid_or_almost_solid",
            "echogenicity": "hypoechoic",
            "shape": "wider_than_tall",
            "margin": "lobulated_or_irregular",
            "echogenic_foci": "macrocalcifications",
            "tirads_points": 7,
            "tirads_category": "TR5",
            "findings": (
                "A 14 mm solid hypoechoic nodule is present in the left mid thyroid lobe. "
                "Margins are lobulated/irregular. Shape is wider-than-tall. Coarse macrocalcifications are present."
            ),
            "impression": "Left mid-pole thyroid nodule, ACR TI-RADS TR5.",
            "recommendation": "Consider FNA threshold met for TR5 based on size.",
        },
        {
            "case_id": "THY-1006",
            "indication": "Neck discomfort.",
            "laterality": "right",
            "location": "lower pole",
            "max_size_mm": 11,
            "composition": "mixed_cystic_solid",
            "echogenicity": "hypoechoic",
            "shape": "wider_than_tall",
            "margin": "smooth_or_ill_defined",
            "echogenic_foci": "peripheral_rim_calcifications",
            "tirads_points": 5,
            "tirads_category": "TR5",
            "findings": (
                "An 11 mm mixed cystic and solid hypoechoic nodule is seen in the right lower pole. "
                "Margins are smooth. Peripheral rim calcification is present. Shape is wider-than-tall."
            ),
            "impression": "Right lower-pole thyroid nodule, ACR TI-RADS TR5.",
            "recommendation": "Consider FNA threshold met for TR5 based on size.",
        },
        {
            "case_id": "THY-1007",
            "indication": "Thyroid nodule assessment.",
            "laterality": "left",
            "location": "upper pole",
            "max_size_mm": 13,
            "composition": "solid_or_almost_solid",
            "echogenicity": "hyperechoic_or_isoechoic",
            "shape": "wider_than_tall",
            "margin": "smooth_or_ill_defined",
            "echogenic_foci": "none_or_large_comet_tail",
            "tirads_points": 3,
            "tirads_category": "TR4",
            "findings": (
                "A 13 mm solid isoechoic nodule is present in the left upper pole. "
                "Margins are smooth, shape is wider-than-tall, and no suspicious echogenic foci are identified."
            ),
            "impression": "Left upper-pole thyroid nodule, ACR TI-RADS TR4.",
            "recommendation": "Consider ultrasound follow-up threshold met for TR4.",
        },
        {
            "case_id": "THY-1008",
            "indication": "Evaluate thyroid nodule seen on CT.",
            "laterality": "right",
            "location": "upper pole",
            "max_size_mm": 27,
            "composition": "solid_or_almost_solid",
            "echogenicity": "very_hypoechoic",
            "shape": "wider_than_tall",
            "margin": "extrathyroidal_extension",
            "echogenic_foci": "punctate_echogenic_foci",
            "tirads_points": 11,
            "tirads_category": "TR5",
            "findings": (
                "There is a 27 mm solid very hypoechoic nodule in the right upper thyroid lobe. "
                "Margins suggest extrathyroidal extension. Punctate echogenic foci are present. Shape is wider-than-tall."
            ),
            "impression": "Right upper-pole thyroid nodule with highly suspicious sonographic features, ACR TI-RADS TR5.",
            "recommendation": "Consider FNA threshold met for TR5 based on size.",
        },
    ]


def build_knowledge_base() -> list[dict]:
    return [
        {
            "doc_id": "KB-THY-1001",
            "title": "ACR TI-RADS structure",
            "category": "guideline",
            "content": (
                "A thyroid ultrasound report should describe location, size, composition, echogenicity, shape, margin, and echogenic foci. "
                "A TI-RADS score and category can then be assigned."
            ),
        },
        {
            "doc_id": "KB-THY-1002",
            "title": "Suspicious nodule wording",
            "category": "template",
            "content": (
                "Suspicious nodules often use wording such as solid hypoechoic or very hypoechoic, taller-than-wide, irregular margin, "
                "extrathyroidal extension, or punctate echogenic foci. The impression should clearly state the TI-RADS category."
            ),
        },
        {
            "doc_id": "KB-THY-1003",
            "title": "Benign nodule wording",
            "category": "template",
            "content": (
                "Benign or low-risk nodules can be described as cystic, spongiform, anechoic, or mixed cystic-solid with smooth margins and no suspicious foci."
            ),
        },
        {
            "doc_id": "KB-THY-1004",
            "title": "Recommendation phrasing",
            "category": "guideline",
            "content": (
                "The impression should separate sonographic classification from management. If size thresholds are met, note that FNA or ultrasound follow-up may be considered based on TI-RADS."
            ),
        },
    ]


def write_public_dataset_reference(output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "recommended_public_dataset": {
            "name": "Thyroid Ultrasound-Image Dataset (PERSIAN cohort / TIRADS features in XML)",
            "why_it_was_chosen": [
                "contains thyroid ultrasound images with expert-provided ACR TIRADS features",
                "supports structured report drafting better than image-only segmentation datasets",
                "well aligned with a RAG + report generation workflow",
            ],
            "references": [
                {
                    "label": "Thyroid Ultrasound-Image Dataset",
                    "url": "https://journals.sagepub.com/doi/10.3233/SHTI220482",
                },
                {
                    "label": "ACR TI-RADS overview",
                    "url": "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS",
                },
            ],
        },
        "upgrade_path": {
            "datasets": [
                {
                    "name": "TN3K",
                    "note": "stronger for thyroid nodule image segmentation and future multimodal retrieval",
                },
                {
                    "name": "DDTI",
                    "note": "smaller ultrasound dataset with expert annotation, useful for imaging-side experiments",
                },
            ]
        },
        "runtime_note": "This repository uses a local thyroid ultrasound sample corpus inspired by public TIRADS-style datasets so the full stack remains reproducible.",
    }
    path = output_dir / "public_dataset_reference.json"
    serialized = json.dumps(payload, indent=2)
    if not path.exists() or path.read_text(encoding="utf-8") != serialized:
        path.write_text(serialized, encoding="utf-8")
    return path
