# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
Fill the `split_into_rules(text)` function to parse the cleaned handbook markdown:
- Find all rule headings using `RULE_ID_PATTERN.finditer()` to get matches with their positions
- Extract rule_id (group 1) and title (group 2) from each match
- Slice the text between consecutive headings to get each rule's content
- For the last rule, slice to the end of the text
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

### 2. `handbook_search.py` - Add `search()`
Fill the `search(question)` function to find the TOP_K closest passages:
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to search
- Extract results from the query response (ids, distances, metadatas)
- For each result, build a dict with metadata fields plus score = `max(0, min(1, 1 - distance))`
- Return the list of passage dicts (already best-first from Chroma)

### 3. `handbook_search.py` - Add `found_rule_ids()`
Fill the `found_rule_ids(reply, passages)` function to filter rule IDs:
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply
- Build a set of rule IDs that appear in passages: `{p["rule_id"] for p in passages}`
- Filter the extracted IDs to keep only those in the passages set
- Remove duplicates while preserving order (first occurrence wins)
- Return the filtered list

## Tests to Write
No new test files needed. The locked tests in `tests/test_module2.py` cover all three functions.

## Tests to Run
1. `uv run pytest tests/test_module2.py` - must pass all tests (live test skipped)
2. `uv run build_index.py` - must end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099
5. `uv run check.py` - must pass all checks

## What We Will Not Do
- Not changing any given helpers: download, embedding, storing in `build_index.py`
- Not changing `open_collection()` or `embed_question()` in `handbook_search.py`
- Not changing `handler.py`, `main.py`, or the UI
- Not changing the locked test file `tests/test_module2.py`
- Not adding new features beyond the three required functions
- Not changing the Chroma distance metric (cosine) or TOP_K value (5)

## Order of Work
1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests to verify correctness
