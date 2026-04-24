from flask import Flask, jsonify, request, session, redirect, url_for, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__, static_folder='static', static_url_path='/static')
    app.config.from_object(config_class)
    config_class.init_app(app)
    
    CORS(app, supports_credentials=True)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录'
    
    from models import User, Admin
    
    @login_manager.user_loader
    def load_user(user_id):
        user = User.query.get(int(user_id))
        if user:
            return user
        admin = Admin.query.get(int(user_id))
        if admin:
            return admin
        return None
    
    from routes.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/api/auth')
    
    from routes.posts import posts as posts_blueprint
    app.register_blueprint(posts_blueprint, url_prefix='/api/posts')
    
    from routes.comments import comments as comments_blueprint
    app.register_blueprint(comments_blueprint, url_prefix='/api/comments')
    
    from routes.admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/api/admin')
    
    from routes.user import user_routes as user_blueprint
    app.register_blueprint(user_blueprint, url_prefix='/api/user')
    
    @app.route('/')
    def index():
        return redirect(url_for('static', filename='index.html'))
    
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'ok', 'message': '服务运行正常'})
    
    return app
