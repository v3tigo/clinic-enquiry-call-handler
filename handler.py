"""Post-call handler for a clinic enquiry voice agent.

Takes a normalised call record (see samples/) and decides:
- whether the call needs a human right away (red flags),
- what type of enquiry it was,
- the CRM contact fields to create or update.

The input shape is OUR normalised format. Map the real ElevenLabs webhook
payload to it in one adapter function once you have checked the current docs.
"""
import hashlib
import re
from dataclasses import dataclass, field

RED_FLAG_PATTERNS = [
    r"chest pain", r"can'?t breathe|cannot breathe|difficulty breathing|trouble breathing",
    r"heavy bleeding|bleeding (a lot|heavily)", r"unconscious|passed out|not waking",
    r"suicid|kill myself|hurt myself|self[- ]harm", r"seizure|fitting",
    r"stroke|face (is )?drooping|slurred speech",
]
TOPIC_PATTERNS = {
    "opening_hours": r"open|hours|close[sd]?\b",
    "booking": r"book|appointment|reschedul|cancel",
    "directions": r"where|address|directions|location",
    "fees": r"cost|fee|price|how much",
    "message": r"call (me )?back|message|leave a note",
}
PHONE = re.compile(r"\+?\d[\d\s-]{7,14}\d")


@dataclass
class CallResult:
    call_id: str
    needs_human_now: bool
    enquiry_type: str
    callback_number: str | None
    crm_properties: dict = field(default_factory=dict)
    dedupe_key: str = ""
    problems: list[str] = field(default_factory=list)


def validate(record: dict) -> list[str]:
    problems = []
    if not record.get("call_id"):
        problems.append("missing call_id")
    if not str(record.get("transcript", "")).strip():
        problems.append("empty transcript")
    if record.get("duration_seconds", 0) < 0:
        problems.append("negative duration")
    return problems


def find_red_flags(text: str) -> list[str]:
    return [p for p in RED_FLAG_PATTERNS if re.search(p, text, re.IGNORECASE)]


def classify(text: str) -> str:
    # Priority order: a request for a call-back beats a booking, which beats a general question.
    for name in ("message", "booking", "fees", "directions", "opening_hours"):
        if re.search(TOPIC_PATTERNS[name], text, re.IGNORECASE):
            return name
    return "other"


def find_phone(record: dict, text: str) -> str | None:
    if record.get("caller_number"):
        return record["caller_number"]
    m = PHONE.search(text)
    return re.sub(r"[\s-]", "", m.group(0)) if m else None


def handle(record: dict) -> CallResult:
    problems = validate(record)
    call_id = str(record.get("call_id", "unknown"))
    if problems:
        return CallResult(call_id, needs_human_now=True, enquiry_type="invalid",
                          callback_number=None, problems=problems)
    text = record["transcript"]
    flags = find_red_flags(text)
    phone = find_phone(record, text)
    enquiry = classify(text)
    key_source = phone or call_id
    dedupe = hashlib.sha256(key_source.encode()).hexdigest()[:16]
    props = {
        "phone": phone or "",
        "last_enquiry_type": enquiry,
        "last_call_id": call_id,
        "needs_callback": "yes" if enquiry == "message" and phone else "no",
        "clinic_call_flag": "red_flag" if flags else "routine",
    }
    return CallResult(call_id, needs_human_now=bool(flags), enquiry_type=enquiry,
                      callback_number=phone, crm_properties=props, dedupe_key=dedupe)
