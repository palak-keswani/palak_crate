# ZenVita — Health Intelligence Platform
## College Project | Flask + SQLite + HTML/CSS/JS

## 🚀 Quick Setup

### 1. Install Python dependencies
```bash
pip install flask flask-sqlalchemy werkzeug
```

### 2. Run the application
```bash
cd healthapp
python app.py
```

### 3. Open your browser
```
http://localhost:5000
```

---

## 📁 Project Structure
```
healthapp/
├── app.py                  # Main Flask application + all routes + disease data
├── requirements.txt
├── instance/
│   └── health.db           # SQLite database (auto-created on first run)
├── static/
│   ├── css/
│   │   └── style.css       # Complete UI stylesheet (dark theme)
│   └── js/
│       └── main.js         # Global utilities (language, toast, sidebar)
└── templates/
    ├── base.html           # Sidebar navigation + layout
    ├── login.html          # Login page
    ├── register.html       # Registration page
    ├── welcome.html        # Welcome screen post-login
    ├── dashboard.html      # Main dashboard with all summaries
    ├── symptoms.html       # AI symptom checker
    ├── bmi.html            # BMI calculator with chart
    ├── diet.html           # Personalized diet planner
    ├── water.html          # Daily water tracker
    ├── nutrition.html      # Nutrition vs disease correlator
    ├── vaccination.html    # Vaccination tracker
    └── doctors.html        # Nearby doctors via OpenStreetMap
```

---

## 🌟 Features

| Feature | Description |
|---------|-------------|
| 🔐 Auth | Register/Login with hashed passwords |
| 🌿 Welcome | Personalized welcome page with BMI preview |
| 📊 Dashboard | Full health summary — water, BMI, vaccinations, recent checks |
| 🩺 Symptom Checker | Select symptoms → get disease prediction, risk level, treatment, diet |
| ⚖️ BMI Calculator | Auto-calculates with chart, category, ideal weight, water goals |
| 🥗 Diet Planner | BMR/TDEE-based meal plans with macros + exercise recommendations |
| 💧 Water Tracker | Visual bottle + quick-add cups + custom amounts |
| 📈 Nutrition Insights | Interactive sliders showing diet→disease risk correlation with charts |
| 💉 Vaccination | Add/remove vaccines, India schedule reference, due date reminders |
| 🏥 Nearby Doctors | Live GPS + OpenStreetMap (free!) to find hospitals/clinics/pharmacies |
| 🌐 Multilingual | Toggle Hindi/English throughout the app |

---

## 🗃️ Database Models
- **User** — profile, health stats
- **SymptomLog** — history of symptom checks
- **Vaccination** — vaccination records with due dates
- **WaterLog** — daily water intake tracking

---

## 🔧 Configuration
- **Database**: SQLite (auto-created, no setup needed)
- **MySQL**: Change `SQLALCHEMY_DATABASE_URI` to `mysql+pymysql://user:pass@host/db`
- **Maps**: Uses OpenStreetMap + Overpass API (completely FREE)
- **Charts**: Chart.js from CDN (no API key needed)

---

## 📝 Notes for College Project
- All disease data, nutrition correlations are for educational purposes
- Map uses OpenStreetMap (free, no API key required)
- Nearby facility search uses Overpass API (free tier)
- Patient data stored locally in SQLite
