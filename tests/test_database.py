import pytest

from app.database import list_enquiries, save_enquiry
from app.models import Enquiry


def complete_enquiry():
    return Enquiry(
        project_type="kitchen", suburb="Parramatta", postcode="2150",
        description="New kitchen cabinets", dimensions="unknown",
        material_style="unknown", budget="about 20000 AUD", timeframe="unknown",
        name="Test Customer", contact="test@example.com",
    )


def test_saved_data_can_be_read_back(tmp_path):
    db = tmp_path / "test.db"
    reference = save_enquiry(complete_enquiry(), "chat-1", db)
    rows = list_enquiries(db)
    assert rows[0]["reference"] == reference
    assert rows[0]["postcode"] == "2150"


def test_double_submit_saves_only_once(tmp_path):
    db = tmp_path / "test.db"
    first = save_enquiry(complete_enquiry(), "chat-1", db)
    second = save_enquiry(complete_enquiry(), "chat-1", db)
    assert first == second
    assert len(list_enquiries(db)) == 1


def test_incomplete_enquiry_is_not_saved(tmp_path):
    db = tmp_path / "test.db"
    with pytest.raises(ValueError):
        save_enquiry(Enquiry(postcode="2150"), "chat-1", db)
    assert list_enquiries(db) == []
