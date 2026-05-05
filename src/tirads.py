from __future__ import annotations

from typing import Literal


COMPOSITION_POINTS = {
    "cystic_or_spongiform": 0,
    "mixed_cystic_solid": 1,
    "solid_or_almost_solid": 2,
}

ECHOGENICITY_POINTS = {
    "anechoic": 0,
    "hyperechoic_or_isoechoic": 1,
    "hypoechoic": 2,
    "very_hypoechoic": 3,
}

SHAPE_POINTS = {
    "wider_than_tall": 0,
    "taller_than_wide": 3,
}

MARGIN_POINTS = {
    "smooth_or_ill_defined": 0,
    "lobulated_or_irregular": 2,
    "extrathyroidal_extension": 3,
}

ECHO_FOCI_POINTS = {
    "none_or_large_comet_tail": 0,
    "macrocalcifications": 1,
    "peripheral_rim_calcifications": 2,
    "punctate_echogenic_foci": 3,
}

CompositionValue = Literal["cystic_or_spongiform", "mixed_cystic_solid", "solid_or_almost_solid"]
EchogenicityValue = Literal["anechoic", "hyperechoic_or_isoechoic", "hypoechoic", "very_hypoechoic"]
ShapeValue = Literal["wider_than_tall", "taller_than_wide"]
MarginValue = Literal["smooth_or_ill_defined", "lobulated_or_irregular", "extrathyroidal_extension"]
EchogenicFociValue = Literal[
    "none_or_large_comet_tail",
    "macrocalcifications",
    "peripheral_rim_calcifications",
    "punctate_echogenic_foci",
]


def validate_feature_value(name: str, value: str, allowed_values: set[str]) -> None:
    if value not in allowed_values:
        allowed_list = ", ".join(sorted(allowed_values))
        raise ValueError(f"Invalid value for {name}: {value}. Allowed values: {allowed_list}.")


def calculate_tirads_points(
    composition: str,
    echogenicity: str,
    shape: str,
    margin: str,
    echogenic_foci: str,
) -> int:
    return (
        COMPOSITION_POINTS[composition]
        + ECHOGENICITY_POINTS[echogenicity]
        + SHAPE_POINTS[shape]
        + MARGIN_POINTS[margin]
        + ECHO_FOCI_POINTS[echogenic_foci]
    )


def points_to_category(points: int) -> str:
    if points <= 1:
        return "TR1_TR2"
    if points == 2:
        return "TR3"
    if 3 <= points <= 4:
        return "TR4"
    return "TR5"


def recommendation_from_category(category: str, max_size_mm: int) -> str:
    if category == "TR1_TR2":
        return "No biopsy recommendation from TI-RADS. Routine clinical follow-up if needed."
    if category == "TR3":
        if max_size_mm >= 25:
            return "Consider FNA threshold met for TR3 based on size."
        if max_size_mm >= 15:
            return "Consider ultrasound follow-up threshold met for TR3."
        return "Below typical TR3 follow-up/FNA thresholds."
    if category == "TR4":
        if max_size_mm >= 15:
            return "Consider FNA threshold met for TR4 based on size."
        if max_size_mm >= 10:
            return "Consider ultrasound follow-up threshold met for TR4."
        return "Below typical TR4 follow-up/FNA thresholds."
    if max_size_mm >= 10:
        return "Consider FNA threshold met for TR5 based on size."
    if max_size_mm >= 5:
        return "Consider ultrasound follow-up threshold met for TR5."
    return "Below typical TR5 follow-up/FNA thresholds."
