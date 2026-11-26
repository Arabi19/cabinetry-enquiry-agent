from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ProjectType(str, Enum):
    KITCHEN = "kitchen"
    WARDROBE = "wardrobe"
    LAUNDRY = "laundry"
    BATHROOM = "bathroom"
    OTHER = "other"


class Enquiry(BaseModel):
    """Information collected so far. None means we have not asked yet."""

    # Reject unknown fields, ignore extra spaces, re-check values after edits
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, validate_assignment=True)

    project_type: Optional[ProjectType] = None
    suburb: Optional[str] = Field(default=None, max_length=60)
    postcode: Optional[str] = Field(default=None, pattern=r"^[0-9]{4}$")
    description: Optional[str] = Field(default=None, max_length=1000)
    # The next four may be "unknown" if the customer is not sure
    dimensions: Optional[str] = Field(default=None, max_length=200)
    material_style: Optional[str] = Field(default=None, max_length=200)
    budget: Optional[str] = Field(default=None, max_length=100)
    timeframe: Optional[str] = Field(default=None, max_length=100)
    name: Optional[str] = Field(default=None, max_length=80)
    contact: Optional[str] = Field(default=None, max_length=120)

    def missing_fields(self) -> list[str]:
        return [field for field, value in self.model_dump().items() if not value]

    def ready_to_submit(self) -> bool:
        return not self.missing_fields()
