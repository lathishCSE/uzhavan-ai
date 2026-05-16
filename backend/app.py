"""
உழவன் AI — Backend API
Flask REST API serving ML crop predictions
"""

import os
import pickle
import numpy as np
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# ── App Setup ──────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# ── Load Model ─────────────────────────────────────────────────────────────────
MODEL_PATH = os.path.join(os.path.dirname(__file__), "../ml/model.pkl")

with open(MODEL_PATH, "rb") as f:
    obj = pickle.load(f)

model        = obj["model"]
le           = obj["le"]
FEATURES     = obj["features"]
PROFIT_SCORE = obj["profit"]

# ── Crop Metadata ──────────────────────────────────────────────────────────────
CROP_META = {
    "rice":        {"icon": "🌾", "tamil": "நெல்",            "duration": "110-130 days", "season": "Kharif",  "water": "High",   "category": "Cereal"},
    "maize":       {"icon": "🌽", "tamil": "மக்காச்சோளம்",    "duration": "80-100 days",  "season": "Kharif",  "water": "Medium", "category": "Cereal"},
    "chickpea":    {"icon": "🫘", "tamil": "கொண்டைக்கடலை",   "duration": "90-110 days",  "season": "Rabi",    "water": "Low",    "category": "Pulse"},
    "kidneybeans": {"icon": "🫘", "tamil": "ராஜ்மா",          "duration": "90-120 days",  "season": "Kharif",  "water": "Medium", "category": "Pulse"},
    "pigeonpeas":  {"icon": "🌿", "tamil": "துவரை",           "duration": "150-180 days", "season": "Kharif",  "water": "Low",    "category": "Pulse"},
    "mothbeans":   {"icon": "🌱", "tamil": "மொத்து",          "duration": "75-90 days",   "season": "Zaid",    "water": "Low",    "category": "Pulse"},
    "mungbean":    {"icon": "🌱", "tamil": "பாசிப்பயறு",     "duration": "60-75 days",   "season": "Zaid",    "water": "Low",    "category": "Pulse"},
    "blackgram":   {"icon": "🫘", "tamil": "உளுந்து",         "duration": "70-85 days",   "season": "Kharif",  "water": "Low",    "category": "Pulse"},
    "lentil":      {"icon": "🫘", "tamil": "பருப்பு",         "duration": "80-110 days",  "season": "Rabi",    "water": "Low",    "category": "Pulse"},
    "pomegranate": {"icon": "🍎", "tamil": "மாதுளை",          "duration": "5-7 months",   "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "banana":      {"icon": "🍌", "tamil": "வாழை",            "duration": "10-11 months", "season": "Annual",  "water": "High",   "category": "Fruit"},
    "mango":       {"icon": "🥭", "tamil": "மாம்பழம்",        "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "grapes":      {"icon": "🍇", "tamil": "திராட்சை",        "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "watermelon":  {"icon": "🍉", "tamil": "தர்பூசணி",        "duration": "70-90 days",   "season": "Zaid",    "water": "Medium", "category": "Fruit"},
    "muskmelon":   {"icon": "🍈", "tamil": "முலாம்பழம்",     "duration": "70-90 days",   "season": "Zaid",    "water": "Medium", "category": "Fruit"},
    "apple":       {"icon": "🍎", "tamil": "ஆப்பிள்",         "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "orange":      {"icon": "🍊", "tamil": "ஆரஞ்சு",          "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "papaya":      {"icon": "🍈", "tamil": "பப்பாளி",         "duration": "8-10 months",  "season": "Annual",  "water": "Medium", "category": "Fruit"},
    "coconut":     {"icon": "🥥", "tamil": "தென்னை",          "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Plantation"},
    "cotton":      {"icon": "☁️", "tamil": "பருத்தி",         "duration": "150-180 days", "season": "Kharif",  "water": "Medium", "category": "Commercial"},
    "jute":        {"icon": "🌿", "tamil": "சணல்",            "duration": "100-120 days", "season": "Kharif",  "water": "High",   "category": "Commercial"},
    "coffee":      {"icon": "☕", "tamil": "காபி",             "duration": "Perennial",    "season": "Annual",  "water": "Medium", "category": "Plantation"},
}

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")

@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "model":  "RandomForest (200 trees)",
        "crops":  int(len(le.classes_)),
        "features": FEATURES,
        "accuracy": "99.55%"
    })

@app.route("/crops")
def crops():
    result = []
    for crop in le.classes_:
        meta = CROP_META.get(crop, {})
        result.append({
            "name":         crop,
            "tamil":        meta.get("tamil", ""),
            "icon":         meta.get("icon", "🌱"),
            "duration":     meta.get("duration", "-"),
            "season":       meta.get("season", "-"),
            "water":        meta.get("water", "-"),
            "category":     meta.get("category", "-"),
            "profit_score": PROFIT_SCORE.get(crop, 50),
        })
    return jsonify(result)

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json(force=True)

    missing = [f for f in FEATURES if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    try:
        X = np.array([[float(data[f]) for f in FEATURES]])
    except (ValueError, TypeError) as e:
        return jsonify({"error": str(e)}), 400

    proba    = model.predict_proba(X)[0]
    top3_idx = np.argsort(proba)[::-1][:3]

    top3 = []
    for i in top3_idx:
        crop = le.classes_[i]
        meta = CROP_META.get(crop, {})
        top3.append({
            "crop":         crop,
            "probability":  round(float(proba[i]), 4),
            "profit_score": PROFIT_SCORE.get(crop, 50),
            "icon":         meta.get("icon", "🌱"),
            "tamil":        meta.get("tamil", ""),
            "duration":     meta.get("duration", "-"),
            "season":       meta.get("season", "-"),
            "water":        meta.get("water", "-"),
            "category":     meta.get("category", "-"),
        })

    best   = top3[0]
    profit = best["profit_score"]
    conf   = best["probability"]
    level  = "Excellent" if profit >= 75 else "Good" if profit >= 50 else "Moderate"
    conf_s = "High"      if conf   >= 0.80 else "Moderate" if conf >= 0.55 else "Low"

    # Soil & climate advisory
    ph        = float(data.get("ph", 7))
    rainfall  = float(data.get("rainfall", 100))
    temp      = float(data.get("temperature", 25))
    humidity  = float(data.get("humidity", 70))

    advisory = []
    if ph < 5.5:
        advisory.append("⚠️ Acidic soil (pH {:.1f}) — apply lime 2 t/ha before planting.".format(ph))
    elif ph > 8.2:
        advisory.append("⚠️ Alkaline soil (pH {:.1f}) — add gypsum or compost.".format(ph))
    if temp > 40:
        advisory.append("🌡️ Very high temperature — use mulching to retain soil moisture.")
    if humidity < 30:
        advisory.append("💧 Low humidity — drip irrigation recommended.")
    if rainfall < 500:
        advisory.append("🌧️ Low rainfall area — select drought-tolerant varieties.")

    return jsonify({
        "top_crop":     best["crop"],
        "top_3":        top3,
        "profit_score": profit,
        "profit_level": level,
        "confidence":   conf_s,
        "advisory":     advisory,
        "insight": (
            f"{best['crop'].capitalize()} ({best['tamil']}) recommended with "
            f"{conf*100:.1f}% confidence ({conf_s}). "
            f"Profitability: {level} (score {profit}/100). "
            f"Growing duration: {best['duration']}."
        ),
    })

# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n🌾 உழவன் AI Backend running on http://127.0.0.1:{port}\n")
    app.run(debug=True, port=port)
