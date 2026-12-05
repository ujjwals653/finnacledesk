# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting rules, what should happen with whitespace at the boundaries?

**A.** Strip leading and trailing whitespace from each rule's text  
**B.** Keep all whitespace exactly as it appears in the markdown  
**C.** Strip leading whitespace only  
**D.** Other (please describe)

**Recommended:** A - Strip leading and trailing whitespace from each rule's text

**Why:** This makes the text clean and consistent for embedding and display, and the tests expect trimmed text ("2,500" in meals["text"]).

[Answer]: A

---

## Question 2: Score handling for negative distances
Chroma can sometimes return negative distances due to floating-point precision. How should we handle this?

**A.** Clamp the score to [0, 1] range (max(0, min(1, 1 - distance)))  
**B.** Raise an error if distance is negative  
**C.** Trust that distances are always valid and just do 1 - distance  
**D.** Other (please describe)

**Recommended:** A - Clamp the score to [0, 1] range

**Why:** The spec says "kept between 0 and 1", and floating-point arithmetic can produce edge values. Clamping is defensive and matches the requirement exactly.

[Answer]: A

---

## Question 3: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, should we match case-insensitively?

**A.** Match case-sensitively (FIN-001 only, not fin-001)  
**B.** Match case-insensitively (FIN-001, fin-001, Fin-001 all match)  
**C.** Normalize the reply to uppercase before matching  
**D.** Other (please describe)

**Recommended:** A - Match case-sensitively

**Why:** The RULE_ID pattern is defined as `r"\b[A-Z]+-\d{3}\b"` (uppercase only), and the handbook uses uppercase consistently. Gemini is prompted to cite rule IDs in their standard form.

[Answer]: A

---

## Question 4: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "Per FIN-001, meals are covered (FIN-001)"), should we include it once or multiple times?

**A.** Include each rule ID only once, at its first position  
**B.** Include it every time it appears  
**C.** Include it once, at its last position  
**D.** Other (please describe)

**Recommended:** A - Include each rule ID only once, at its first position

**Why:** The requirement says "in the order the reply first names them", which means first occurrence only. The test confirms this: "Per FIN-099 and FIN-001, meals are covered (FIN-001)" should return ["FIN-001"] not ["FIN-001", "FIN-001"].

[Answer]: A

---

## Question 5: Empty or malformed handbook text
What should happen if `split_into_rules()` receives text with no rules (no matches for RULE_ID_PATTERN)?

**A.** Return an empty list  
**B.** Raise a ValueError with a descriptive message  
**C.** Log a warning and return an empty list  
**D.** Other (please describe)

**Recommended:** A - Return an empty list

**Why:** The calling code in `build_index.py` already checks `if not rules` and exits with an error message, so we can keep the function simple and let the caller handle the error.

[Answer]: A

---

## Question 6: Search with no index
What should happen if `search()` is called but the Chroma index doesn't exist?

**A.** Let the FileNotFoundError from open_collection() propagate  
**B.** Catch the error and return an empty list  
**C.** Return a helpful error message  
**D.** Other (please describe)

**Recommended:** A - Let the FileNotFoundError from open_collection() propagate

**Why:** `open_collection()` already raises a clear FileNotFoundError with instructions to run build_index.py. The handler.py code already handles this by checking `_INDEX_EXISTS` before calling search, so propagating the error is correct.

[Answer]: A

---

## Assumptions

1. **Handbook structure:** The handbook follows the pattern shown in `finance-policy.md`: section headings (##) followed by rule headings (###) that match RULE_ID_PATTERN. Each rule's text is everything between its heading and the next heading (### or ##).

2. **Chroma behavior:** Chroma's `query()` method returns results with a `distances` key containing cosine distances for each result, and `metadatas` containing the metadata we stored during indexing.

3. **TOP_K behavior:** If the index has fewer than TOP_K rules, Chroma returns all available rules. We don't need to handle this specially.

4. **Rule ID format:** All rule IDs in the handbook follow the format matched by RULE_ID_PATTERN: uppercase letters, hyphen, exactly three digits (e.g., FIN-001, AUTO-001, HR-017).

5. **Passage metadata:** Each passage stored in Chroma has metadata with keys: rule_id, title, text, and source (as shown in build_index.py and the tests).

6. **Empty question:** If `search()` receives an empty question, embed_question() will handle it and return a vector, and Chroma will find the closest matches (which may not be meaningful, but that's acceptable).
