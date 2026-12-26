
import pandas as pd
import joblib

from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

import matplotlib.pyplot as plt


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "threat_dataset.csv"
MODEL_PATH = BASE_DIR / "threat_classifier.pkl"
CONFUSION_MATRIX_PATH = BASE_DIR / "confusion_matrix.png"


# ============================================================
# LOAD AND VALIDATE DATASET
# ============================================================

data = pd.read_csv(DATASET_PATH)

required_columns = {"text", "label"}

if not required_columns.issubset(data.columns):
    raise ValueError("Dataset must contain text and label columns.")

data = data.dropna(subset=["text", "label"]).copy()

data["text"] = data["text"].astype(str).str.strip()
data["label"] = data["label"].astype(str).str.strip()

data = data[
    (data["text"] != "") &
    (data["label"] != "")
]

if data.empty:
    raise ValueError("Dataset contains no valid examples.")

if data["text"].duplicated().any():
    raise ValueError("Dataset contains duplicate text examples.")

class_counts = data["label"].value_counts()

if len(class_counts) < 2 or class_counts.min() < 4:
    raise ValueError(
        "At least four examples per class are required "
        "for four-fold stratified cross-validation."
    )

print("=" * 60)
print("THREATFUSION AI - MODEL TRAINING AND EVALUATION")
print("=" * 60)

print("\nDataset loaded successfully!")
print("Total examples:", len(data))
print("\nClass distribution:")
print(class_counts)


# ============================================================
# CREATE MACHINE LEARNING PIPELINE
# ============================================================

def create_model():

    return Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2)
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        )
    ])


# ============================================================
# STRATIFIED CROSS-VALIDATION
# ============================================================

print("\nStarting 4-fold stratified cross-validation...")

cv = StratifiedKFold(
    n_splits=4,
    shuffle=True,
    random_state=42
)

scoring = [
    "accuracy",
    "precision_macro",
    "recall_macro",
    "f1_macro"
]

evaluation_model = create_model()

results = cross_validate(
    evaluation_model,
    data["text"],
    data["label"],
    cv=cv,
    scoring=scoring,
    return_train_score=False
)

print("\nCROSS-VALIDATION RESULTS")
print("-" * 40)

metric_names = {
    "test_accuracy": "Accuracy",
    "test_precision_macro": "Precision (Macro)",
    "test_recall_macro": "Recall (Macro)",
    "test_f1_macro": "F1-score (Macro)"
}

for metric, display_name in metric_names.items():

    scores = results[metric]

    print(
        f"{display_name}: "
        f"{scores.mean():.4f} "
        f"(+/- {scores.std():.4f})"
    )


# ============================================================
# TRAIN FINAL MODEL ON ALL AVAILABLE DATA
# ============================================================

print("\nTraining final model on all dataset examples...")

model = create_model()

model.fit(
    data["text"],
    data["label"]
)


# ============================================================
# TRAINING-SET DIAGNOSTICS
# ============================================================

# These results describe training-set fit only.
# They are NOT independent test performance.

predictions = model.predict(data["text"])

print("\nTRAINING-SET DIAGNOSTICS")
print("-" * 40)

print(
    classification_report(
        data["label"],
        predictions,
        zero_division=0
    )
)

cm = confusion_matrix(
    data["label"],
    predictions,
    labels=sorted(data["label"].unique())
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=sorted(data["label"].unique())
)

display.plot(
    cmap="Blues",
    values_format="d"
)

plt.title("ThreatFusion AI - Training Set Confusion Matrix")
plt.tight_layout()

plt.savefig(
    CONFUSION_MATRIX_PATH,
    dpi=150
)

plt.close()

print("\nConfusion matrix saved:", CONFUSION_MATRIX_PATH)


# ============================================================
# SAVE FINAL MODEL
# ============================================================

joblib.dump(model, MODEL_PATH)

print("\nFinal model saved successfully!")
print("Model location:", MODEL_PATH)

print("\n" + "=" * 60)
print("TRAINING AND EVALUATION COMPLETED")
print("=" * 60)
