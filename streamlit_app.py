import csv
import hmac
import io
import os
import sqlite3
import uuid

import anthropic
import streamlit as st

from app.agent import chat_turn
from app.database import list_enquiries, save_enquiry
from app.handover import generate_handover
from app.models import Enquiry
from app.service_area import check_service_area

def new_enquiry():
    """Forget everything about the previous customer, but stay signed in."""
    for key in list(st.session_state.keys()):
        if key != "signed_in":
            del st.session_state[key]


def get_setting(name):
    """Read from the terminal environment, or from Streamlit Cloud secrets."""
    if os.environ.get(name):
        return os.environ[name]
    try:
        return st.secrets.get(name)
    except FileNotFoundError:
        return None


def require_password():
    """Protects the API budget and saved enquiries when the app has a public link."""
    password = get_setting("APP_PASSWORD")
    if not password or st.session_state.get("signed_in"):
        return
    entered = st.text_input("Demo password", type="password")
    if entered and hmac.compare_digest(entered.encode(), str(password).encode()):
        st.session_state.signed_in = True
        st.rerun()
    if entered:
        st.error("Wrong password.")
    st.stop()


def to_csv(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    for row in rows:
        # Stop spreadsheet apps from running customer text as a formula
        writer.writerow(
            {k: "'" + v if str(v).startswith(("=", "+", "-", "@")) else v for k, v in row.items()}
        )
    return output.getvalue()


MAX_MESSAGES = 20  # protects the API budget
GREETING = "Hi! Tell me about your cabinetry project."

st.set_page_config(page_title="Enquiry Agent Demo")
st.title("Cabinetry Enquiry Agent")
st.warning("Demo — use fictional information. The service area is sample data only.")
require_password()

# One ID per enquiry: it stops the same enquiry being saved twice
state = st.session_state
if "submission_id" not in state:
    state.submission_id = str(uuid.uuid4())
    state.history = []  # messages sent to the model
    state.chat = [("assistant", GREETING)]  # messages shown on screen
    state.enquiry = Enquiry()
    state.log = []
    state.reference = None
    state.error = None

with st.sidebar:
    st.header("Collected so far")
    for field, value in state.enquiry.model_dump(mode="json").items():
        st.caption(field.replace("_", " ").capitalize())
        st.text(value or "—")
    if state.enquiry.suburb or state.enquiry.postcode:
        area = check_service_area(state.enquiry.suburb, state.enquiry.postcode)
        st.info(f"Service area (sample): {area.replace('_', ' ')}")
    st.button("Start new conversation", on_click=new_enquiry)

new_tab, saved_tab = st.tabs(["Chat", "Saved demo enquiries"])

with new_tab:
    for role, text in state.chat:
        with st.chat_message(role):
            st.text(text)

    if state.error:
        st.error(state.error)

    if state.reference:
        st.success(f"Saved. Reference: {state.reference}")
        summary, draft = generate_handover(state.enquiry, state.reference)
        st.subheader("Team handover")
        st.code(summary, language=None, wrap_lines=True)
        st.subheader("Draft reply (not sent)")
        st.code(draft, language=None, wrap_lines=True)
    else:
        if state.enquiry.ready_to_submit():
            st.info("Please check the summary in the sidebar. To change something, type it in the chat.")
            if st.button("Confirm and submit", type="primary"):
                try:
                    state.reference = save_enquiry(state.enquiry, state.submission_id)
                except sqlite3.Error:
                    state.error = "Your enquiry could not be saved. Please try again."
                else:
                    state.error = None
                st.rerun()

        used = sum(1 for role, _ in state.chat if role == "user")
        text = st.chat_input("Type your message", max_chars=1000, disabled=used >= MAX_MESSAGES)
        if text:
            api_key = get_setting("ANTHROPIC_API_KEY")
            if not api_key:
                state.error = "ANTHROPIC_API_KEY is not set. See the README."
            else:
                try:
                    with st.spinner("Thinking..."):
                        reply, history, enquiry, log = chat_turn(
                            anthropic.Anthropic(api_key=api_key), state.history, state.enquiry, text
                        )
                except anthropic.AuthenticationError:
                    state.error = "The API key was rejected."
                except (anthropic.APIError, RuntimeError) as error:
                    state.error = f"The assistant could not reply. Please try again. ({type(error).__name__}: {error})"
                else:
                    state.history, state.enquiry = history, enquiry
                    state.log += log
                    state.chat += [("user", text), ("assistant", reply)]
                    state.error = None
            st.rerun()

    with st.expander(f"Tool activity ({len(state.log)})"):
        for entry in state.log:
            st.json(entry)

with saved_tab:
    try:
        rows = list_enquiries()
    except sqlite3.Error:
        st.error("Saved enquiries could not be loaded.")
    else:
        if rows:
            st.dataframe(rows)
            st.download_button("Download CSV", to_csv(rows), "demo_enquiries.csv", "text/csv")
        else:
            st.write("No enquiries saved yet.")
