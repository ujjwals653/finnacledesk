# Requirements - Module 2: RAG over the handbook

## Goal
Add retrieval-augmented generation (RAG) so the desk answers Finance questions using the company handbook instead of Gemini's general knowledge. The finance team must be able to verify every answer by checking its sources, and rule IDs that Gemini invents must never appear as sources.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook is split into one passage per rule (12 rules total). Each passage contains:
- **rule_id**: The rule identifier (e.g., FIN-001)
- **title**: The rule's short title (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped
- **full_content**: The text that gets embedded, formatted as `{rule_id} {title}\n\n{text}`

**Test:** `split_into_rules()` returns 12 rules from the saved handbook, each with all four fields. FIN-001 has title "Meals", its text contains "2,500" (the limits), and does not contain "FIN-003" (the next rule's ID).

### FR2: Search by meaning, not keywords
A question finds the TOP_K (5) closest handbook passages by semantic similarity using embeddings and cosine distance. Results are ordered best-match-first, and each includes:
- All the passage fields: rule_id, title, text, source (from metadata)
- **score**: How close the match is, from 0 (unrelated) to 1 (identical meaning), calculated as `max(0, min(1, 1 - cosine_distance))`

**Test:** With a fake embedder that points questions at FIN-003, `search("How many days do I have to claim?")` returns FIN-003 first with a score above 0.99. All scores are between 0 and 1, and results are sorted best-first.

### FR3: Filter out made-up rule IDs
Only rule IDs that the search actually found are shown as sources. If Gemini's reply mentions FIN-099 but the search never found FIN-099, it is not shown as a citation. Rule IDs are extracted from the reply in the order they first appear, with duplicates removed.

**Test:** When the search finds FIN-001 and FIN-011, but Gemini replies "Your limit is ₹2,500 (FIN-001). See also FIN-099.", only FIN-001 appears in citations. The confidence level is "verified" because FIN-001's score is above 0.7.

## Guardrails

### G1: No hallucinated sources
A rule ID the search didn't find is never returned by `found_rule_ids()`, so the desk never shows a made-up rule as a source. This is enforced with plain Python string matching: no AI call, no guessing.

**How enforced:** `found_rule_ids()` scans the reply for all rule IDs using the RULE_ID pattern (`[A-Z]+-\d{3}`), then filters to keep only those that appear in the passages list (by checking `passage["rule_id"]`), preserving first-occurrence order.

**Test:** The locked test `test_a_made_up_rule_is_never_shown_as_a_source` confirms that FIN-099 (which Gemini invented) is not in the citations list when the search only found FIN-001 and FIN-011.

### G2: Rule boundaries are precise
A rule's text must stop at the next heading, so no rule swallows the content of following rules. This prevents embedding and showing incorrect information.

**How enforced:** `split_into_rules()` uses `RULE_ID_PATTERN` to find all rule headings, then slices the text between each pair of matches. The text for rule N is `text[end_of_heading_N : start_of_heading_N+1]`, trimmed.

**Test:** FIN-001's text does not contain "FIN-003", confirming it stops at the next rule's heading.

### G3: Keys never leak
API keys stay in `.env` and are never printed, logged, or included in staged files. This protects the Gemini API key.

**How enforced:** No changes to code that reads or displays `.env`. Before commit, run the key check on staged files only: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` (must find nothing).

**Test:** The key check on staged files prints nothing (or only file names, never keys).

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` must pass all tests (the live test is skipped). These tests use the saved handbook, a fake embedder, and a throwaway Chroma collection, so no API key is needed.

2. **Index building:** `uv run build_index.py` must end with "Rules indexed: 12", confirming all 12 rules were split, embedded, and stored.

3. **End-to-end RAG:** `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001, with citations showing only rules the reply mentions.

4. **Hallucination prevention:** `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099 (which doesn't exist).

5. **Code quality:** `uv run check.py` must pass every line (linting and formatting checks).
