import random
import os
import uuid
from functools import wraps
from flask import session, redirect, url_for, flash
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file, folder):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        os.makedirs(folder, exist_ok=True)
        filepath = os.path.join(folder, filename)
        file.save(filepath)
        return filename
    return None


DISEASES = {
    'healthy': {
        'name': 'Healthy Plant',
        'severity': 'none',
        'description': 'The plant appears to be in excellent health with no visible signs of disease, pest infestation, or nutritional deficiency. Leaf color, texture, and overall structure look optimal.',
        'treatment': 'No treatment required. Continue your current care routine: water consistently, ensure adequate sunlight, and maintain proper fertilization schedule.',
        'prevention': 'Continue regular monitoring, maintain proper spacing between plants, and apply preventive foliar sprays during high-humidity periods.',
    },
    'early_blight': {
        'name': 'Early Blight (Alternaria solani)',
        'severity': 'moderate',
        'description': 'Early blight is a common fungal disease characterized by dark brown to black spots with concentric rings (target pattern) on older leaves, eventually causing yellowing and defoliation.',
        'treatment': 'Apply copper-based fungicide or mancozeb (2g/L) every 7-10 days. Remove and destroy infected leaves immediately. Improve air circulation around plants.',
        'prevention': 'Use certified disease-free seeds, practice 2-3 year crop rotation, avoid overhead irrigation, maintain proper plant spacing, and remove plant debris after harvest.',
    },
    'late_blight': {
        'name': 'Late Blight (Phytophthora infestans)',
        'severity': 'severe',
        'description': 'Late blight is a highly destructive oomycete disease causing water-soaked, irregular dark lesions on leaves with white mold on undersides. Can devastate entire fields rapidly.',
        'treatment': 'Apply metalaxyl + mancozeb fungicide immediately. Remove severely infected plants. Avoid watering at night. Apply every 5-7 days during humid conditions.',
        'prevention': 'Plant resistant varieties, use certified disease-free seed potatoes, practice crop rotation, apply preventive fungicides before disease onset, ensure good drainage.',
    },
    'powdery_mildew': {
        'name': 'Powdery Mildew (Erysiphe cichoracearum)',
        'severity': 'mild',
        'description': 'Powdery mildew appears as white to gray powdery spots on leaf surfaces, stems, and buds. It thrives in warm, dry climates and can reduce photosynthesis and yield.',
        'treatment': 'Apply sulfur-based fungicide or potassium bicarbonate spray. Neem oil solution (5ml/L) is an effective organic option. Remove heavily infected leaves.',
        'prevention': 'Plant resistant varieties, ensure good air circulation, avoid excessive nitrogen fertilization, apply preventive sulfur sprays in dry weather.',
    },
    'leaf_rust': {
        'name': 'Leaf Rust (Puccinia spp.)',
        'severity': 'moderate',
        'description': 'Leaf rust presents as orange-brown pustules (uredinia) on leaf surfaces, causing significant yield losses. The pustules release spores that spread rapidly under favorable conditions.',
        'treatment': 'Apply triazole fungicides (tebuconazole, propiconazole) at first sign of disease. Repeat every 14 days. Ensure thorough coverage of leaf surfaces.',
        'prevention': 'Grow rust-resistant varieties, apply preventive fungicides, monitor fields regularly especially during cool, moist weather, and practice crop rotation.',
    },
    'bacterial_blight': {
        'name': 'Bacterial Blight (Xanthomonas oryzae)',
        'severity': 'severe',
        'description': 'Bacterial blight causes water-soaked to yellowish leaf margins that turn brown, giving leaves a scorched appearance. Bacterial ooze may be visible in humid conditions.',
        'treatment': 'Apply copper hydroxide or streptomycin solution. Remove infected plant material. Avoid working in fields when wet to prevent spread. Ensure proper drainage.',
        'prevention': 'Use certified disease-free seeds, plant resistant varieties, avoid high nitrogen fertilization, practice balanced nutrition, maintain proper field drainage.',
    },
    'root_rot': {
        'name': 'Root Rot (Phytophthora / Fusarium spp.)',
        'severity': 'severe',
        'description': 'Root rot causes roots to turn brown and mushy, leading to wilting, yellowing, and plant collapse. Overwatering and poor drainage are primary contributing factors.',
        'treatment': 'Improve soil drainage immediately. Apply Trichoderma-based biocontrol agents. Drench with metalaxyl fungicide. Remove severely affected plants to prevent spread.',
        'prevention': 'Ensure excellent soil drainage, avoid overwatering, use raised beds, treat seeds with fungicide before planting, practice crop rotation with non-host crops.',
    },
    'anthracnose': {
        'name': 'Anthracnose (Colletotrichum spp.)',
        'severity': 'moderate',
        'description': 'Anthracnose causes sunken, dark lesions on fruits, leaves, and stems. Affects a wide range of crops. High humidity and warm temperatures favor disease development.',
        'treatment': 'Apply mancozeb or copper-based fungicide. Remove infected plant debris. Ensure good air circulation. Avoid wetting foliage during irrigation.',
        'prevention': 'Use disease-free seed/planting material, practice crop rotation, avoid overhead irrigation, apply preventive fungicides during humid weather, maintain field hygiene.',
    },
    'mosaic_virus': {
        'name': 'Mosaic Virus (TMV / CMV)',
        'severity': 'moderate',
        'description': 'Mosaic virus causes mottled yellow-green discoloration of leaves, leaf distortion, stunted growth, and reduced yield. Spread by aphids and infected plant material.',
        'treatment': 'No cure for viral infections. Remove and destroy infected plants promptly. Control aphid vectors with insecticides or reflective mulches. Disinfect tools between plants.',
        'prevention': 'Use virus-free certified seeds, plant resistant varieties, control insect vectors (especially aphids), avoid tobacco products near plants, practice strict field hygiene.',
    },
    'nutrient_deficiency': {
        'name': 'Nutrient Deficiency (N/P/K)',
        'severity': 'mild',
        'description': 'Nutrient deficiency shows as yellowing of leaves (nitrogen), purple discoloration (phosphorus), or brown leaf margins (potassium). Growth may be stunted and yields reduced.',
        'treatment': 'Conduct soil test to identify specific deficiency. Apply appropriate fertilizer: urea for nitrogen, DAP for phosphorus, MOP for potassium. Foliar spray for quick correction.',
        'prevention': 'Conduct regular soil testing, maintain balanced fertilization program, use organic matter to improve soil health, maintain proper soil pH for nutrient availability.',
    },
}


def mock_ai_predict():
    """Simulate AI prediction with realistic results."""
    # Weighted distribution: 35% healthy, 65% various diseases
    disease_weights = {
        'healthy': 35,
        'early_blight': 12,
        'late_blight': 8,
        'powdery_mildew': 10,
        'leaf_rust': 9,
        'bacterial_blight': 7,
        'root_rot': 5,
        'anthracnose': 6,
        'mosaic_virus': 5,
        'nutrient_deficiency': 3,
    }

    keys = list(disease_weights.keys())
    weights = list(disease_weights.values())
    chosen_key = random.choices(keys, weights=weights, k=1)[0]
    disease = DISEASES[chosen_key].copy()

    if chosen_key == 'healthy':
        confidence = round(random.uniform(88, 99), 1)
    elif disease['severity'] == 'severe':
        confidence = round(random.uniform(78, 95), 1)
    elif disease['severity'] == 'moderate':
        confidence = round(random.uniform(72, 92), 1)
    else:
        confidence = round(random.uniform(68, 88), 1)

    disease['key'] = chosen_key
    disease['confidence'] = confidence
    disease['is_healthy'] = 1 if chosen_key == 'healthy' else 0
    return disease
