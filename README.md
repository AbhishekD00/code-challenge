# Relevant Priors Baseline

Deterministic FastAPI baseline for prior-study relevance prediction.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API endpoints:
- `GET /health`
- `POST /predict`

## Run tests

```bash
pytest -q
```

## Evaluate on labeled public file

```bash
python scripts/eval_public.py /path/to/relevant_priors_public.json
```
