
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "threat_classifier.pkl"

model = joblib.load(MODEL_PATH)


def predict_threat(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Threat description cannot be empty.")

    prediction = model.predict([text])[0]

    probabilities = model.predict_proba([text])[0]
    confidence = float(max(probabilities))

    return {
        "predicted_type": prediction,
        "confidence": round(confidence, 4)
    }


if __name__ == "__main__":
    sample = "Suspicious software detected on the computer."
    print(predict_threat(sample))
