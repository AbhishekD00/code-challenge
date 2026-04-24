from __future__ import annotations

import re
from typing import Dict, Optional, Set

ANATOMY_MAPPING = {
    "HEAD": "HEAD",
    "BRAIN": "HEAD",
    "SKULL": "HEAD",
    "CHEST": "CHEST",
    "LUNG": "CHEST",
    "THORAX": "CHEST",
    "ABDOMEN": "ABDOMEN",
    "PELVIS": "PELVIS",
    "PELVIC": "PELVIS",
    "BREAST": "BREAST",
    "SPINE": "SPINE",
    "CERVICAL": "SPINE",
    "THORACIC": "SPINE",
    "LUMBAR": "SPINE",
    "HIP": "HIP",
    "SHOULDER": "SHOULDER",
    "KNEE": "KNEE",
    "ANKLE": "ANKLE",
    "FOOT": "FOOT",
    "WRIST": "WRIST",
    "HAND": "HAND",
    "ELBOW": "ELBOW",
    "FEMUR": "FEMUR",
}

FAMILY_TAGS = {
    "SCREEN",
    "SCREENING",
    "DIAGNOSTIC",
    "STROKE",
    "ANGIO",
    "BIOPSY",
    "PERFUSION",
    "FOLLOWUP",
    "FOLLOW",
}

ABBREVIATION_PATTERNS = [
    (r"\bCNTRST\b", "CONTRAST"),
    (r"\bW/O\b", "WITHOUT"),
    (r"\bWO\b", "WITHOUT"),
    (r"\bW W/O\b", "WITH WITHOUT"),
    (r"\bW/WO\b", "WITH WITHOUT"),
    (r"\bW O\b", "WITHOUT"),
    (r"\bW W\b", "WITH"),
    (r"\bABD/PEL\b", "ABDOMEN PELVIS"),
    (r"\bABD_PEL\b", "ABDOMEN PELVIS"),
    (r"\bMAMMO\b", "MAMMOGRAPHY"),
    (r"\bCXR\b", "CHEST XR"),
]


TokenInfo = Dict[str, object]


def normalize(text: str) -> str:
    value = (text or "").upper()
    value = value.replace("&", " AND ")

    for pattern, replacement in ABBREVIATION_PATTERNS:
        value = re.sub(pattern, replacement, value)

    value = re.sub(r"[^A-Z0-9]+", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _canonical_modality(tokens: Set[str]) -> Optional[str]:
    if "MRI" in tokens or "MR" in tokens:
        return "MRI"
    if "XR" in tokens or "XRA" in tokens:
        return "XR"
    if "US" in tokens or "ULTRASOUND" in tokens:
        return "US"
    if "MAM" in tokens or "MAMMOGRAPHY" in tokens:
        return "MAM"
    for candidate in ["CT", "NM", "PET"]:
        if candidate in tokens:
            return candidate
    return None


def parse_tags(description: str) -> TokenInfo:
    norm = normalize(description)
    tokens = set(norm.split())

    anatomy = {mapped for token, mapped in ANATOMY_MAPPING.items() if token in tokens}

    laterality = None
    if "BILATERAL" in tokens or "BILAT" in tokens:
        laterality = "BILATERAL"
    elif "LEFT" in tokens or "LT" in tokens:
        laterality = "LEFT"
    elif "RIGHT" in tokens or "RT" in tokens:
        laterality = "RIGHT"

    family = {tag for tag in FAMILY_TAGS if tag in tokens}

    return {
        "norm": norm,
        "tokens": tokens,
        "modality": _canonical_modality(tokens),
        "anatomy": anatomy,
        "laterality": laterality,
        "family": family,
    }


def _year_from_date(study_date: Optional[str]) -> Optional[int]:
    if not study_date:
        return None
    for fmt in [r"^(\d{4})-\d{2}-\d{2}$", r"^(\d{4})/\d{2}/\d{2}$", r"^(\d{4})$"]:
        match = re.match(fmt, study_date)
        if match:
            return int(match.group(1))
    return None


def _estimated_year_gap(current_study_date: Optional[str], prior_study_date: Optional[str]) -> Optional[int]:
    current_year = _year_from_date(current_study_date)
    prior_year = _year_from_date(prior_study_date)
    if current_year is None or prior_year is None:
        return None
    return abs(current_year - prior_year)


def predict_relevance(
    current_description: str,
    prior_description: str,
    current_study_date: Optional[str] = None,
    prior_study_date: Optional[str] = None,
) -> bool:
    current = parse_tags(current_description)
    prior = parse_tags(prior_description)

    if current["norm"] == prior["norm"]:
        return True

    score = 0

    if current["modality"] == prior["modality"] and current["modality"] is not None:
        score += 15

    anatomy_overlap = len(current["anatomy"] & prior["anatomy"])
    score += 20 * anatomy_overlap

    if "HEAD" in current["anatomy"] and "HEAD" in prior["anatomy"]:
        score += 15
    if "CHEST" in current["anatomy"] and "CHEST" in prior["anatomy"]:
        score += 15
    if "BREAST" in current["anatomy"] and "BREAST" in prior["anatomy"]:
        score += 15
    if {"ABDOMEN", "PELVIS"} & current["anatomy"] and {"ABDOMEN", "PELVIS"} & prior["anatomy"]:
        score += 12

    # Cross-modality related exam families
    if "HEAD" in current["anatomy"] and "HEAD" in prior["anatomy"]:
        if {current["modality"], prior["modality"]} == {"CT", "MRI"}:
            score += 20
    if "CHEST" in current["anatomy"] and "CHEST" in prior["anatomy"]:
        if {current["modality"], prior["modality"]} == {"CT", "XR"}:
            score += 18

    current_laterality = current["laterality"]
    prior_laterality = prior["laterality"]
    if current_laterality and prior_laterality:
        if (
            current_laterality != "BILATERAL"
            and prior_laterality != "BILATERAL"
            and current_laterality != prior_laterality
        ):
            score -= 40

    if not (current["anatomy"] & prior["anatomy"]) and current["anatomy"] and prior["anatomy"]:
        score -= 50

    year_gap = _estimated_year_gap(current_study_date, prior_study_date)
    if year_gap is not None and year_gap > 8:
        score -= 5

    return score >= 25
