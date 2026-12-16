import json
from pathlib import Path

import numpy as np

from scripts.evaluate_memory_normalizer_calibration import _binary_balanced_accuracy, _token_f1
from src.engine.memory import DenseGazetteerLinker
from src.engine.normalizer import AcademicNormalizer

ARTIFACT = Path("docs/exp-062_memory_normalizer_calibration/benchmark_results.json")


def test_token_f1_and_binary_balanced_accuracy():
    assert _token_f1("struktur data", "Struktur Data") == 1.0
    assert _token_f1("a b", "a c") < 1.0
    y_true = np.array([1, 1, 0, 0])
    y_pred = np.array([True, False, False, False])
    assert _binary_balanced_accuracy(y_true, y_pred) == 75.0


def test_calibrated_gazetteer_and_normalizer_defaults():
    normalizer = AcademicNormalizer()
    assert normalizer.long_max_dist == 1
    assert normalizer.short_max_dist == 1
    linker = DenseGazetteerLinker()
    assert linker.match_prodi.__defaults__ == (0.34,)
    assert linker.match_course.__defaults__ == (0.55,)


def test_calibration_artifact_matches_selected_values():
    if not ARTIFACT.exists():
        return
    results = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    selected = results["selected"]
    assert selected["match_prodi_threshold"] == 0.34
    assert selected["match_prodi_intent_margin"] == 0.04
    assert selected["normalize_prodi_threshold"] == 0.44
    assert selected["match_course_threshold"] == 0.55
    assert selected["normalizer"]["long_max_dist"] == 1
    assert results["prodi"]["cv_mean_selected_accuracy_pct"] == 93.32
    assert results["focus"]["status"].startswith("retained")
