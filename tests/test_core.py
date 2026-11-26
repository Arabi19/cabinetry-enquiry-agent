import pytest
from pydantic import ValidationError

from app.models import Enquiry
from app.service_area import check_service_area


@pytest.mark.parametrize(
    "suburb, postcode, expected",
    [
        ("Parramatta", "2150", "inside"),
        (None, "2113", "inside"),
        ("  north ryde ", None, "inside"),
        ("Newcastle", "2300", "outside"),
        ("Sydney", None, "inside"),
        ("Sydney", "2300", "needs_review"),
        (None, "9999", "needs_review"),
        (None, None, "needs_review"),
    ],
)
def test_service_area(suburb, postcode, expected):
    assert check_service_area(suburb, postcode) == expected


def test_bad_postcode_is_rejected():
    with pytest.raises(ValidationError):
        Enquiry(postcode="21A0")


def test_edit_is_validated_too():
    enquiry = Enquiry(postcode="2150")
    with pytest.raises(ValidationError):
        enquiry.postcode = "1"


def test_unknown_counts_as_answered():
    enquiry = Enquiry(budget="unknown")
    assert "budget" not in enquiry.missing_fields()
    assert not enquiry.ready_to_submit()
