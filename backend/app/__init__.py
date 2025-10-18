from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail
from config import config

db = SQLAlchemy()
migrate = Migrate()
mail = Mail()


def create_app(config_name=None):
    """Application factory"""
    if config_name is None:
        config_name = 'development'
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # Import models to register them with SQLAlchemy
    from app.models import member, verification
    
    # Register blueprints
    from app.routes import auth_bp
    from app.routes.web import web_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(web_bp)
    
    return app
