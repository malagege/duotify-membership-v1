import os
from dotenv import load_dotenv
from app import create_app, db

load_dotenv()


def create_app_with_db(config_name=None):
    """Create and configure the Flask application"""
    app = create_app(config_name)
    
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == '__main__':
    config = os.getenv('FLASK_ENV', 'development')
    app = create_app_with_db(config)
    app.run(debug=True)
