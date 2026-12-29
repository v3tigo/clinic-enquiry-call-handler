# Clinic Enquiry Call Handler (prototype)

Back-end logic for a clinic enquiry voice agent. It takes a record of a call and decides whether a human is needed now, what kind of enquiry it was, and which fields to write to the CRM.

**Status: 6 tests pass on 4 sample calls. Not connected to ElevenLabs or HubSpot yet.** No agent has been created or called.

## What it does
- Rejects calls with no transcript or call ID, rather than guessing.
- Flags red-flag phrases (chest pain, breathing trouble, heavy bleeding, self-harm, stroke signs) for immediate human handling.
- Classifies the enquiry: message, booking, fees, directions, opening hours, or other.
- Extracts a callback number when one is given.
- Builds a stable dedupe key per caller number.

## Run it
```bash
pip install -e ".[dev]"
PYTHONPATH=src pytest -v
ruff check src tests
```

## What is not built yet
- **The ElevenLabs adapter.** The input is this project's own format. Map the real webhook payload to it after checking ElevenLabs' current documentation. I haven't verified that payload's structure.
- **The HubSpot write.** Properties are produced but not sent.
- **Live calls.** Nothing has been tested with a real phone or caller.

## Limits
- Red-flag matching is keyword-based. It will miss phrasings it doesn't include, so it must not be the only safety layer.
- Classification is simple and will misfile some calls.
- Not a medical device. Clinical content must be approved by a clinician before use.
- Handling real caller data requires checking data-protection rules first.

## Test data
All numbers and names in `samples/` are invented.
