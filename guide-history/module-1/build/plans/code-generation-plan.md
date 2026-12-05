# Code Generation Plan - Module 1

## Steps to Implement `call_gemini()`

- [x] **Step 1:** Create the inner function `_do_call()` that will be retried
  - This separates the retry logic from the timing measurement
  - The inner function creates the Gemini client, calls the API, and returns the response
  
- [x] **Step 2:** Add the `@retry` decorator to `_do_call()`
  - Use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
  - This decorator will automatically retry on any exception up to 3 times total
  - The wait times will be approximately 1s, 2s, 4s between attempts
  
- [x] **Step 3:** Implement `_do_call()` to create the Gemini client and make the API call
  - Get the API key: `api_key = os.getenv("GEMINI_API_KEY")`
  - Create client: `client = genai.Client(api_key=api_key)`
  - Create config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Return the response object
  
- [x] **Step 4:** Add timing measurement around the call to `_do_call()`
  - Record start time: `start_time = time.time()`
  - Call `_do_call()` inside a try-except block
  - Calculate duration: `duration = time.time() - start_time`
  
- [x] **Step 5:** Extract the reply text from the response
  - Use `getattr(response, "text", "")` to safely get the text field
  - This returns "" if the text field is missing, as required
  
- [x] **Step 6:** Extract token counts from response.usage_metadata
  - Read `response.usage_metadata.prompt_token_count` → `input_tokens`
  - Read `response.usage_metadata.candidates_token_count` → `output_tokens`
  - Read `response.usage_metadata.total_token_count` → `total_tokens`
  - Build the usage_metadata dict with these three keys
  
- [x] **Step 7:** Build and return the success result dict
  - Create dict with keys: `reply`, `usage_metadata`, `duration`
  - Return this dict
  
- [x] **Step 8:** Add exception handling for retry exhaustion
  - Catch any exception after all retries are exhausted
  - Raise `GeminiAPIError` with a short, descriptive message
  - The exception will be caught by the try-except block that also measures duration

## Implementation Notes

**Why an inner function?** The retry decorator needs to wrap just the API call, but we need to measure the total time including retries. By putting the API call in an inner function with the retry decorator, and measuring time around calling that inner function, we get both: automatic retries and accurate total timing.

**Why getattr for text?** If Gemini returns a response but with no text field (or None), we want to return "" rather than crash. The getattr function safely gets the text attribute with a default value.

**Why tenacity's @retry?** It's simpler and more reliable than writing a manual retry loop. The decorator automatically handles the retry logic, waits, and exception propagation.
