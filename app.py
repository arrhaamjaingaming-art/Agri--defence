import os
from flask import Flask, render_template, session, redirect, url_for
from models.database import init_db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.scanner import scanner_bp
from routes.plants import plants_bp
from routes.history import history_bp
from routes.reports import reports_bp
from routes.settings_route import settings_bp

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'agri-defence-v3-secret-2024-xK9mP')
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

init_db()

app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(scanner_bp)
app.register_blueprint(plants_bp)
app.register_blueprint(history_bp)
app.register_blueprint(reports_bp)
app.register_blueprint(settings_bp)


@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    return render_template('404.html', error=str(e)), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=False)
