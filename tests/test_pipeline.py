import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from ai_edna_pipeline import (  # noqa: E402
    KnownSpeciesClassifier,
    clean_sequence,
    compute_biodiversity_metrics,
    evaluate_classifier_dataset,
    kmer_frequency_vector,
)


def test_clean_and_kmer_vector():
    cleaned = clean_sequence("atcg nn xx atcg")
    assert cleaned == "ATCGATCG"
    vec = kmer_frequency_vector(cleaned, k=4)
    assert vec.shape == (256,)
    assert float(vec.sum()) == pytest.approx(1.0, abs=1e-5)


def test_biodiversity_metrics():
    metrics = compute_biodiversity_metrics(pd.Series(["Salmo_salar", "Salmo_salar", "Vibrio_sp"]))
    assert metrics["Species Richness"] == 2
    assert metrics["Shannon Diversity"] > 0.0
    assert metrics["Simpson Diversity"] > 0.0


def test_model_explainability_and_global_importance():
    model_path = ROOT / "models" / "edna_model.pkl"
    csv_path = ROOT / "models" / "labeled_sequences_no_unknown.csv"
    assert model_path.exists()
    assert csv_path.exists()

    cls = KnownSpeciesClassifier.load_from_pickle(str(model_path))
    assert cls is not None
    df = pd.read_csv(csv_path)
    exp = cls.explain_sequence(df["sequence"].iloc[0], top_n=5, top_k_classes=4)
    assert exp["predicted_species"] in cls.encoder.classes_
    assert exp["confidence"] > 0.0
    assert len(exp["top_classes"]) == 4
    assert len(exp["feature_contributions"]) == 5

    global_imp = cls.get_global_feature_importance(top_n=10)
    assert len(global_imp) == 10
    assert float(global_imp["importance"].iloc[0]) > 0.0


def test_cross_validated_evaluation():
    csv_path = ROOT / "models" / "labeled_sequences_no_unknown.csv"
    report = evaluate_classifier_dataset(
        str(csv_path), feature_mode="kmer", k=8, model_type="rf", cv_folds=3, n_estimators=50
    )
    assert report["accuracy"] > 0.0
    assert not report["confusion_matrix"].empty
    assert not report["per_class_report"].empty
