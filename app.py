from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
import json
import os


app = Flask(__name__)
app.secret_key = 'healthapp_secret_key_2024'
#app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:veersavarkar2!@localhost/healthapp'
#app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///health.db'


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH  = os.path.join(BASE_DIR, 'instance', 'health.db')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + DB_PATH




app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─── MODELS ───────────────────────────────────────────────────────────────────

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    height = db.Column(db.Float)
    weight = db.Column(db.Float)
    blood_group = db.Column(db.String(5))
    language = db.Column(db.String(10), default='en')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SymptomLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    symptoms = db.Column(db.Text)
    disease = db.Column(db.String(200))
    risk_level = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Vaccination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    vaccine_name = db.Column(db.String(100))
    date_taken = db.Column(db.Date)
    next_due = db.Column(db.Date)
    status = db.Column(db.String(20), default='pending')

class WaterLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    amount_ml = db.Column(db.Integer)
    log_date = db.Column(db.Date, default=date.today)

# ─── DISEASE DATA ──────────────────────────────────────────────────────────────

DISEASE_DATA = {
    "diabetes": {
        "symptoms": ["frequent urination", "excessive thirst", "fatigue", "blurred vision", "slow healing", "weight loss", "hunger"],
        "risk_keywords": ["sugar", "obesity", "family history", "sedentary"],
        "en": {
            "name": "Diabetes",
            "causes": "Insulin resistance or insufficient insulin production, genetics, obesity, sedentary lifestyle, unhealthy diet high in sugar.",
            "treatment": "Blood sugar monitoring, insulin therapy or oral medications, regular exercise, dietary changes, weight management.",
            "diet": "Low glycemic foods, whole grains, leafy greens, lean proteins, avoid sugary drinks and processed foods, eat small frequent meals.",
            "risk_foods": ["sugar", "white rice", "processed food", "soda"],
            "safe_foods": ["broccoli", "spinach", "oats", "fish", "nuts"]
        },
        "hi": {
            "name": "मधुमेह (डायबिटीज)",
            "causes": "इंसुलिन प्रतिरोध या अपर्याप्त इंसुलिन उत्पादन, आनुवंशिकता, मोटापा, गतिहीन जीवनशैली।",
            "treatment": "रक्त शर्करा की निगरानी, इंसुलिन थेरेपी, नियमित व्यायाम, आहार में बदलाव।",
            "diet": "कम ग्लाइसेमिक खाद्य पदार्थ, साबुत अनाज, हरी सब्जियां, दुबला प्रोटीन, मीठे पेय से बचें।"
        }
    },
    "hypertension": {
        "symptoms": ["headache", "dizziness", "chest pain", "shortness of breath", "blurred vision", "nosebleed", "fatigue"],
        "en": {
            "name": "Hypertension (High Blood Pressure)",
            "causes": "Stress, obesity, high salt intake, lack of exercise, smoking, excessive alcohol, genetics.",
            "treatment": "Antihypertensive medications, DASH diet, regular exercise, stress reduction, reduce sodium intake.",
            "diet": "DASH diet: fruits, vegetables, low-fat dairy, whole grains, lean protein. Reduce salt, alcohol, and caffeine.",
            "risk_foods": ["salt", "alcohol", "caffeine", "processed meats"],
            "safe_foods": ["bananas", "berries", "oats", "leafy greens", "fish"]
        },
        "hi": {
            "name": "उच्च रक्तचाप",
            "causes": "तनाव, मोटापा, अधिक नमक का सेवन, व्यायाम की कमी, धूम्रपान।",
            "treatment": "रक्तचाप दवाएं, DASH आहार, नियमित व्यायाम, तनाव में कमी।",
            "diet": "फल, सब्जियां, कम वसा वाले डेयरी, साबुत अनाज। नमक और शराब कम करें।"
        }
    },
    "common cold": {
        "symptoms": ["runny nose", "sneezing", "sore throat", "cough", "mild fever", "congestion", "headache"],
        "en": {
            "name": "Common Cold",
            "causes": "Rhinovirus infection, weakened immunity, cold weather exposure, close contact with infected person.",
            "treatment": "Rest, hydration, steam inhalation, saline nasal drops, paracetamol for fever, vitamin C supplements.",
            "diet": "Hot soups, ginger tea, honey-lemon water, citrus fruits, garlic, turmeric milk, warm fluids.",
            "risk_foods": ["cold drinks", "ice cream", "fried food"],
            "safe_foods": ["ginger", "garlic", "honey", "lemon", "turmeric"]
        },
        "hi": {
            "name": "सामान्य सर्दी-जुकाम",
            "causes": "राइनोवायरस संक्रमण, कमजोर प्रतिरक्षा, ठंडे मौसम में रहना।",
            "treatment": "आराम, पर्याप्त पानी, भाप लेना, पैरासिटामोल, विटामिन C।",
            "diet": "गर्म सूप, अदरक की चाय, शहद-नींबू पानी, खट्टे फल, लहसुन, हल्दी दूध।"
        }
    },
    "malaria": {
        "symptoms": ["high fever", "chills", "sweating", "headache", "nausea", "vomiting", "muscle pain", "fatigue"],
        "en": {
            "name": "Malaria",
            "causes": "Plasmodium parasite transmitted through Anopheles mosquito bites, stagnant water near home.",
            "treatment": "Antimalarial drugs (chloroquine, artemisinin), rest, fluids, fever management, hospital care for severe cases.",
            "diet": "Easy to digest foods, bananas, rice, applesauce, toast, avoid heavy meals, plenty of fluids and ORS.",
            "risk_foods": ["heavy meals", "spicy food", "alcohol"],
            "safe_foods": ["bananas", "rice", "coconut water", "lemon juice"]
        },
        "hi": {
            "name": "मलेरिया",
            "causes": "एनोफिलीज मच्छर के काटने से प्लाज्मोडियम परजीवी का संक्रमण, घर के पास रुका हुआ पानी।",
            "treatment": "मलेरिया-रोधी दवाएं, आराम, तरल पदार्थ, गंभीर मामलों में अस्पताल।",
            "diet": "आसानी से पचने वाला भोजन, केले, चावल, नारियल पानी, ORS।"
        }
    },
    "anemia": {
        "symptoms": ["fatigue", "weakness", "pale skin", "shortness of breath", "dizziness", "cold hands", "chest pain", "headache"],
        "en": {
            "name": "Anemia",
            "causes": "Iron deficiency, vitamin B12 or folate deficiency, blood loss, bone marrow problems, chronic diseases.",
            "treatment": "Iron supplements, vitamin B12 injections, folic acid, dietary changes, treating underlying conditions.",
            "diet": "Iron-rich foods: spinach, lentils, red meat, fortified cereals. Pair with vitamin C. Avoid tea/coffee with meals.",
            "risk_foods": ["tea", "coffee", "alcohol"],
            "safe_foods": ["spinach", "lentils", "meat", "fortified cereal", "oranges"]
        },
        "hi": {
            "name": "एनीमिया (खून की कमी)",
            "causes": "आयरन की कमी, विटामिन B12 या फोलेट की कमी, रक्त हानि।",
            "treatment": "आयरन सप्लीमेंट, विटामिन B12 इंजेक्शन, फोलिक एसिड, आहार में बदलाव।",
            "diet": "आयरन युक्त खाद्य पदार्थ: पालक, दाल, लाल मांस। विटामिन C के साथ लें। भोजन के साथ चाय/कॉफी से बचें।"
        }
    },
    "dengue": {
        "symptoms": ["high fever", "severe headache", "pain behind eyes", "joint pain", "muscle pain", "rash", "nausea", "vomiting"],
        "en": {
            "name": "Dengue Fever",
            "causes": "Aedes mosquito bite, monsoon season increases risk, stagnant water breeding grounds.",
            "treatment": "No specific antiviral, rest, plenty of fluids, paracetamol for fever, avoid aspirin/ibuprofen, monitor platelet count.",
            "diet": "Papaya leaf juice, coconut water, pomegranate juice, kiwi, plenty of fluids, avoid spicy and oily foods.",
            "risk_foods": ["aspirin", "ibuprofen", "spicy food", "alcohol"],
            "safe_foods": ["papaya", "coconut water", "pomegranate", "kiwi", "orange juice"]
        },
        "hi": {
            "name": "डेंगू बुखार",
            "causes": "एडीज मच्छर का काटना, मानसून में अधिक खतरा, रुके हुए पानी में मच्छर पनपते हैं।",
            "treatment": "आराम, पर्याप्त तरल पदार्थ, पैरासिटामोल, एस्पिरिन से बचें, प्लेटलेट काउंट की निगरानी।",
            "diet": "पपीते के पत्ते का रस, नारियल पानी, अनार का रस, कीवी, तरल पदार्थ।"
        }
    }
}

NUTRITION_CORRELATION = {
    "diabetes": {"sugar_reduction": 0.8, "fiber_increase": 0.6, "exercise": 0.7},
    "hypertension": {"salt_reduction": 0.75, "potassium_increase": 0.5, "exercise": 0.65},
    "heart_disease": {"fat_reduction": 0.7, "omega3_increase": 0.55, "exercise": 0.8},
    "obesity": {"calorie_reduction": 0.9, "fiber_increase": 0.6, "exercise": 0.85}
}

# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        age = request.form.get('age')
        gender = request.form.get('gender')
        height = request.form.get('height')
        weight = request.form.get('weight')
        blood_group = request.form.get('blood_group')
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        user = User(name=name, email=email, password=password,
                    age=age, gender=gender, height=float(height) if height else None,
                    weight=float(weight) if weight else None, blood_group=blood_group)
        db.session.add(user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Registration successful'})
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            return jsonify({'success': True})
        return jsonify({'error': 'Invalid credentials'}), 401
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/welcome')
def welcome():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    return render_template('welcome.html', user=user)

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    today = date.today()
    water_today = db.session.query(db.func.sum(WaterLog.amount_ml)).filter_by(
        user_id=user.id, log_date=today).scalar() or 0
    recent_symptoms = SymptomLog.query.filter_by(user_id=user.id).order_by(
        SymptomLog.created_at.desc()).limit(3).all()
    vaccinations = Vaccination.query.filter_by(user_id=user.id).all()
    bmi = None
    if user.height and user.weight:
        bmi = round(user.weight / ((user.height/100) ** 2), 1)
    return render_template('dashboard.html', user=user, water_today=water_today,
                           recent_symptoms=recent_symptoms, vaccinations=vaccinations, bmi=bmi)

@app.route('/symptoms')
def symptoms():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('symptoms.html')

@app.route('/api/diagnose', methods=['POST'])
def diagnose():
    data = request.get_json()
    selected_symptoms = [s.lower().strip() for s in data.get('symptoms', [])]
    lang = data.get('lang', 'en')
    
    if not selected_symptoms:
        return jsonify({'error': 'No symptoms provided'}), 400
    
    results = []
    for disease_key, disease_info in DISEASE_DATA.items():
        matched = [s for s in selected_symptoms if s in disease_info['symptoms']]
        if matched:
            match_ratio = len(matched) / len(disease_info['symptoms'])
            if match_ratio >= 0.2:
                if match_ratio >= 0.6:
                    risk = 'high'
                elif match_ratio >= 0.35:
                    risk = 'moderate'
                else:
                    risk = 'low'
                
                lang_data = disease_info.get(lang, disease_info['en'])
                results.append({
                    'disease': lang_data['name'],
                    'risk_level': risk,
                    'match_percentage': round(match_ratio * 100),
                    'matched_symptoms': matched,
                    'causes': lang_data['causes'],
                    'treatment': lang_data['treatment'],
                    'diet': lang_data['diet'],
                    'risk_foods': disease_info['en'].get('risk_foods', []),
                    'safe_foods': disease_info['en'].get('safe_foods', [])
                })
    
    results.sort(key=lambda x: x['match_percentage'], reverse=True)
    
    if 'user_id' in session and results:
        log = SymptomLog(user_id=session['user_id'],
                         symptoms=', '.join(selected_symptoms),
                         disease=results[0]['disease'],
                         risk_level=results[0]['risk_level'])
        db.session.add(log)
        db.session.commit()
    
    return jsonify({'results': results})

#@app.route('/bmi')
#def bmi_page():
    #if 'user_id' not in session:
        #return redirect(url_for('index'))
   # return render_template('bmi.html')


@app.route('/bmi')
def bmi_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    return render_template('bmi.html', user=user)

@app.route('/api/bmi', methods=['POST'])
def calc_bmi():
    data = request.get_json()
    height = float(data['height'])
    weight = float(data['weight'])
    age = int(data.get('age', 25))
    gender = data.get('gender', 'male')
    bmi = round(weight / ((height / 100) ** 2), 1)
    
    if bmi < 18.5:
        category = 'Underweight'
        category_hi = 'कम वजन'
        color = '#3b82f6'
        advice = 'Increase caloric intake with nutrient-dense foods. Consult a nutritionist.'
        advice_hi = 'पोषक तत्वों से भरपूर खाद्य पदार्थों के साथ कैलोरी बढ़ाएं। पोषण विशेषज्ञ से परामर्श करें।'
    elif bmi < 25:
        category = 'Normal Weight'
        category_hi = 'सामान्य वजन'
        color = '#22c55e'
        advice = 'Maintain your current healthy lifestyle with balanced diet and regular exercise.'
        advice_hi = 'संतुलित आहार और नियमित व्यायाम के साथ अपनी स्वस्थ जीवनशैली बनाए रखें।'
    elif bmi < 30:
        category = 'Overweight'
        category_hi = 'अधिक वजन'
        color = '#f59e0b'
        advice = 'Reduce caloric intake, increase physical activity. Consider consulting a dietitian.'
        advice_hi = 'कैलोरी कम करें, शारीरिक गतिविधि बढ़ाएं। आहार विशेषज्ञ से परामर्श करें।'
    else:
        category = 'Obese'
        category_hi = 'मोटापा'
        color = '#ef4444'
        advice = 'Seek medical advice. Significant lifestyle changes needed including diet and exercise.'
        advice_hi = 'चिकित्सा सलाह लें। आहार और व्यायाम सहित महत्वपूर्ण जीवनशैली परिवर्तन की आवश्यकता है।'
    
    # Water recommendation
    water_ml = round(weight * 35)
    
    return jsonify({
        'bmi': bmi, 'category': category, 'category_hi': category_hi,
        'color': color, 'advice': advice, 'advice_hi': advice_hi,
        'water_recommendation': water_ml
    })

@app.route('/diet')
def diet_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    return render_template('diet.html', user=user)

@app.route('/api/diet-plan', methods=['POST'])
def diet_plan():
    data = request.get_json()
    goal = data.get('goal', 'maintain')
    age = int(data.get('age', 25))
    gender = data.get('gender', 'male')
    weight = float(data.get('weight', 70))
    height = float(data.get('height', 170))
    activity = data.get('activity', 'moderate')
    lang = data.get('lang', 'en')
    
    # BMR calculation
    if gender == 'male':
        bmr = 88.362 + (13.397 * weight) + (4.799 * height) - (5.677 * age)
    else:
        bmr = 447.593 + (9.247 * weight) + (3.098 * height) - (4.330 * age)
    
    activity_factors = {'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55, 'active': 1.725, 'very_active': 1.9}
    tdee = bmr * activity_factors.get(activity, 1.55)
    
    if goal == 'lose': calories = tdee - 500
    elif goal == 'gain': calories = tdee + 500
    else: calories = tdee
    
    plans = {
        'en': {
            'lose': {
                'breakfast': ['Oats with fruits and nuts (300 cal)', 'Greek yogurt with berries (250 cal)', 'Vegetable omelette (280 cal)'],
                'lunch': ['Grilled chicken salad (400 cal)', 'Dal with brown rice and veggies (380 cal)', 'Quinoa bowl with vegetables (350 cal)'],
                'dinner': ['Steamed fish with vegetables (350 cal)', 'Lentil soup with salad (300 cal)', 'Paneer tikka with salad (320 cal)'],
                'snacks': ['Apple with peanut butter (150 cal)', 'Handful of almonds (170 cal)', 'Cucumber with hummus (120 cal)'],
                'exercises': ['30 min brisk walking', '20 min cycling', '15 min HIIT', '30 min yoga']
            },
            'gain': {
                'breakfast': ['Banana shake with oats (550 cal)', 'Eggs on whole grain toast with avocado (500 cal)', 'Poha with peanuts (450 cal)'],
                'lunch': ['Rice, dal, sabzi, curd, roti (700 cal)', 'Chicken biryani with raita (650 cal)', 'Pasta with chicken and vegetables (600 cal)'],
                'dinner': ['Paneer curry with roti and rice (600 cal)', 'Grilled chicken with sweet potato (550 cal)', 'Fish curry with rice (580 cal)'],
                'snacks': ['Banana with milk (300 cal)', 'Peanut butter toast (280 cal)', 'Dry fruits mix (300 cal)'],
                'exercises': ['Weight training 3x/week', 'Swimming 2x/week', 'Light jogging 20 min', 'Yoga for recovery']
            },
            'maintain': {
                'breakfast': ['Upma with vegetables (300 cal)', 'Idli sambhar (280 cal)', 'Whole grain cereal with milk (320 cal)'],
                'lunch': ['Chapati, dal, sabzi, salad (500 cal)', 'Brown rice, fish curry, salad (480 cal)', 'Rajma rice with raita (460 cal)'],
                'dinner': ['Khichdi with ghee and papad (400 cal)', 'Roti, paneer sabzi, dal (420 cal)', 'Vegetable pulao with curd (380 cal)'],
                'snacks': ['Fruits (100 cal)', 'Roasted chana (150 cal)', 'Buttermilk (80 cal)'],
                'exercises': ['45 min daily walk', 'Yoga 3x/week', 'Cycling 2x/week', 'Swimming 1x/week']
            }
        },
        'hi': {
            'lose': {
                'breakfast': ['फल और मेवे के साथ ओट्स (300 कैलोरी)', 'बेरीज के साथ ग्रीक योगर्ट (250 कैलोरी)', 'सब्जी आमलेट (280 कैलोरी)'],
                'lunch': ['ग्रिल्ड चिकन सलाद (400 कैलोरी)', 'ब्राउन राइस के साथ दाल और सब्जियां (380 कैलोरी)', 'सब्जियों के साथ क्विनोआ बाउल (350 कैलोरी)'],
                'dinner': ['सब्जियों के साथ स्टीम्ड मछली (350 कैलोरी)', 'सलाद के साथ दाल का सूप (300 कैलोरी)', 'सलाद के साथ पनीर टिक्का (320 कैलोरी)'],
                'snacks': ['पीनट बटर के साथ सेब (150 कैलोरी)', 'मुट्ठी भर बादाम (170 कैलोरी)', 'ह्यूमस के साथ खीरा (120 कैलोरी)'],
                'exercises': ['30 मिनट तेज चाल', '20 मिनट साइकिलिंग', '15 मिनट HIIT', '30 मिनट योग']
            }
        }
    }
    
    lang_plans = plans.get(lang, plans['en'])
    plan = lang_plans.get(goal, lang_plans.get('maintain', plans['en']['maintain']))
    
    return jsonify({
        'calories': round(calories),
        'tdee': round(tdee),
        'bmr': round(bmr),
        'plan': plan,
        'macros': {
            'protein': round(calories * 0.30 / 4),
            'carbs': round(calories * 0.45 / 4),
            'fat': round(calories * 0.25 / 9)
        }
    })

@app.route('/water')
def water_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    today = date.today()
    water_today = db.session.query(db.func.sum(WaterLog.amount_ml)).filter_by(
        user_id=user.id, log_date=today).scalar() or 0
    goal = round((user.weight or 70) * 35) if user.weight else 2450
    return render_template('water.html', user=user, water_today=water_today, goal=goal)

@app.route('/api/water', methods=['POST'])
def log_water():
    data = request.get_json()
    amount = int(data.get('amount', 250))
    log = WaterLog(user_id=session['user_id'], amount_ml=amount, log_date=date.today())
    db.session.add(log)
    db.session.commit()
    today = date.today()
    total = db.session.query(db.func.sum(WaterLog.amount_ml)).filter_by(
        user_id=session['user_id'], log_date=today).scalar() or 0
    return jsonify({'total': total})

@app.route('/nutrition')
def nutrition_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('nutrition.html')

@app.route('/api/nutrition-correlation', methods=['POST'])
def nutrition_correlation():
    data = request.get_json()
    disease = data.get('disease', 'diabetes')
    changes = data.get('changes', {})
    
    correlations = NUTRITION_CORRELATION.get(disease, {})
    results = {}
    for factor, change_val in changes.items():
        if factor in correlations:
            risk_reduction = round(correlations[factor] * change_val, 1)
            results[factor] = min(risk_reduction, 90)
    
    return jsonify({'correlations': results, 'disease': disease})

#@app.route('/vaccination')
#def vaccination_page():
    #if 'user_id' not in session:
      #  return redirect(url_for('index'))
    #user = User.query.get(session['user_id'])
    #vaccinations = Vaccination.query.filter_by(user_id=user.id).all()
   # return render_template('vaccination.html', user=user, vaccinations=vaccinations)




from datetime import date   # make sure this is at the top of app.py

@app.route('/vaccination')
def vaccination_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    user = User.query.get(session['user_id'])
    vaccinations = Vaccination.query.filter_by(user_id=user.id).all()
    today = date.today()    # ← ADD THIS LINE
    return render_template('vaccination.html', user=user, vaccinations=vaccinations, today=today)



@app.route('/api/vaccination', methods=['POST'])
def add_vaccination():
    data = request.get_json()
    vac = Vaccination(
        user_id=session['user_id'],
        vaccine_name=data['vaccine_name'],
        date_taken=datetime.strptime(data['date_taken'], '%Y-%m-%d').date(),
        next_due=datetime.strptime(data['next_due'], '%Y-%m-%d').date() if data.get('next_due') else None,
        status=data.get('status', 'completed')
    )
    db.session.add(vac)
    db.session.commit()
    return jsonify({'success': True, 'id': vac.id})

#@app.route('/api/vaccination/<int:vac_id>', methods=['DELETE'])
#def delete_vaccination(vac_id):
    #vac = Vaccination.query.get_or_404(vac_id)
   # db.session.delete(vac)
   # db.session.commit()
   # return jsonify({'success': True})


@app.route('/api/vaccination/<int:vac_id>', methods=['DELETE'])
def delete_vaccination(vac_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    vac = db.session.get(Vaccination, vac_id)
    if not vac:
        return jsonify({'error': 'Not found'}), 404
    if vac.user_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403
    db.session.delete(vac)
    db.session.commit()
    return jsonify({'success': True})




@app.route('/doctors')
def doctors_page():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    return render_template('doctors.html')

@app.route('/api/update-profile', methods=['POST'])
def update_profile():
    data = request.get_json()
    user = User.query.get(session['user_id'])
    if 'language' in data:
        user.language = data['language']
    if 'weight' in data:
        user.weight = float(data['weight'])
    if 'height' in data:
        user.height = float(data['height'])
    db.session.commit()
    return jsonify({'success': True})

@app.route('/api/symptoms-list')
def symptoms_list():
    all_symptoms = set()
    for disease_info in DISEASE_DATA.values():
        all_symptoms.update(disease_info['symptoms'])
    return jsonify({'symptoms': sorted(list(all_symptoms))})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
