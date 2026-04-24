from app.rules import normalize, predict_relevance


def test_normalize_handles_common_abbreviations() -> None:
    assert normalize("CT HEAD WO CNTRST") == "CT HEAD WITHOUT CONTRAST"


def test_exact_match_is_relevant() -> None:
    assert predict_relevance("MRI BRAIN W WO CONTRAST", "MRI BRAIN W WO CONTRAST") is True


def test_unrelated_anatomy_not_relevant() -> None:
    assert predict_relevance("CT CHEST", "XR KNEE") is False
