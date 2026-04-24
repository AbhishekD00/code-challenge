from __future__ import annotations

import logging
import time
import uuid
from typing import List

from fastapi import FastAPI

from app.rules import predict_relevance
from app.schemas import PredictionItem, PredictionRequest, PredictionResponse

app = FastAPI(title="Relevant Priors API", version="1.0.0")
logger = logging.getLogger("relevant_priors")
logging.basicConfig(level=logging.INFO)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/predict", response_model=PredictionResponse)
def predict(body: PredictionRequest) -> PredictionResponse:
    request_id = str(uuid.uuid4())
    start = time.perf_counter()

    predictions: List[PredictionItem] = []
    total_priors = 0
    priors_per_case = []

    for case in body.cases:
        case_prior_count = len(case.prior_studies)
        priors_per_case.append({"case_id": case.case_id, "prior_count": case_prior_count})
        total_priors += case_prior_count

        for prior in case.prior_studies:
            predictions.append(
                PredictionItem(
                    case_id=case.case_id,
                    study_id=prior.study_id,
                    predicted_is_relevant=predict_relevance(
                        current_description=case.current_study.study_description,
                        prior_description=prior.study_description,
                        current_study_date=case.current_study.study_date,
                        prior_study_date=prior.study_date,
                    ),
                )
            )

    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    logger.info(
        "predict_request id=%s cases=%s priors=%s latency_ms=%s predictions=%s priors_per_case=%s",
        request_id,
        len(body.cases),
        total_priors,
        latency_ms,
        len(predictions),
        priors_per_case,
    )

    return PredictionResponse(predictions=predictions)
