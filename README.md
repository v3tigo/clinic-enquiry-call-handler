# Clinic Enquiry Call Handler (prototype)

Back-end logic for a clinic enquiry voice agent. It takes a record of a call, decides whether a human is needed now, classifies the enquiry, and builds the CRM contact it would write.

**Status: 11 tests pass on sample calls. The HubSpot step is dry-run only: it builds the request and never sends it. Not connected to ElevenLabs or a live CRM. The voice agent itself has failed Preview testing (see its README).**

## What it does
- Rejects calls with no transcript or call ID.
- Flags red-flag phrases (chest pain, breathing trouble, heavy bleeding, self-harm, stroke signs) for immediate human handling.
- Classifies the enquiry: message, booking, fees, directions, opening hours, or other.
- Extracts a callback number when one is given.
- Builds a HubSpot contact request, and prints it, without sending it.

## Run it
```bash
pip install -e ".[dev]"
PYTHONPATH=src pytest -v
ruff check src tests
```

## HubSpot: what is needed to go live
1. A HubSpot test portal, not your live one.
2. Four custom contact properties created in HubSpot: `last_enquiry_type`, `last_call_id`, `needs_callback`, `clinic_call_flag`.
3. A private app token stored in your own environment, never in the code or the repo.
4. A reviewed write step. It is not built yet. Duplicates must be checked using the phone property before any write.

## Not built yet
- The ElevenLabs webhook adapter. The input is this project's own format; map the real payload after checking ElevenLabs' current docs.
- Any HubSpot write.
- Live call tests.

## Limits
- Red-flag matching is keyword-based. It will miss some phrasings, so it must not be the only safety layer.
- Classification is simple and will misfile some calls.
- Not a medical device. Clinical content needs clinician approval.
- Handling real caller data requires checking data-protection rules first.

## Test data
All numbers and names in `samples/` are invented.
