"""CLI script to execute the SmartLead AI training and evaluation pipeline."""

from __future__ import annotations

import json
import os
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Ensure matplotlib uses a writable config directory
os.environ.setdefault("MPLCONFIGDIR", str(PROJECT_ROOT / "ml_engine" / "reports" / ".mpl_cache"))

from ml_engine.src.pipelines.training_pipeline import run_training_pipeline


def main() -> None:
    summary = run_training_pipeline()
    print("=== SmartLead AI Training Complete ===")
    print(f"Best Model: {summary['best_model_name']} (version {summary['version']})")
    print("Validation Leaderboard:")
    for entry in summary["validation_leaderboard"]:
        vm = entry["validation_metrics"]
        print(
            f"  - {entry['model_name']}: ROC-AUC={vm['roc_auc']:.4f}, "
            f"F1={vm['f1_score']:.4f}, Acc={vm['accuracy']:.4f}"
        )
    print("Held-Out Test Metrics:")
    print(json.dumps(summary["test_metrics"], indent=2))


if __name__ == "__main__":
    main()
