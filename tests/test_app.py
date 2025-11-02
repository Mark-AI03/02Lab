import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import app as flask_app, db, User, Profile


@pytest.fixture
def app(tmp_path):
    db_path = tmp_path / "test.db"
    flask_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{db_path}",
        WTF_CSRF_ENABLED=False,
    )

    with flask_app.app_context():
        db.session.remove()
        db.engine.dispose()
        db.drop_all()
        db.create_all()

    yield flask_app

    with flask_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    with app.test_client() as client:
        yield client


def register(client, username="user", password="secret123"):
    return client.post(
        "/register",
        data={"username": username, "password": password},
        follow_redirects=False,
    )


def login(client, username="user", password="secret123", follow_redirects=True):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=follow_redirects,
    )


def test_register_and_login_flow(client):
    response = register(client, username="alice", password="pass1234")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")

    response = login(client, username="alice", password="pass1234", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")


def test_dashboard_requires_login(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_dashboard_profile_persistence(client, app):
    register(client, username="jane", password="strongpass1")
    login(client, username="jane", password="strongpass1")

    payload = {
        "firstname": "Jane",
        "lastname": "Doe",
        "age": "30",
        "email": "jane@example.com",
        "dob": "1993-01-01",
        "work": "Engineer",
        "school": "Tech U",
    }
    response = client.post("/dashboard", data=payload)
    assert response.status_code == 200
    assert b"Profile saved successfully!" in response.data

    with app.app_context():
        user = User.query.filter_by(username="jane").first()
        assert user is not None
        profile = Profile.query.filter_by(user_id=user.id).first()
        assert profile is not None
        assert profile.firstname == "Jane"
        assert profile.lastname == "Doe"
        assert profile.email == "jane@example.com"


def test_search_generates_pdf(client, app):
    register(client, username="pdfuser", password="secretpass1")
    login(client, username="pdfuser", password="secretpass1")

    client.post(
        "/dashboard",
        data={
            "firstname": "PDF",
            "lastname": "User",
            "age": "28",
            "email": "pdf.user@example.com",
            "dob": "1995-05-05",
            "work": "Designer",
            "school": "Art School",
        },
    )

    with app.app_context():
        user = User.query.filter_by(username="pdfuser").first()
        profile = Profile.query.filter_by(user_id=user.id).first()
        profile_id = profile.id

    response = client.post(
        "/search",
        data={
            "id": str(profile_id),
            "firstname": "PDF",
            "lastname": "User",
        },
    )

    assert response.status_code == 200
    assert response.mimetype == "application/pdf"


def test_manage_users_display_and_delete_single(client, app):
    register(client, username="alpha", password="password1")
    register(client, username="bravo", password="password1")

    response = client.post("/manage-users", data={"action": "display"})
    assert response.status_code == 200
    assert b"alpha" in response.data
    assert b"bravo" in response.data

    with app.app_context():
        bravo = User.query.filter_by(username="bravo").first()
        assert bravo is not None
        bravo_id = bravo.id

    response = client.post(
        "/manage-users",
        data={"action": "delete_user", "user_id": str(bravo_id)},
    )
    assert response.status_code == 200
    assert b"User deleted successfully." in response.data

    with app.app_context():
        assert User.query.filter_by(username="alpha").first() is not None
        assert User.query.filter_by(username="bravo").first() is None


def test_manage_users_delete_all(client, app):
    register(client, username="charlie", password="password1")
    register(client, username="delta", password="password1")

    response = client.post(
        "/manage-users",
        data={"action": "delete_all"},
    )
    assert response.status_code == 200
    assert b"All users deleted." in response.data

    with app.app_context():
        assert User.query.count() == 0
        assert Profile.query.count() == 0
