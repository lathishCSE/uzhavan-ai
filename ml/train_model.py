import pandas as pd
import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

df = pd.read_csv("Crop_recommendation.csv")
X = df[FEATURES]
y = df["label"]

le = LabelEncoder()
y_enc = le.fit_transform(y)

X_train, X_test, y_train, y_test = train_test_split(
    X, y_enc, test_size=0.2, random_state=42, stratify=y_enc
)

model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

print(f"Accuracy: {accuracy_score(y_test, model.predict(X_test)):.4f}")

# Profit: (yield_t_per_ha * price_per_t) - cost_per_ha  -> normalised 0-100
PROFIT_RAW = {
    "rice":        4.5 * 18000  - 35000,
    "maize":       6.0 * 14000  - 25000,
    "chickpea":    1.8 * 50000  - 30000,
    "kidneybeans": 1.5 * 60000  - 32000,
    "pigeonpeas":  1.2 * 55000  - 28000,
    "mothbeans":   0.8 * 45000  - 22000,
    "mungbean":    1.0 * 52000  - 24000,
    "blackgram":   0.9 * 48000  - 23000,
    "lentil":      1.1 * 50000  - 26000,
    "pomegranate": 12  * 60000  - 120000,
    "banana":      30  * 12000  - 80000,
    "mango":       10  * 30000  - 60000,
    "grapes":      15  * 50000  - 150000,
    "watermelon":  25  * 8000   - 40000,
    "muskmelon":   18  * 10000  - 38000,
    "apple":       8   * 80000  - 100000,
    "orange":      12  * 25000  - 55000,
    "papaya":      35  * 10000  - 50000,
    "coconut":     80  * 2500   - 30000,
    "cotton":      2.0 * 60000  - 45000,
    "jute":        2.5 * 30000  - 28000,
    "coffee":      1.5 * 180000 - 120000,
}

lo, hi = min(PROFIT_RAW.values()), max(PROFIT_RAW.values())
PROFIT_SCORE = {k: round((v - lo) / (hi - lo) * 100) for k, v in PROFIT_RAW.items()}

with open("model.pkl", "wb") as f:
    pickle.dump({"model": model, "le": le, "features": FEATURES, "profit": PROFIT_SCORE}, f)

print("Saved -> model.pkl")
