from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models.database import get_db
from utils.helpers import login_required

settings_bp = Blueprint('settings', __name__)

LANGUAGES = [
    {'code': 'en', 'name': 'English'},
    {'code': 'sw', 'name': 'Swahili'},
    {'code': 'fr', 'name': 'French'},
    {'code': 'es', 'name': 'Spanish'},
    {'code': 'pt', 'name': 'Portuguese'},
    {'code': 'ar', 'name': 'Arabic'},
    {'code': 'zh', 'name': 'Chinese'},
    {'code': 'hi', 'name': 'Hindi'},
]

THEMES = ['light', 'dark']


@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def index():
    user_id = session['user_id']
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    db.close()

    return render_template('settings.html',
        active_page='settings',
        user=user,
        languages=LANGUAGES,
        themes=THEMES,
    )


@settings_bp.route('/settings/profile', methods=['POST'])
@login_required
def update_profile():
    user_id = session['user_id']
    full_name = request.form.get('full_name', '').strip()
    username = request.form.get('username', '').strip()
    email = request.form.get('email', '').strip()

    if not username or not email:
        flash('Username and email are required.', 'error')
        return redirect(url_for('settings.index'))

    db = get_db()
    conflict = db.execute(
        'SELECT id FROM users WHERE (email = ? OR username = ?) AND id != ?',
        (email, username, user_id)
    ).fetchone()

    if conflict:
        db.close()
        flash('Email or username already taken.', 'error')
        return redirect(url_for('settings.index'))

    db.execute(
        'UPDATE users SET full_name = ?, username = ?, email = ? WHERE id = ?',
        (full_name, username, email, user_id)
    )
    db.commit()
    db.close()

    session['username'] = username
    session['email'] = email
    flash('Profile updated successfully!', 'success')
    return redirect(url_for('settings.index'))


@settings_bp.route('/settings/password', methods=['POST'])
@login_required
def change_password():
    user_id = session['user_id']
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    confirm_password = request.form.get('confirm_password', '')

    if len(new_password) < 6:
        flash('New password must be at least 6 characters.', 'error')
        return redirect(url_for('settings.index'))

    if new_password != confirm_password:
        flash('New passwords do not match.', 'error')
        return redirect(url_for('settings.index'))

    db = get_db()
    user = db.execute('SELECT password FROM users WHERE id = ?', (user_id,)).fetchone()

    if not check_password_hash(user['password'], current_password):
        db.close()
        flash('Current password is incorrect.', 'error')
        return redirect(url_for('settings.index'))

    db.execute(
        'UPDATE users SET password = ? WHERE id = ?',
        (generate_password_hash(new_password), user_id)
    )
    db.commit()
    db.close()

    flash('Password changed successfully!', 'success')
    return redirect(url_for('settings.index'))


@settings_bp.route('/settings/preferences', methods=['POST'])
@login_required
def update_preferences():
    user_id = session['user_id']
    language = request.form.get('language', 'en')
    theme = request.form.get('theme', 'light')
    notifications_email = 1 if request.form.get('notifications_email') else 0
    notifications_push = 1 if request.form.get('notifications_push') else 0

    db = get_db()
    db.execute(
        'UPDATE users SET language=?, theme=?, notifications_email=?, notifications_push=? WHERE id=?',
        (language, theme, notifications_email, notifications_push, user_id)
    )
    db.commit()
    db.close()

    session['theme'] = theme
    flash('Preferences updated successfully!', 'success')
    return redirect(url_for('settings.index'))


@settings_bp.route('/settings/theme', methods=['POST'])
@login_required
def toggle_theme():
    data = request.get_json()
    theme = data.get('theme', 'light')
    user_id = session['user_id']

    db = get_db()
    db.execute('UPDATE users SET theme = ? WHERE id = ?', (theme, user_id))
    db.commit()
    db.close()

    session['theme'] = theme
    return jsonify({'success': True, 'theme': theme})
