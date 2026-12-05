# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` - Fill in `call_gemini()` function body
**Current state:** The function raises `NotImplementedError`. The imports, MODEL_NAME, GeminiAPIError class, and @traceable decorator are already in place.

**Changes needed:**
- Add a retry decorator from tenacity with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create an inner function that calls Gemini and handles the response
- Measure total duration from start to finish, including any retries
- Create the Gemini client with the API key from environment
- Call `client.models.generate_content()` with model, contents, and config
- Extract the reply text (or empty string if none)
- Extract token counts from `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
- Map them to the return dict format (input_tokens, output_tokens, total_tokens)
- Catch any exception after retries and raise GeminiAPIError with a short message
- Return dict with reply, usage_metadata, and duration

**Lines affected:** Only the body of `call_gemini()` (currently line 36, the NotImplementedError)

## Tests to Run

### Unit tests
Run `uv run pytest tests/test_module1.py` to verify:
- The function returns Gemini's answer
- Real token counts are read from the response
- The question and system instruction are sent correctly
- Duration is reported as a number
- Failed calls are retried
- After 3 failures, GeminiAPIError is raised

### Integration test via CLI
Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify:
- The function works with the real Gemini API
- A reply is printed
- Usage shows real token counts > 0

### Full system check
Run `uv run check.py` to verify:
- All endpoints work
- Gemini API responds
- LangSmith tracing is configured
- Handler function returns a reply

## What We Will Not Do

- Change any other files (handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py)
- Modify the @traceable decorator or its parameters
- Change the library versions in pyproject.toml
- Add conversation history handling (that's Module 3)
- Add image handling (that's Module 2)
- Create additional test files (the existing tests are sufficient)
- Change the MODEL_NAME constant
- Modify the GeminiAPIError class
