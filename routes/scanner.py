import os
import json
from flask import Blueprint, render_template, request, session, jsonify, current_app
from models.database import get_db
from utils.helpers import login_required, save_image, mock_ai_predict

scanner_bp = Blueprint('scanner', __name__)


@scanner_bp.route('/scanner')
@login_required
def index():
    user_id = session['user_id']
    db = get_db()
    plants = db.execute(
        'SELECT id, name FROM plants WHERE user_id = ? ORDER BY name ASC',
        (user_id,)
    ).fetchall()
    db.close()
    return render_template('scanner.html', active_page='scanner', plants=plants)


@scanner_bp.route('/scanner/analyze', methods=['POST'])
@login_required
def analyze():
    user_id = session['user_id']

    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image provided'})

    file = request.files['image']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'})

    plant_id = request.form.get('plant_id') or None
    plant_name = request.form.get('plant_name', 'Unknown Plant')

    upload_dir = os.path.join(current_app.root_path, current_app.config['UPLOAD_FOLDER'], 'scans')
    filename = save_image(file, upload_dir)

    if not filename:
        return jsonify({'success': False, 'error': 'Invalid file type. Please upload an image.'})

    result = mock_ai_predict()
    image_path = f'uploads/scans/{filename}'

    db = get_db()
    cur = db.execute(
        """INSERT INTO scans
           (user_id, plant_id, plant_name, image_path, disease_name, disease_key,
            confidence, severity, treatment, prevention, description, is_healthy)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, plant_id, plant_name, image_path,
         result['name'], result['key'],
         result['confidence'], result['severity'],
         result['treatment'], result['prevention'],
         result['description'], result['is_healthy'])
    )
    scan_id = cur.lastrowid

    # Update plant health status if plant selected
    if plant_id:
        status = 'healthy' if result['is_healthy'] else 'diseased'
        db.execute(
            'UPDATE plants SET health_status = ? WHERE id = ? AND user_id = ?',
            (status, plant_id, user_id)
        )

    # Log activity
    action_desc = f"Scan completed for {plant_name}"
    if result['is_healthy']:
        icon, color = 'fa-check-circle', 'green'
        desc = f"Plant is healthy — {result['confidence']}% confidence"
    else:
        icon, color = 'fa-virus', 'red'
        desc = f"Detected: {result['name']} ({result['confidence']}% confidence)"

    db.execute(
        'INSERT INTO activities (user_id, action, description, icon, color) VALUES (?, ?, ?, ?, ?)',
        (user_id, action_desc, desc, icon, color)
    )

    db.commit()
    db.close()

    return jsonify({
        'success': True,
        'scan_id': scan_id,
        'image_path': image_path,
        'disease_name': result['name'],
        'disease_key': result['key'],
        'confidence': result['confidence'],
        'severity': result['severity'],
        'treatment': result['treatment'],
        'prevention': result['prevention'],
        'description': result['description'],
        'is_healthy': result['is_healthy'],
    })


@scanner_bp.route('/scanner/result/<int:scan_id>')
@login_required
def result(scan_id):
    db = get_db()
    scan = db.execute(
        'SELECT * FROM scans WHERE id = ? AND user_id = ?',
        (scan_id, session['user_id'])
    ).fetchone()
    db.close()
    if not scan:
        from flask import abort
        abort(404)
    return render_template('scanner_result.html', scan=scan, active_page='scanner')
