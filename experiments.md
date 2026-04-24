# Relevant Priors Challenge Write-up

## Approach
I implemented a deterministic prior-selection model using study-description normalization and rule-based exam-family matching.

## Why this approach
The challenge has a strict timeout budget and requires one prediction per prior study. A non-LLM baseline is fast, stable, and easy to debug.

## Features used
- normalized study description
- modality extraction
- anatomy extraction
- laterality handling
- study-family heuristics (screening, angio, stroke, etc.)
- light recency penalty for very old priors

## Decision logic
A prior is marked relevant when one of these is true:
- exact normalized study-description match
- strong modality + anatomy agreement with no hard conflicts
- known clinically adjacent cross-modality pairs (for example CT head <-> MRI brain)

Hard penalties are applied for anatomy mismatch and unilateral laterality conflict.

## Experiments
1. Exact description match only
2. Modality + anatomy overlap scoring
3. Added laterality conflict penalties
4. Added cross-modality family boosts
5. Added mild recency penalty for very old priors

## Public eval observations
- Exact same descriptions were usually relevant.
- Matching normalized anatomy families improved recall.
- Laterality checks reduced false positives for unilateral studies.

## Failure cases
- Mammography naming variants not in synonym list
- Procedure-to-imaging links with sparse anatomy words
- Broad oncology follow-up studies (for example PET/CT context)
- Cross-modality but clinically related exams that need richer mapping

## Next improvements
- Learn pairwise weights from labeled public split (logistic regression or gradient boosting)
- Expand anatomy ontology and synonym dictionaries
- Add optional LLM fallback only for low-confidence edge cases
- Calibrate threshold with grouped validation folds by patient/case
