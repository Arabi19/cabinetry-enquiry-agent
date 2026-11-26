from app.models import Enquiry
from app.service_area import check_service_area

NEXT_ACTION = {
    "inside": "Contact the customer to discuss the project.",
    "outside": "Review: location is outside the sample service area.",
    "needs_review": "Check the location manually before replying.",
}


def generate_handover(enquiry: Enquiry, reference: str) -> tuple[str, str]:
    """Return (team summary, draft reply). Plain code: no API cost, nothing invented."""
    e = enquiry
    area = check_service_area(e.suburb, e.postcode)
    unknown = [k for k, v in e.model_dump().items() if str(v).lower() == "unknown"]
    summary = f"""Reference: {reference}
Project type: {e.project_type.value}
Location: {e.suburb} {e.postcode} (service area: {area})
Needs: {e.description}
Dimensions: {e.dimensions}
Material / style: {e.material_style}
Budget: {e.budget}
Timeframe: {e.timeframe}
Contact: {e.name}, {e.contact}
Still unknown: {', '.join(unknown) or 'nothing'}
Suggested next action: {NEXT_ACTION[area]}"""
    draft = f"""Hi {e.name},

Thank you for your {e.project_type.value} enquiry (reference {reference}).
A team member will review your details and the location before confirming whether we can help.

Kind regards,
The Demo Cabinetry Team"""
    return summary, draft
