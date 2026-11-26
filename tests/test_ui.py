from streamlit.testing.v1 import AppTest

from app import database
from tests.test_database import complete_enquiry


def test_nothing_is_saved_before_confirmation(tmp_path, monkeypatch):
    db = tmp_path / "ui.db"
    # Point the app at a temporary database
    monkeypatch.setattr(database.save_enquiry, "__defaults__", (db,))
    monkeypatch.setattr(database.list_enquiries, "__defaults__", (db,))

    page = AppTest.from_file("../streamlit_app.py", default_timeout=30).run()
    page.session_state["enquiry"] = complete_enquiry()
    page.run()
    assert database.list_enquiries(db) == []

    next(b for b in page.button if b.label == "Confirm and submit").click().run()
    assert not page.exception
    assert len(database.list_enquiries(db)) == 1
    assert "ENQ-0001" in page.success[0].value


def test_password_blocks_the_app(monkeypatch):
    monkeypatch.setenv("APP_PASSWORD", "test-only")
    page = AppTest.from_file("../streamlit_app.py", default_timeout=30).run()
    assert not page.chat_input and not page.tabs
    page.text_input[0].input("test-only").run()
    assert page.chat_input
