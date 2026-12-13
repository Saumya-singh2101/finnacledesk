# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Import re module if not already present
- [x] Use `re.finditer(RULE_ID_PATTERN, text)` to find all rule headings
- [x] Store matches in a list to calculate text boundaries
- [x] Loop through matches with index to determine where each rule's text ends
- [x] For each rule, extract rule_id (group 1) and title (group 2) from the match
- [x] Extract text from match.end() to the start of next match (or end of file)
- [x] Strip leading/trailing whitespace from text
- [x] Check if text is empty and raise ValueError if so
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the results list

## Step 2: Implement search() in handbook_search.py
- [x] Call embed_question(question) to get the query embedding vector
- [x] Call open_collection() to get the Chroma collection
- [x] Call collection.query() with query_embeddings=[vector] and n_results=TOP_K
- [x] Extract the results from the query response (ids, distances, metadatas)
- [x] Loop through results to build passage dicts
- [x] For each result, calculate score as max(0, min(1, 1 - distance))
- [x] Build dict with rule_id, title, text, source from metadata, plus score
- [x] Return the list of passage dicts

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Build a set of rule IDs from passages: {p["rule_id"] for p in passages}
- [x] Use re.findall(RULE_ID, reply) to extract all rule IDs from the reply
- [x] Create an empty list for results and a set for tracking seen IDs
- [x] Loop through the extracted IDs in order
- [x] For each ID, check if it's in the found set and not yet seen
- [x] If both conditions met, add to results and mark as seen
- [x] Return the results list

## Step 4: Run the tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and verify all checks pass
- [x] Document the test results with real output quotes
