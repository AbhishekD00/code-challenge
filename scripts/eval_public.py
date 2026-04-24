from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.rules import predict_relevance


def evaluate(path: Path) -> None:
    data = json.loads(path.read_text())

    total = 0
    correct = 0

    for case in data.get("cases", []):
        current = case["current_study"]
        for prior in case.get("prior_studies", []):
            if "is_relevant" not in prior:
                continue
            total += 1
            pred = predict_relevance(
                current_description=current.get("study_description", ""),
                prior_description=prior.get("study_description", ""),
                current_study_date=current.get("study_date"),
                prior_study_date=prior.get("study_date"),
            )
            if pred == bool(prior["is_relevant"]):
                correct += 1

    if total == 0:
        print("No labeled priors found. Expected `is_relevant` in prior_studies.")
        return

    accuracy = correct / total
    print(f"total={total} correct={correct} accuracy={accuracy:.4f}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate rules on a labeled JSON file")
    parser.add_argument("json_path", type=Path, help="Path to public eval JSON")
    args = parser.parse_args()
    evaluate(args.json_path)


if __name__ == "__main__":
    main()
