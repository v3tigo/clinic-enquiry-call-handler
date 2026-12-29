import json
import pathlib

from call_handler.handler import handle, validate

SAMPLES = pathlib.Path(__file__).parent.parent / "samples"

def load(name):
    return json.loads((SAMPLES / name).read_text(encoding="utf-8"))

def test_routine_booking_call():
    r = handle(load("booking.json"))
    assert not r.needs_human_now
    assert r.enquiry_type == "booking"
    assert r.crm_properties["clinic_call_flag"] == "routine"

def test_red_flag_escalates_immediately():
    r = handle(load("chest_pain.json"))
    assert r.needs_human_now
    assert r.crm_properties["clinic_call_flag"] == "red_flag"

def test_message_request_captures_callback_number():
    r = handle(load("callback.json"))
    assert r.enquiry_type == "message"
    assert r.callback_number == "08012345678"
    assert r.crm_properties["needs_callback"] == "yes"

def test_missing_transcript_is_rejected_not_guessed():
    r = handle(load("empty.json"))
    assert r.enquiry_type == "invalid"
    assert "empty transcript" in r.problems
    assert r.needs_human_now

def test_dedupe_key_is_stable_and_per_number():
    a = handle(load("chest_pain.json")); b = handle(load("chest_pain.json"))
    c = handle(load("booking.json"))
    assert a.dedupe_key == b.dedupe_key
    assert a.dedupe_key != c.dedupe_key

def test_validate_reports_missing_call_id():
    assert "missing call_id" in validate({"transcript": "hi"})
