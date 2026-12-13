import pytest


@pytest.fixture
def app():
    # Let pytest collect tests and report application startup errors in JUnit XML.
    from app import create_app
    from app.extensions import db

    application = create_app("testing")
    yield application
    with application.app_context():
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()
