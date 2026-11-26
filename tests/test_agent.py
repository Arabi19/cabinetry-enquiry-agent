from types import SimpleNamespace as NS

from app.agent import chat_turn, run_tool
from app.models import Enquiry


class FakeClient:
    """Plays back prepared replies, so tests cost no tokens."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.messages = self
        self.systems = []

    def create(self, **kwargs):
        self.systems.append(kwargs["system"])
        return self.responses.pop(0)


def test_tool_call_updates_the_enquiry():
    call = NS(type="tool_use", id="t1", name="update_enquiry", input={"postcode": "2150"})
    client = FakeClient(
        NS(stop_reason="tool_use", content=[call]),
        NS(stop_reason="end_turn", content=[NS(type="text", text="Which suburb?")]),
    )
    history = []
    reply, new_history, enquiry, log = chat_turn(client, history, Enquiry(), "2150")
    assert reply == "Which suburb?"
    assert enquiry.postcode == "2150"
    assert len(log) == 1 and history == []
    # Thinking blocks are only valid if the system prompt never changes
    assert len(set(client.systems)) == 1


def test_invalid_value_is_reported_and_old_data_kept():
    result, enquiry, is_error = run_tool("update_enquiry", {"postcode": "abc"}, Enquiry(postcode="2150"))
    assert is_error and enquiry.postcode == "2150"


def test_model_has_no_save_tool():
    _, _, is_error = run_tool("save_enquiry", {}, Enquiry())
    assert is_error
