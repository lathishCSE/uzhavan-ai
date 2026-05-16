# 🌾 உழவன் AI — Smart Crop Recommendation System

ML-powered crop advisor for Tamil Nadu farmers.  
**RandomForest model · 99.55% accuracy · 22 crops · Tamil language support**

---

## 📁 Project Structure

```
uzhavan_ai/
├── backend/
│   ├── app.py               ← Flask REST API (serves frontend + /predict)
│   └── requirements.txt     ← Python dependencies
│
├── frontend/
│   ├── index.html           ← Main website (hero, predictor, crops, how-it-works)
│   ├── css/
│   │   └── style.css        ← All styles (earthy Tamil Nadu aesthetic)
│   └── js/
│       └── app.js           ← API calls, form logic, result rendering
│
└── ml/
    ├── model.pkl            ← Pre-trained RandomForest (200 trees)
    ├── Crop_recommendation.csv  ← Training dataset (2,200 samples, 22 crops)
    └── train_model.py       ← Re-train script (optional)
```

---

## 🚀 Quick Start

### 1. Install Python dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the backend

```bash
python backend/app.py
# → 🌾 உழவன் AI Backend running on http://127.0.0.1:5000
```

### 3. Open the frontend

Open `frontend/index.html` in your browser directly,  
**or** visit `http://127.0.0.1:5000` (the Flask app also serves the frontend).

---

## 🔌 API Reference

### `GET /health`
```json
{
  "status": "ok",
  "model": "RandomForest (200 trees)",
  "crops": 22,
  "accuracy": "99.55%"
}
```

### `GET /crops`
Returns all 22 supported crops with metadata (name, Tamil, icon, profit score, season, duration).

### `POST /predict`

**Request body:**
```json
{
  "N":           90,
  "P":           42,
  "K":           43,
  "temperature": 20.8,
  "humidity":    82,
  "ph":          6.5,
  "rainfall":    202.9
}
```

**Response:**
```json
{
  "top_crop":     "rice",
  "profit_score": 72,
  "profit_level": "Good",
  "confidence":   "High",
  "advisory":     ["⚠️ Low rainfall area — select drought-tolerant varieties."],
  "insight":      "Rice (நெல்) recommended with 93.5% confidence (High)...",
  "top_3": [
    {
      "crop":         "rice",
      "probability":  0.935,
      "profit_score": 72,
      "icon":         "🌾",
      "tamil":        "நெல்",
      "duration":     "110-130 days",
      "season":       "Kharif",
      "water":        "High",
      "category":     "Cereal"
    }
  ]
}
```

---

## 📊 Model Details

| Parameter        | Value                        |
|------------------|------------------------------|
| Algorithm        | RandomForestClassifier       |
| Trees            | 200                          |
| Features         | N, P, K, temp, humidity, pH, rainfall |
| Training samples | 1,760 (80% of 2,200)         |
| Test accuracy    | **99.55%**                   |
| Cross-val (5-fold) | ~99%                       |
| Response time    | < 100ms                      |

---

## 🌱 Supported Crops (22)

| Category    | Crops |
|-------------|-------|
| Cereal      | Rice, Maize |
| Pulse       | Chickpea, Kidney Beans, Pigeon Peas, Mung Bean, Black Gram, Lentil, Moth Beans |
| Fruit       | Mango, Banana, Grapes, Pomegranate, Watermelon, Muskmelon, Apple, Orange, Papaya |
| Plantation  | Coconut, Coffee |
| Commercial  | Cotton, Jute |

---

## 🛠️ Re-train the Model (Optional)

The pre-trained `ml/model.pkl` is included. To re-train:

```bash
cd ml
python train_model.py
# Output: Accuracy: 0.9955 → Saved model.pkl
```

---

## 🌐 Deploy to Production

```bash
# Using Gunicorn
cd backend
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Update `API_BASE` in `frontend/js/app.js` to your production URL.

---

Made with ❤️ for Tamil Nadu Farmers · **உழவனே உலகத்தின் அரசன்**
