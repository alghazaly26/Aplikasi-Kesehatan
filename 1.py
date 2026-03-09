from flask import Flask, render_template, request, jsonify
from datetime import datetime
import math
import cv2
import numpy as np
from PIL import Image
import io

print("Importing basic libraries...")

app = Flask(__name__)

print("App initialized.")

def detect_food_by_filename(filename):
    """Detect food based on filename keywords - Limited to 7 categories"""
    filename_lower = filename.lower()

    # Food name mappings based on filename keywords - Only 7 categories
    food_mappings = {
        "daging ayam": ["daging ayam", "ayam", "daging_ayam", "daging-ayam", "chicken", "ayam_goreng", "ayam-goreng"],
        "bubur": ["bubur", "porridge", "bubur_kacang_hijau", "bubur-kacang-hijau"],
        "daging sapi": ["daging sapi", "sapi", "daging_sapi", "daging-sapi", "beef", "daging_sapi_goreng", "daging-sapi-goreng"],
        "daging ikan": ["daging ikan", "ikan", "daging_ikan", "daging-ikan", "fish", "ikan_goreng", "ikan-goreng"],
        "teh": ["teh", "tea"],
        "kopi": ["kopi", "coffee"],
        "susu": ["susu", "milk", "susu_sapi", "susu-sapi"]
    }

    for food_name, keywords in food_mappings.items():
        for keyword in keywords:
            if keyword in filename_lower:
                return food_name

    return None

def analyze_nutrition_health(nutrition_data, food_name):
    """Analyze nutrition data to determine health status"""
    try:
        # Extract nutritional values
        kalori = int(nutrition_data.get("kalori", "0 kcal").split()[0])
        protein = int(nutrition_data.get("protein", "0g").rstrip('g'))
        karbohidrat = int(nutrition_data.get("karbohidrat", "0g").rstrip('g'))
        lemak = int(nutrition_data.get("lemak", "0g").rstrip('g'))
        serat = int(nutrition_data.get("serat", "0g").rstrip('g'))
        gula = int(nutrition_data.get("gula", "0g").rstrip('g'))

        # Health analysis criteria
        analysis = {
            "kalori_status": "rendah" if kalori < 100 else "sedang" if kalori < 300 else "tinggi",
            "protein_status": "baik" if protein >= 5 else "kurang",
            "lemak_status": "rendah" if lemak < 5 else "sedang" if lemak < 15 else "tinggi",
            "serat_status": "baik" if serat >= 3 else "kurang",
            "karbohidrat_status": "rendah" if karbohidrat < 10 else "sedang" if karbohidrat < 30 else "tinggi",
            "gula_status": "rendah" if gula < 5 else "sedang" if gula < 15 else "tinggi"
        }

        # Overall health classification (now including sugar)
        # Special criteria for high protein foods (like fish)
        if (protein >= 20 and lemak < 15 and gula < 5 and kalori < 300):
            overall_health = "Sehat"
            health_score = 9
        elif (protein >= 5 and serat >= 3 and lemak < 10 and kalori < 200 and gula < 5):
            overall_health = "Sehat"
            health_score = 9
        elif (protein >= 3 and serat >= 2 and lemak < 15 and gula < 10):
            overall_health = "Cukup Sehat"
            health_score = 7
        elif (lemak >= 15 or kalori >= 300 or gula >= 15):
            overall_health = "Kurang Sehat"
            health_score = 4
        else:
            overall_health = "Tidak Sehat"
            health_score = 2

        return {
            "analysis": analysis,
            "overall_health": overall_health,
            "health_score": health_score,
            "recommendations": get_health_recommendations(analysis, overall_health, food_name)
        }

    except Exception as e:
        return {
            "analysis": {},
            "overall_health": "Tidak Diketahui",
            "health_score": 0,
            "recommendations": ["Data nutrisi tidak lengkap untuk analisis kesehatan"]
        }

def get_health_recommendations(analysis, overall_health, food_name):
    """Generate health recommendations based on nutritional analysis"""
    # Determine if it's a beverage or food
    beverages = ["teh", "kopi", "susu"]
    is_beverage = food_name.lower() in beverages
    item_type = "minuman" if is_beverage else "makanan"

    recommendations = []

    if overall_health == "Sehat":
        recommendations.append(f"✅ {item_type.title()} ini sangat baik untuk kesehatan Anda!")
        if analysis.get("protein_status") == "baik":
            recommendations.append("💪 Sumber protein yang baik")
        if analysis.get("serat_status") == "baik":
            recommendations.append("🌱 Kaya serat untuk pencernaan")
        if analysis.get("gula_status") == "rendah":
            recommendations.append("🍃 Rendah gula, aman untuk diabetes")
    elif overall_health == "Cukup Sehat":
        recommendations.append(f"⚖️ {item_type.title()} ini cukup sehat, tapi perhatikan porsinya")
        if analysis.get("lemak_status") == "tinggi":
            recommendations.append("⚠️ Perhatikan kadar lemaknya")
        if analysis.get("gula_status") == "sedang":
            recommendations.append("🍬 Kandungan gula sedang, konsumsi dengan bijak")
        if analysis.get("gula_status") == "tinggi":
            recommendations.append("🚨 Tinggi gula! Hindari untuk penderita diabetes")
    else:
        recommendations.append(f"⚠️ {item_type.title()} ini kurang sehat, batasi konsumsinya")
        if analysis.get("kalori_status") == "tinggi":
            recommendations.append("🔥 Tinggi kalori, kurangi porsi")
        if analysis.get("lemak_status") == "tinggi":
            recommendations.append("🥑 Tinggi lemak, konsumsi secukupnya")
        if analysis.get("gula_status") == "tinggi":
            recommendations.append("🚨 Tinggi gula! Sangat tidak baik untuk kesehatan")

    return recommendations

def detect_food_ai(image):
    # Enhanced color-based detection with more sophisticated analysis
    # Convert PIL to numpy array
    image = np.array(image)

    # Resize for faster processing
    image = cv2.resize(image, (100, 100))

    # Get average color
    avg_color = np.mean(image, axis=(0, 1))
    r, g, b = avg_color

    # Calculate color ratios and saturation
    total = r + g + b
    if total == 0:
        return "tidak dikenali"

    r_ratio = r / total
    g_ratio = g / total
    b_ratio = b / total

    # Calculate saturation (simple version)
    max_rgb = max(r, g, b)
    min_rgb = min(r, g, b)
    saturation = (max_rgb - min_rgb) / max_rgb if max_rgb > 0 else 0

    # Enhanced detection logic with more foods and better accuracy
    # Green foods (vegetables)
    if g > r and g > b and g > 80 and g_ratio > 0.35:
        if saturation > 0.3:
            return "sayur bayam"  # Dark green
        else:
            return "sayur brokoli"  # Lighter green

    # Red foods (fruits/meats)
    elif r > g and r > b and r > 120:
        if g > 100 and b < 80:  # Orange-red
            return "buah jeruk"
        elif saturation > 0.4:
            return "buah apel"  # Bright red
        else:
            return "buah tomat"  # Dull red

    # Yellow/Orange foods
    elif r > 180 and g > 120 and b < 100:
        if g > r * 0.8:
            return "buah pisang"  # Yellow
        else:
            return "wortel"  # Orange

    # Brown foods (meats, grains)
    elif r > 100 and g > 80 and b < 70 and saturation < 0.3:
        if r > g + 20:
            return "ayam goreng"  # Reddish brown
        else:
            return "kentang"  # Brown

    # White/Cream foods
    elif r > 160 and g > 160 and b > 160 and saturation < 0.2:
        if abs(r - g) < 20 and abs(r - b) < 20:
            return "nasi putih"  # Pure white
        else:
            return "susu"  # Off-white

    # Dark foods (chocolate, coffee)
    elif r < 100 and g < 100 and b < 100 and saturation < 0.3:
        if r > g and r > b:
            return "coklat"  # Dark brown
        else:
            return "kopi"  # Dark

    # Blue/Purple foods (rare)
    elif b > r and b > g and b > 120:
        return "buah blueberry"  # Blue fruit

    # Yellow foods
    elif r > 180 and g > 180 and b < 120:
        return "jus jeruk"  # Yellow liquid

    # Default fallback
    else:
        return "tidak dikenali"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate_bmi', methods=['POST'])
def calculate_bmi():
    try:
        tinggi = float(request.form['tinggi']) / 100  # cm to m
        berat = float(request.form['berat'])
        bmi = berat / (tinggi ** 2)
        if bmi < 18.5:
            kategori = "Underweight"
        elif 18.5 <= bmi < 25:
            kategori = "Normal"
        elif 25 <= bmi < 30:
            kategori = "Overweight"
        else:
            kategori = "Obese"
        return jsonify({'result': f'''
        <div class="result-card info animate__animated animate__fadeInUp">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-weight"></i> Hasil BMI
                </h6>
                <p class="card-text">
                    <strong>BMI: {bmi:.2f}</strong><br>
                    <strong>Kategori: {kategori}</strong>
                </p>
            </div>
        </div>'''})
    except ValueError:
        return jsonify({'result': "Masukkan angka yang valid!"})

@app.route('/calculate_age', methods=['POST'])
def calculate_age():
    try:
        tanggal_lahir = datetime.strptime(request.form['tanggal'], "%Y-%m-%d")
        hari_ini = datetime.now()
        umur = hari_ini.year - tanggal_lahir.year - ((hari_ini.month, hari_ini.day) < (tanggal_lahir.month, tanggal_lahir.day))
        return jsonify({'result': f'''
        <div class="result-card info animate__animated animate__fadeInUp">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-birthday-cake"></i> Hasil Perhitungan Umur
                </h6>
                <p class="card-text">
                    <strong>Umur: {umur} tahun</strong>
                </p>
            </div>
        </div>'''})
    except ValueError:
        return jsonify({'result': '''
        <div class="result-card danger animate__animated animate__shakeX">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-exclamation-triangle"></i> Format Tanggal Salah
                </h6>
                <p class="card-text">Format tanggal: YYYY-MM-DD</p>
            </div>
        </div>'''})

@app.route('/calculate_calories', methods=['POST'])
def calculate_calories():
    try:
        usia = int(request.form['usia'])
        tinggi = float(request.form['tinggi'])
        berat = float(request.form['berat'])
        gender = request.form['gender']
        aktivitas = request.form['aktivitas']

        if gender == "Laki-laki":
            bmr = 88.362 + (13.397 * berat) + (4.799 * tinggi) - (5.677 * usia)
        else:
            bmr = 447.593 + (9.247 * berat) + (3.098 * tinggi) - (4.330 * usia)

        faktor_aktivitas = {"Sedentary": 1.2, "Lightly active": 1.375, "Moderately active": 1.55, "Very active": 1.725, "Extra active": 1.9}
        kalori = bmr * faktor_aktivitas[aktivitas]
        return jsonify({'result': f'''
        <div class="result-card success animate__animated animate__fadeInUp">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-fire"></i> Kebutuhan Kalori Harian
                </h6>
                <p class="card-text">
                    <strong>Kalori Harian: {kalori:.0f} kcal</strong><br>
                    <small class="text-muted">Berdasarkan BMR dan tingkat aktivitas</small>
                </p>
            </div>
        </div>'''})
    except ValueError:
        return jsonify({'result': '''
        <div class="result-card danger animate__animated animate__shakeX">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-exclamation-triangle"></i> Input Error
                </h6>
                <p class="card-text">Masukkan data yang valid!</p>
            </div>
        </div>'''})

@app.route('/detect_blood_pressure', methods=['POST'])
def detect_blood_pressure():
    try:
        sistolik = float(request.form['sistolik_detect'])
        diastolik = float(request.form['diastolik_detect'])
        
        if sistolik < 120 and diastolik < 80:
            status = "Normal"
        else:
            status = "Tidak Normal"
        
        return jsonify({'result': f'''
        <div class="result-card {'success' if status == 'Normal' else 'warning'} animate__animated animate__fadeInUp">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-heart"></i> Hasil Deteksi Tekanan Darah
                </h6>
                <p class="card-text">
                    <strong>Tekanan Darah: {sistolik}/{diastolik} mmHg</strong><br>
                    <strong>Status: {status}</strong>
                </p>
            </div>
        </div>'''})
    except ValueError:
        return jsonify({'result': '''
        <div class="result-card danger animate__animated animate__shakeX">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-exclamation-triangle"></i> Input Error
                </h6>
                <p class="card-text">Masukkan angka yang valid!</p>
            </div>
        </div>'''})

@app.route('/detect_food', methods=['POST'])
def detect_food():
    try:
        file = request.files['gambar']
        kondisi = request.form.getlist('kondisi')

        # Validate that at least one health condition is selected
        if not kondisi:
            return jsonify({'result': '''
        <div class="result-card danger animate__animated animate__shakeX">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-exclamation-triangle"></i> Kondisi Kesehatan Belum Dipilih
                </h6>
                <p class="card-text">Pilih minimal satu kondisi kesehatan terlebih dahulu untuk melanjutkan deteksi makanan.</p>
            </div>
        </div>'''})

        # First, try to detect food by filename
        filename = file.filename.lower()
        food_name = detect_food_by_filename(filename)

        # If filename detection fails, use image analysis
        if not food_name:
            # Open image with PIL
            image = Image.open(io.BytesIO(file.read()))
            # AI detection using image analysis
            food_name = detect_food_ai(image)
        else:
            # Reset file pointer for potential future use
            file.seek(0)

        # Nutrition data (per 100g serving) - Limited to 7 categories
        nutrition_data = {
            "daging ayam": {
                "kalori": "165 kcal",
                "protein": "31g",
                "karbohidrat": "0g",
                "lemak": "4g",
                "serat": "0g"
            },
            "bubur": {
                "kalori": "120 kcal",
                "protein": "4g",
                "karbohidrat": "20g",
                "lemak": "2g",
                "serat": "3g"
            },
            "daging sapi": {
                "kalori": "250 kcal",
                "protein": "26g",
                "karbohidrat": "0g",
                "lemak": "17g",
                "serat": "0g"
            },
            "daging ikan": {
                "kalori": "206 kcal",
                "protein": "22g",
                "karbohidrat": "0g",
                "lemak": "12g",
                "serat": "0g"
            },
            "teh": {
                "kalori": "1 kcal",
                "protein": "0g",
                "karbohidrat": "0g",
                "lemak": "0g",
                "serat": "0g",
                "gula": "0g"
            },
            "kopi": {
                "kalori": "2 kcal",
                "protein": "0g",
                "karbohidrat": "0g",
                "lemak": "0g",
                "serat": "0g",
                "gula": "0g"
            },
            "susu": {
                "kalori": "61 kcal",
                "protein": "3g",
                "karbohidrat": "5g",
                "lemak": "3g",
                "serat": "0g",
                "gula": "5g"
            }
        }
        
        # Get nutrition info
        nutrition = nutrition_data.get(food_name, {})

        # Analyze nutrition for health classification
        if nutrition:
            health_analysis = analyze_nutrition_health(nutrition, food_name)
            status = health_analysis["overall_health"]
            health_score = health_analysis["health_score"]
            tips = " • ".join(health_analysis["recommendations"])
        else:
            status = "Tidak Diketahui"
            health_score = 0
            tips = "Data nutrisi tidak tersedia untuk analisis kesehatan."
            health_analysis = {"recommendations": []}

        # Define foods that are good for specific conditions
        good_for_conditions = {
            "daging ikan": ["hipertensi", "jantung", "diabetes"],
            "teh": ["hipertensi", "jantung", "diabetes"],
            "kopi": ["hipertensi", "jantung", "diabetes"],
            "susu": ["hipertensi", "jantung", "diabetes"],
            "bubur": ["diabetes"],
            "daging ayam": ["diabetes"],
            "daging sapi": ["diabetes"]
        }

        # Define foods that should be limited for specific conditions
        limit_for_conditions = {
            "daging ayam": ["hipertensi", "jantung"],
            "daging sapi": ["hipertensi", "jantung"]
        }

        # Determine conditions to avoid based on nutritional content
        avoid_for = []
        if nutrition:
            kalori = int(nutrition.get("kalori", "0 kcal").split()[0])
            lemak = int(nutrition.get("lemak", "0g").rstrip('g'))

            if kalori >= 300 or lemak >= 15:
                avoid_for.extend(["obesitas", "jantung"])
            if kalori >= 250:
                avoid_for.extend(["diabetes"])
            if lemak >= 20:
                avoid_for.extend(["hipertensi"])

        nutrition_str = ""
        if nutrition:
            nutrition_str = "<br><br>📈 <strong>Kandungan Nutrisi (per 100g):</strong><br>" + "<br>".join([f"• {k.title()}: {v}" for k, v in nutrition.items()])

        # Health analysis details
        analysis_str = ""
        if "analysis" in health_analysis and health_analysis["analysis"]:
            analysis_str = "<br><br>🔍 <strong>Analisis Kesehatan:</strong><br>" + "<br>".join([f"• {k.replace('_', ' ').title()}: {v.title()}" for k, v in health_analysis["analysis"].items()])

        rekomendasi = ""
        if kondisi:
            # Determine if it's a beverage or food
            beverages = ["teh", "kopi", "susu"]
            is_beverage = food_name.lower() in beverages
            item_type = "minuman" if is_beverage else "makanan"

            # Check if food is good for selected conditions
            good_conditions = good_for_conditions.get(food_name, [])
            selected_good = set(kondisi) & set(good_conditions)
            
            # Check if food should be limited for selected conditions
            limited_conditions = limit_for_conditions.get(food_name, [])
            selected_limited = set(kondisi) & set(limited_conditions)
            
            if selected_good:
                rekomendasi = f"<br><br>✅ <strong>Rekomendasi untuk kondisi:</strong> {', '.join(selected_good)}<br>{item_type.title()} ini sangat baik untuk kondisi kesehatan Anda, kaya nutrisi dan aman dikonsumsi."
            elif selected_limited:
                rekomendasi = f"<br><br>⚠️ <strong>Pembatasan untuk kondisi:</strong> {', '.join(selected_limited)}<br>{item_type.title()} ini sebaiknya dibatasi porsinya untuk kondisi kesehatan Anda. Konsultasikan dengan dokter."
            elif avoid_for:
                overlapping = set(kondisi) & set(avoid_for)
                if overlapping:
                    rekomendasi = f"<br><br>⚠️ <strong>Perhatian untuk kondisi:</strong> {', '.join(overlapping)}<br>{item_type.title()} ini sebaiknya dikonsumsi secukupnya atau dikonsultasikan dengan dokter."

        detection_method = "nama file" if detect_food_by_filename(filename) else "analisis gambar"

        # Create styled result boxes
        # Determine if it's a beverage or food for display
        beverages = ["teh", "kopi", "susu"]
        is_beverage = food_name.lower() in beverages
        item_type_display = "Minuman" if is_beverage else "Makanan"
        
        # Determine theme color based on status
        theme_color = 'success' if status == 'Sehat' else 'warning' if status == 'Cukup Sehat' else 'danger'
        
        # Icon mapping for nutrition
        nutri_icons = {
            "kalori": "fa-fire",
            "protein": "fa-dumbbell",
            "karbohidrat": "fa-bread-slice",
            "lemak": "fa-tint",
            "serat": "fa-leaf",
            "gula": "fa-cube"
        }

        # --- UI/UX Modernization: Build HTML components separately ---

        # 1. Header Card
        header_html = f'''
        <div class="card shadow-sm mb-3 border-start-0 border-top-0 border-bottom-0" style="border-left: 5px solid var(--{theme_color}-color) !important;">
            <div class="card-body">
                <div class="d-flex justify-content-between align-items-center">
                    <div>
                        <h5 class="card-title fw-bold mb-1 text-capitalize">{food_name}</h5>
                        <span class="badge bg-light text-dark rounded-pill me-1 fw-normal">{item_type_display}</span>
                        <small class="text-muted" style="font-size: 0.8rem;">via {detection_method}</small>
                    </div>
                    <div class="text-end">
                        <div class="h5 mb-1 fw-bold text-{theme_color}">{status}</div>
                        <div class="progress" style="height: 8px; width: 100px;" title="Skor: {health_score}/10">
                            <div class="progress-bar bg-{theme_color}" role="progressbar" style="width: {health_score * 10}%" aria-valuenow="{health_score}" aria-valuemin="0" aria-valuemax="10"></div>
                        </div>
                    </div>
                </div>
                <hr class="my-2">
                <small class="text-muted">{tips}</small>
            </div>
        </div>
        '''

        # 2. Nutrition Card
        nutrition_html = ""
        if nutrition:
            nutrition_grid = ""
            for k, v in nutrition.items():
                icon = nutri_icons.get(k, "fa-circle")
                nutrition_grid += f'''
                <div class="col-6 col-md-4 mb-2">
                    <div class="d-flex align-items-center">
                        <i class="fas {icon} fa-fw me-2 text-secondary"></i>
                        <div>
                            <strong class="d-block" style="font-size: 0.9rem;">{v}</strong>
                            <small class="text-muted text-capitalize" style="font-size: 0.75rem;">{k}</small>
                        </div>
                    </div>
                </div>'''
            
            nutrition_html = f'''
            <div class="col-lg-7 mb-3 mb-lg-0">
                <div class="card h-100 shadow-sm">
                    <div class="card-body">
                        <h6 class="card-title fw-bold"><i class="fas fa-chart-pie me-2 text-primary"></i>Nutrisi (per 100g)</h6>
                        <div class="row mt-3">
                            {nutrition_grid}
                        </div>
                    </div>
                </div>
            </div>
            '''

        # 3. Analysis Card
        analysis_html = ""
        if "analysis" in health_analysis and health_analysis["analysis"]:
            analysis_rows = ""
            for k, v in health_analysis["analysis"].items():
                label = k.replace("_status", "").title()
                badge_color = "success" if v in ["baik", "rendah"] and k != "protein_status" else "warning" if v == "sedang" else "danger"
                if k == "protein_status" and v == "kurang": badge_color = "warning"
                if k == "serat_status" and v == "kurang": badge_color = "warning"
                
                analysis_rows += f'''
                <li class="list-group-item d-flex justify-content-between align-items-center border-0 px-0">
                    <span>{label}</span>
                    <span class="badge bg-{badge_color} rounded-pill fw-normal">{v.title()}</span>
                </li>'''
                
            analysis_html = f'''
            <div class="col-lg-5">
                <div class="card h-100 shadow-sm">
                    <div class="card-body">
                        <h6 class="card-title fw-bold"><i class="fas fa-microscope me-2 text-primary"></i>Analisis Detail</h6>
                        <ul class="list-group list-group-flush mt-3">
                            {analysis_rows}
                        </ul>
                    </div>
                </div>
            </div>
            '''

        # 4. Recommendation Alert
        rekomendasi_html = ""
        if rekomendasi:
            clean_rec = rekomendasi.replace('<br><br>', '<div class="mb-2"></div>').replace('✅', '').replace('⚠️', '')
            rec_icon = "check-circle" if "✅" in rekomendasi else "exclamation-circle"
            
            rekomendasi_html = f'''
            <div class="alert alert-{theme_color} d-flex align-items-start mt-3 shadow-sm" role="alert">
                <i class="fas fa-{rec_icon} fa-lg me-3 mt-1"></i>
                <div>
                    <h6 class="alert-heading fw-bold">Rekomendasi</h6>
                    <div class="small">{clean_rec}</div>
                </div>
            </div>
            '''

        # 5. Assemble Final HTML
        result_html = f'''
        <div class="animate__animated animate__fadeInUp">
            {header_html}
            <div class="row animate__animated animate__fadeInUp" style="animation-delay: 0.1s;">
                {nutrition_html}
                {analysis_html}
            </div>
            <div class="animate__animated animate__fadeInUp" style="animation-delay: 0.2s;">
                {rekomendasi_html}
            </div>
        </div>
        '''

        return jsonify({'result': result_html})
    except Exception as e:
        return jsonify({'result': f'''
        <div class="result-card danger animate__animated animate__shakeX">
            <div class="card-body">
                <h6 class="card-title">
                    <i class="fas fa-exclamation-triangle"></i> Error
                </h6>
                <p class="card-text">{str(e)}</p>
            </div>
        </div>'''})

if __name__ == '__main__':
    app.run(debug=True)