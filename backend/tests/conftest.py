import pytest
import sys
from pathlib import Path

# Add backend to path so we can import app
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app import create_app, db


@pytest.fixture
def app():
    """Create and configure a test app"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's CLI commands"""
    return app.test_cli_runner()


@pytest.fixture
def db_session(app):
    """Provide database session for tests"""
    with app.app_context():
        yield db.session
