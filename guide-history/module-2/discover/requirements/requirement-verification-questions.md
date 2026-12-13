# Requirements Verification Questions: Module 2

Before I write the requirements document, I need to clarify a few design decisions. Please fill in your answers below.

## Question 1: Empty text handling in split_into_rules()
When splitting the handbook, what should happen if a rule has an empty text section (a heading followed immediately by another heading)?

A. Skip that rule entirely (not included in the returned list)  
B. Include the rule with an empty string for the text field  
C. Include the rule with the text field set to "(No content)"  
**D. This should not happen in our handbook, so raise an error** ← Recommended

**Reason:** The handbook structure should always have content between headings. An error helps catch malformed handbooks early.

[Answer]: 

---

## Question 2: Whitespace handling in rule text
How should leading and trailing whitespace in a rule's text be handled?

A. Keep all whitespace exactly as it appears  
**B. Strip leading and trailing whitespace, but preserve internal spacing** ← Recommended  
C. Strip all extra whitespace and normalize internal spacing  
D. Other (please describe)

**Reason:** Trimming edges makes the text cleaner for embedding, while preserving the internal structure.

[Answer]: 

---

## Question 3: Score clamping in search()
When converting Chroma's cosine distance to a score (1 - distance), should we clamp the result?

A. No clamping, return the raw 1 - distance value  
**B. Clamp to [0, 1] range to handle edge cases** ← Recommended  
C. Clamp to [0.001, 0.999] to avoid exact 0 or 1  
D. Other (please describe)

**Reason:** Chroma distances should be in [0, 2] for cosine, but clamping handles any numerical edge cases gracefully.

[Answer]: 

---

## Question 4: Empty search results
If Chroma returns fewer than TOP_K passages (or none at all), what should search() return?

**A. Return whatever Chroma returns, even if it's an empty list** ← Recommended  
B. Raise an error if the list is empty  
C. Return a default passage indicating no results found  
D. Other (please describe)

**Reason:** An empty list is a valid search result and the handler can deal with it appropriately.

[Answer]: 

---

## Question 5: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, should the matching be case-sensitive?

**A. Yes, case-sensitive: only FIN-001, not fin-001 or Fin-001** ← Recommended  
B. No, case-insensitive: FIN-001, fin-001, and Fin-001 all match  
C. Normalize both the reply and passage IDs to uppercase first  
D. Other (please describe)

**Reason:** The handbook uses a consistent format (uppercase), and rule IDs in the reply should match exactly as the RULE_ID pattern defines them.

[Answer]: 

---

## Question 6: Duplicate rule IDs in reply
If the reply mentions the same rule ID multiple times (e.g., "Per FIN-001... and later FIN-001 again"), should found_rule_ids() return it once or multiple times?

**A. Return each rule ID only once, in the order it first appears** ← Recommended  
B. Return it every time it appears (duplicates in the list)  
C. Return it once at the position of its last mention  
D. Other (please describe)

**Reason:** Citations typically list each source once. The handler's citations list will show each rule once with its score.

[Answer]: 

---

## Assumptions I'm making:

1. **Handbook structure is consistent:** Each rule starts with the heading pattern `### **RULE-ID Title**` as matched by RULE_ID_PATTERN, and content follows until the next heading.

2. **Chroma is correctly configured:** The collection uses cosine distance (as already set up in build_index.py) and returns distances in the standard range.

3. **The RULE_ID pattern in handbook_search.py** (`\b[A-Z]+-\d{3}\b`) correctly matches all rule IDs in the handbook (FIN-001, AUTO-001, etc.).

4. **Handler.py already handles empty passages:** The existing handler code deals with the case where search() returns an empty list or no citations match.

5. **One passage per rule:** Each rule becomes exactly one passage in the index (no splitting of long rules, no merging of short ones).
