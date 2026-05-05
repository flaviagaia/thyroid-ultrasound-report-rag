from __future__ import annotations

import json

from src.pipeline import ThyroidUltrasoundReportRAGPipeline


def main() -> None:
    pipeline = ThyroidUltrasoundReportRAGPipeline()
    result = pipeline.run(
        indication="Palpable thyroid nodule",
        laterality="right",
        location="mid pole",
        max_size_mm=22,
        composition="solid_or_almost_solid",
        echogenicity="hypoechoic",
        shape="wider_than_tall",
        margin="smooth_or_ill_defined",
        echogenic_foci="punctate_echogenic_foci",
        extra_notes="No suspicious lymph node described",
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
