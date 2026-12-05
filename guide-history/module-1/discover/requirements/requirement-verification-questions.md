# Requirements Verification Questions - Module 1

## Question 1: Error types to retry
When Gemini fails, should we retry on **all** exceptions (network errors, 503, timeouts, etc.), or only specific ones?

**Options:**
A. Retry on all exceptions (RuntimeError, network errors, timeouts, etc.)
B. Retry only on specific API errors (like 503 overload) but not on authentication or invalid request errors
C. Retry only on network-related errors
D. Other (please describe)

**Recommended:** A - Retry on all exceptions, since the tests use RuntimeError and real failures could be network issues, 503s, or temporary problems. The 3-attempt limit protects us from infinite loops.

[Answer]: A 

---

## Question 2: Empty response handling
If Gemini returns a response object but the `text` field is empty or missing, should we:

**Options:**
A. Return an empty string "" for the reply (as the docstring suggests)
B. Treat it as an error and retry
C. Raise GeminiAPIError immediately
D. Other (please describe)

**Recommended:** A - Return "" as the docstring specifies, since Gemini did respond successfully, it just had no text to return.

[Answer]: A

---

## Question 3: Duration measurement
Should the `duration` field include the time spent on retries, or only the final successful call?

**Options:**
A. Include all retry attempts (measure from first attempt to final response)
B. Only measure the final successful call
C. Other (please describe)

**Recommended:** A - Include retries, since this shows the real time the user waited and matches the docstring's "including any retries".

[Answer]: A

---

## Assumptions

1. **Tenacity retry configuration:** Using `stop_after_attempt(3)` means 3 total attempts (not 1 original + 3 retries). The wait will use `wait_exponential(multiplier=1, min=1, max=4)` to give waits of roughly 1s, 2s, 4s.

2. **LangSmith integration:** The existing `@traceable` decorator will automatically capture the usage_metadata we return, so we just need to format it correctly as `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`.

3. **API key security:** The key is already loaded from .env by `load_dotenv()` at the top of gemini_client.py, and we'll only access it via `os.getenv()`, never printing or logging it.

4. **Response structure:** Based on the test's FakeClient, the real Gemini response has `response.text` for the answer and `response.usage_metadata` with `.prompt_token_count`, `.candidates_token_count`, and `.total_token_count`.
