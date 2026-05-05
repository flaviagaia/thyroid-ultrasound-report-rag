from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

from src.pipeline import ThyroidUltrasoundReportRAGPipeline
from src.tirads import CompositionValue, EchogenicFociValue, EchogenicityValue, MarginValue, ShapeValue


app = FastAPI(title="Thyroid Ultrasound Report RAG")
pipeline = ThyroidUltrasoundReportRAGPipeline()


class DraftRequest(BaseModel):
    indication: str
    laterality: str
    location: str
    max_size_mm: int = Field(..., ge=1, le=100)
    composition: CompositionValue
    echogenicity: EchogenicityValue
    shape: ShapeValue
    margin: MarginValue
    echogenic_foci: EchogenicFociValue
    extra_notes: str = ""
    top_k: int = Field(default=5, ge=1, le=10)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "thyroid-ultrasound-report-rag"}


@app.post("/draft-report")
def draft_report(payload: DraftRequest) -> dict:
    return pipeline.run(**payload.model_dump())
