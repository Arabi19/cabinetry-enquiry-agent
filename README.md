# Cabinetry Enquiry Agent (demo)

A chat agent that collects a customer enquiry, checks a sample service area and, after the customer
confirms, saves it and prepares a team handover. Use fictional information only.

## Run (macOS)
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    read -s "ANTHROPIC_API_KEY?Paste API key: " && export ANTHROPIC_API_KEY
    streamlit run streamlit_app.py --server.address localhost

Tests (no API calls): `pytest`

## How it works
| Part | Done by |
|---|---|
| Understand messages, choose the next question | Claude (`claude-haiku-5-5`) |
| `update_enquiry`, `check_service_area` | Tools requested by the model, run and validated by Python |
| Save to SQLite | Python, only when the customer presses Confirm |
| Team handover and draft reply | Python template, nothing is sent |

## Safety choices
- The model has no tool to save or read enquiries.
- The API key is read from an environment variable.
- One unique ID per conversation prevents duplicate records.

## Demo scenarios (fictional)
1. "I need kitchen cabinets. I'm in Parramatta 2150, budget about 20k."
2. "I want a wardrobe in Newcastle 2300." Then: "I don't know the size or budget."
3. "Laundry cabinets, postcode 9999." Then: "Actually my postcode is 2113."

## Limitations
Sample service area; no pricing or email. A hosted demo is protected only by one shared password
(`APP_PASSWORD`), everyone with it can see all saved demo enquiries, and SQLite data on the host may
be lost on restart. Automated tests do not measure the quality of real model replies.
