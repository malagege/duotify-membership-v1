# Routes module
from flask import Blueprint

auth_bp = Blueprint('auth', __name__, url_prefix='/api')

# Import routes to register them with the blueprint
from app.routes import auth
