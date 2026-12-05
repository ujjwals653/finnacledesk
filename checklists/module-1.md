# Module 1 checklist: the Gemini call

## Requirements
- [x] **Must** One question in, Gemini's answer out, with the real token counts (input, output, total) read from the response, never made up.
- [x] **Must** A failed call is tried again, at most 3 attempts in all, waiting a little longer each time; after 3 failures the desk gets a GeminiAPIError, and the employee gets a friendly reply.
- [x] **Must** The key is read from `.env` only, and is never printed or written into any file.

## Execution plan
- [x] **Must** Only `gemini_client.py` changes (plus any extra test file of your own).
- [x] **Must** The given files (`main.py`, `handler.py`, `ask.py`, `check.py`, `ui/`) and the locked test file `tests/test_module1.py` are not changed.

## Code generation plan
- [x] **Must** The call uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`.
- [x] **Must** The retry allows 3 attempts in all, with a growing wait (for example tenacity's `stop_after_attempt(3)` and `wait_exponential`).
- [x] **Must** The given `@traceable` line above `call_gemini()` stays as it is, so LangSmith shows the tokens and cost.

## Code and test run
- [x] **Must** `uv run pytest tests/test_module1.py`: all passed (quote the summary line; the live test is skipped).
- [x] **Must** `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply and the token counts.
- [x] **Must** `uv run check.py`: every line PASS.

## Finish
- [x] **Must** The key check on staged files, printing file names only: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing.
- [x] **Must** `guide-docs/audit.md` starts with the full module prompt, quoted exactly, and has an entry with the student's exact words for every message they sent.
- [x] **Must** Every timestamp in `audit.md` came from running `date -u` at the time (no round or estimated times).
