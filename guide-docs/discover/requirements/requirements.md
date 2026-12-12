# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company's handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only the rules that the search actually found as sources. This allows the Finance team to verify every answer against the official policy.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into one passage per rule, where each passage contains the rule's ID (e.g., FIN-001), title (e.g., "Meals"), the rule's text content, and the full content for embedding (formatted as "RULE-ID Title\n\ntext"). A rule's text runs from the end of its heading to the start of the next heading, with leading and trailing whitespace removed. The handbook has 12 rules.

**Test:** `split_into_rules()` returns 12 passages, each with rule_id, title, text, and full_content fields. FIN-001's text contains "2,500" but not "FIN-003".

### FR2: Search by semantic similarity
Given a question, the system finds the TOP_K (5) closest handbook passages by meaning, using embeddings and cosine similarity. Each result includes the passage's metadata (rule_id, title, text, source) and a score from 0 to 1, where 1 means very close and 0 means unrelated. The score is calculated as 1 minus Chroma's cosine distance, clamped to the [0, 1] range. Results are ordered best match first.

**Test:** When the question asks about claiming deadlines, FIN-003 appears first with a score above 0.99. All scores are between 0 and 1, and the list is sorted descending by score.

### FR3: Show only verified sources
The desk shows as citations only the rule IDs that both (a) the search found and (b) Gemini's reply mentions. Rule IDs are extracted using the pattern `\b[A-Z]+-\d{3}\b` in the order they first appear in the reply. If Gemini invents a rule ID such as FIN-099 that the search never found, it is never shown as a source. Each rule ID appears at most once in the citations list.

**Test:** When the reply mentions "FIN-099 and FIN-001" but the search found only FIN-001 and FIN-003, the citations list contains only FIN-001. When asked about a made-up rule FIN-099, that rule does not appear in citations even if mentioned in the reply.

## Guardrails

**Guardrail 1: No invented sources**  
A rule ID that the search didn't find must never appear as a citation, even if Gemini mentions it. This is enforced by `found_rule_ids()` filtering the reply's rule IDs against the passages list, returning only IDs present in `passages[*]["rule_id"]`.

**Guardrail 2: Handbook structure integrity**  
If a rule heading is found but has no content text (empty between two headings), `split_into_rules()` raises an error immediately. This prevents incomplete or malformed handbooks from being indexed, ensuring the Finance team is notified of structural problems.

**Guardrail 3: Search robustness**  
If the handbook index doesn't exist, the handler continues with Gemini's general knowledge and logs a warning (already implemented). If Chroma returns fewer than TOP_K passages or an empty list, `search()` returns whatever it gets. The handler deals with empty results gracefully.

## Success Criteria Summary

1. `uv run pytest tests/test_module2.py` passes all tests (live test skipped)
2. `uv run build_index.py` ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (and only rules the reply names)
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. `uv run check.py` passes every line
