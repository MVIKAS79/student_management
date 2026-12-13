from sqlalchemy import text


def test_application_initializes(app):
    from app.extensions import csrf, db, login_manager

    assert app.testing
    assert app.extensions["sqlalchemy"] is db
    assert app.extensions["migrate"].db is db
    assert app.extensions["csrf"] is csrf
    assert app.login_manager is login_manager
    with app.app_context():
        assert db.engine.url.get_backend_name() == "sqlite"
        assert db.engine.url.database == ":memory:"
        with db.engine.connect() as connection:
            assert connection.scalar(text("SELECT 1")) == 1


def test_homepage_returns_ok(client):
    assert client.get("/").status_code == 200


def test_homepage_contains_application_title(client):
    assert b"<title>Student Management System</title>" in client.get("/").data


def test_health_returns_ok(client):
    assert client.get("/health").status_code == 200


def test_health_returns_expected_json(client):
    response = client.get("/health")
    assert response.is_json
    assert response.get_json() == {
        "status": "ok",
        "message": "Student Management System is running.",
    }
