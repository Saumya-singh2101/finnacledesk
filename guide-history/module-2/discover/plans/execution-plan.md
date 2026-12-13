# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What changes:** Fill the NotImplementedError stub with the parsing logic.

**How it works:** Use `re.finditer()` to find all rule headings that match RULE_ID_PATTERN (`### **RULE-ID Title**`). For each match, extract the rule_id (group 1) and title (group 2). The rule's text is everything from the end of this heading to the start of the next heading (or end of file). Strip whitespace from the text. Build full_content as `f"{rule_id} {title}\n\n{text}"`. Return the list of dicts with keys: rule_id, title, text, full_content.

**Edge case:** If a rule's text is empty (two headings with nothing between), raise ValueError with a clear message.

### 2. `handbook_search.py`
**Function:** `search(question: str) -> List[dict]`

**What changes:** Fill the NotImplementedError stub with the search logic.

**How it works:** 
1. Call `embed_question(question)` to get the question's embedding vector
2. Call `open_collection()` to get the Chroma collection
3. Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get the closest passages
4. For each result, build a dict with: rule_id, title, text, source (from metadata), and score (calculated as `max(0, min(1, 1 - distance))`)
5. Return the list of passage dicts, already sorted best-first by Chroma

**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What changes:** Fill the NotImplementedError stub with the filtering logic.

**How it works:**
1. Build a set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
2. Use `re.findall(RULE_ID, reply)` to extract all rule IDs mentioned in the reply, in order
3. Filter to keep only those in found_ids, and deduplicate while preserving order (use a dict or seen set)
4. Return the filtered list

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all tests must pass (live test skipped)
2. **Index building:** `uv run build_index.py` - must end with "Rules indexed: 12"
3. **Real query test 1:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. **Real query test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
5. **Code quality:** `uv run check.py` - all checks must pass

## What We Will Not Do

- **No changes to the given helpers:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, the download logic, or the cleaning logic remain untouched
- **No changes to handler.py:** The existing search and citation logic is already correct
- **No changes to the locked test file:** `tests/test_module2.py` is locked; any extra tests go in a new file
- **No change to TOP_K:** The number of passages returned stays at 5
- **No multi-passage splitting:** Each rule is exactly one passage, regardless of length
- **No re-ranking:** We return passages in Chroma's order (best cosine similarity first)
- **No caching or optimization:** Keep the implementation simple and direct

## Summary

This is a small, focused module: three functions totaling about 50 lines of code. The existing infrastructure (embedding, Chroma collection, handler) is already complete. We're just filling in the parsing, search, and filtering logic.
