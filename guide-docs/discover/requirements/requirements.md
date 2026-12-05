# Requirements - Module 1: The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send one question to Gemini and return its answer with accurate token counts. The function must retry when Gemini fails and report how long the call took, so the desk can answer reliably and track costs.

## Functional Requirements

### FR1: Send question and system instruction to Gemini
Call Gemini's API with the user's message and the system instruction that tells Gemini it is FinnacleDesk. Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client, and `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`.

**Test:** Test `test_it_sends_the_question_and_the_instruction` checks that the call includes the model name, the message text, and the system instruction in a GenerateContentConfig object.

### FR2: Return Gemini's answer text
Extract the answer from `response.text` and return it in the dict as `reply`. If the response has no text or the text is empty, return an empty string `""`.

**Test:** Test `test_it_returns_the_answer` verifies that the reply field contains Gemini's answer text.

### FR3: Return real token counts
Read the token counts from `response.usage_metadata.prompt_token_count`, `response.usage_metadata.candidates_token_count`, and `response.usage_metadata.total_token_count`. Return them as `usage_metadata` with keys `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or invent these numbers: LangSmith calculates cost from them.

**Test:** Test `test_it_returns_the_real_token_counts` checks that all three counts come from the response's usage_metadata.

### FR4: Retry failed calls up to 3 attempts
If the Gemini call raises any exception, retry it with an exponential backoff. Allow at most 3 attempts in total (not 1 original plus 3 retries). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` to wait approximately 1 second, then 2 seconds, then 4 seconds between attempts. After the third failure, raise `GeminiAPIError` with a short message.

**Test:** Test `test_a_failure_is_retried` checks that one failure is followed by a successful retry. Test `test_it_gives_up_after_three_attempts` checks that three failures result in GeminiAPIError and exactly 3 call attempts.

### FR5: Report total duration including retries
Measure the time from the start of the first attempt to the end of the successful call (or the final failed attempt). Return it in seconds as `duration` in the result dict. This shows the user how long they actually waited.

**Test:** Test `test_it_reports_how_long_the_call_took` verifies that duration is a number >= 0.

## Guardrails

### GR1: API key stays in .env
The Gemini API key is read from the environment using `os.getenv("GEMINI_API_KEY")`, which loads from `.env`. The key must never be printed to the console, written to a log file, or stored in any other file.

**Enforcement:** The code uses only `os.getenv()` to access the key and passes it directly to the Gemini client. No logging or print statements include the key. At the Finish stage, we run a grep check on staged files to confirm no key was accidentally committed.

### GR2: LangSmith tracing must continue working
The `@traceable` decorator above `call_gemini()` sends each call to LangSmith with the model name, token counts, and calculated cost. This line must not be changed or removed.

**Enforcement:** The existing `@traceable` line stays exactly as written in the given code. We only fill in the function body below it.

### GR3: Locked test file must not change
The test file `tests/test_module1.py` is locked and must pass without modification. Any additional tests go in a separate file.

**Enforcement:** We do not edit `tests/test_module1.py`. Code review before commit confirms the file is unchanged.
