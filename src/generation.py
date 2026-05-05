from __future__ import annotations

from collections import Counter

from .retrieval import RetrievedItem


def similarity_to_confidence(similarity: float) -> str:
    if similarity >= 0.5:
        return "high"
    if similarity >= 0.25:
        return "medium"
    return "low"


def generate_report(
    question: str,
    retrieved_items: list[RetrievedItem],
    structured_summary: dict,
    tirads_points: int,
    tirads_category: str,
    recommendation: str,
) -> dict:
    case_hits = [item for item in retrieved_items if item.source_type == "case"]
    knowledge_hits = [item for item in retrieved_items if item.source_type == "knowledge"]
    primary_case = case_hits[0].payload if case_hits else None
    best_similarity = retrieved_items[0].similarity if retrieved_items else 0.0

    label_counter = Counter()
    for item in case_hits[:3]:
        label_counter.update(
            [
                item.payload["composition"],
                item.payload["echogenicity"],
                item.payload["shape"],
                item.payload["margin"],
                item.payload["echogenic_foci"],
                item.payload["tirads_category"],
            ]
        )

    findings = (
        f"There is a {structured_summary['max_size_mm']} mm nodule in the {structured_summary['laterality']} {structured_summary['location']} thyroid. "
        f"Composition is {structured_summary['composition_display']}. Echogenicity is {structured_summary['echogenicity_display']}. "
        f"Shape is {structured_summary['shape_display']}. Margin is {structured_summary['margin_display']}. "
        f"Echogenic foci pattern is {structured_summary['echogenic_foci_display']}."
    )

    if primary_case:
        findings += f" Retrieved similar case wording suggests: {primary_case['findings']}"

    impression = (
        f"{structured_summary['laterality'].capitalize()} {structured_summary['location']} thyroid nodule, "
        f"ACR TI-RADS {tirads_category} ({tirads_points} points). {recommendation}"
    )

    note = "Human physician review is required before sign-off."
    if knowledge_hits:
        note += " Guideline/template context was retrieved to support wording consistency."

    return {
        "question": question,
        "confidence": similarity_to_confidence(best_similarity),
        "best_similarity": round(best_similarity, 4),
        "draft_report": {
            "technique": "Targeted thyroid ultrasound performed.",
            "findings": findings,
            "impression": impression,
        },
        "suggested_patterns": [label for label, _ in label_counter.most_common(6)],
        "reference_case_ids": [hit.source_id for hit in case_hits[:3]],
        "recommendation": note,
        "evidence": [
            {
                "source_type": item.source_type,
                "source_id": item.source_id,
                "title": item.title,
                "similarity": round(item.similarity, 4),
            }
            for item in retrieved_items
        ],
    }
