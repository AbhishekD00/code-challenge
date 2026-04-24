from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_predict_contract_shape() -> None:
    payload = {
        "challenge_id": "relevant-priors",
        "schema_version": 1,
        "generated_at": None,
        "cases": [
            {
                "case_id": "c1",
                "patient_id": "p1",
                "patient_name": "Example",
                "current_study": {
                    "study_id": "s-current",
                    "study_description": "CT HEAD WITHOUT CONTRAST",
                    "study_date": "2025-01-01",
                },
                "prior_studies": [
                    {
                        "study_id": "s1",
                        "study_description": "CT HEAD WO CNTRST",
                        "study_date": "2022-01-01",
                    },
                    {
                        "study_id": "s2",
                        "study_description": "XR KNEE RIGHT",
                        "study_date": "2024-01-01",
                    },
                ],
            }
        ],
    }

    response = client.post("/predict", json=payload)
    assert response.status_code == 200

    body = response.json()
    assert "predictions" in body
    assert len(body["predictions"]) == 2

    first = body["predictions"][0]
    assert set(first.keys()) == {"case_id", "study_id", "predicted_is_relevant"}
