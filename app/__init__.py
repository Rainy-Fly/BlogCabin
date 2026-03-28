import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

db = SQLAlchemy()
login_manager = LoginManager()


def create_app(config_name='default'):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, 
                template_folder=os.path.join(base_dir, 'templates'),
                static_folder=os.path.join(base_dir, 'static'))
    app.config.from_object(config[config_name])
    
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请先登录以访问此页面'
    login_manager.login_message_category = 'warning'
    
    from app.models import user, post, comment, invite_code, todo, forum
    
    with app.app_context():
        db.create_all()
        _init_admin_user(app)
    
    from app.routes import auth, blog, admin, upload, user as user_routes, forum as forum_routes
    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(upload.bp)
    app.register_blueprint(user_routes.bp)
    app.register_blueprint(forum_routes.bp)
    
    return app


def _init_admin_user(app):
    from app.models.user import User
    
    admin = User.query.filter_by(username=app.config['ADMIN_USERNAME']).first()
    if not admin:
        admin = User(
            username=app.config['ADMIN_USERNAME'],
            password='admin',
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
