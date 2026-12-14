# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Implement four functions in `links.py` to create and validate cryptographically signed approval links, and to record manager decisions exactly once. A manager can approve or reject claims by clicking a link, but forged or altered links are rejected, expired links don't work, and clicking twice changes nothing.

## Functional Requirements

### FR-1: HMAC-SHA256 signature generation
`sign(payload, key)` computes the HMAC-SHA256 signature of the payload string (UTF-8 encoded) using the secret key, returning 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex` checks that the signature for a known payload and key matches the expected hex string, that different payloads and keys produce different signatures, and that all characters are hexadecimal.

### FR-2: Token creation
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of calling `sign()` on the first three parts joined by dots.

**How tested:** `test_a_good_link_works` verifies that a token starts with the claim_id and decision, has four dot-separated parts, and passes validation with `check_token()`.

### FR-3: Valid token acceptance
`check_token(token, key, now)` returns `("ok", claim_id, decision)` when the token has the correct form (EXP-0035 pattern for claim_id, "approve" or "reject" for decision, digits for expiry, 64 hex characters for signature), the signature matches, and the current time `now` is before the expiry.

**How tested:** `test_a_good_link_works` confirms a properly formed token with valid signature and future expiry returns "ok" with the correct claim_id and decision.

### FR-4: Invalid token rejection
A token is invalid if it has the wrong number of parts, the claim_id doesn't match the EXP-\d+ pattern, the decision isn't "approve" or "reject", the expiry isn't a valid integer, the signature isn't exactly 64 hex characters, or the signature doesn't match the payload. For invalid tokens, `check_token()` returns `("invalid", "", "")`.

**How tested:** `test_a_changed_letter_is_refused` verifies that changing any character in the token (signature, decision, claim_id, or expiry) results in "invalid". `test_a_link_signed_with_another_key_is_refused` checks that a token signed with a different key is rejected. `test_a_badly_formed_token_is_refused` confirms that tokens with wrong structure are invalid.

### FR-5: Expired token rejection
When the current time `now` is at or after the expiry timestamp, `check_token()` returns `("expired", claim_id, decision)`. The claim_id and decision are returned so the manager page can show what claim the link was for.

**How tested:** `test_an_expired_link_is_refused` creates a token that expires in the past and another that expires at exactly `now`, confirming both return "expired" but still provide the claim_id and decision.

### FR-6: First click wins
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to "manager", but only if the claim's current status is "manager_review". The function uses one UPDATE statement with a WHERE clause that includes both conditions. It returns True if a row was updated (this was the first click), or False if no row matched (the claim was already decided or not waiting).

**How tested:** `test_the_first_click_records_the_decision` confirms that the first call updates the status and returns True. `test_a_second_click_changes_nothing` verifies that a second call returns False and leaves the status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` checks that a claim with any other status is never modified.

## Guardrails

**G-1: Timing-safe signature comparison**  
Signatures must be compared using `hmac.compare_digest()`, never with `==`. String equality checks (`==`) can leak information about how many characters matched through timing differences, potentially allowing an attacker to forge signatures by measuring response times.

**How enforced:** `check_token()` validates the signature using `hmac.compare_digest(computed_signature, provided_signature)`. The function first validates that the provided signature is exactly 64 hex characters, then computes the expected signature and uses the timing-safe comparison.

**G-2: Atomic decision recording**  
Two simultaneous clicks on Approve and Reject must not both succeed. The database guarantees that exactly one UPDATE will find `status = 'manager_review'`; the other will find the status already changed and update zero rows.

**How enforced:** `record_decision()` uses a single guarded UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The function never reads the status first. It checks the cursor's `rowcount` attribute after the UPDATE: 1 means first click (return True), 0 means already decided (return False). The caller (`approvals.py`) runs this inside a transaction with `BEGIN IMMEDIATE`, preventing concurrent updates to the same row.

**G-3: No transaction management in record_decision**  
`record_decision()` must not call `commit()` or `rollback()`. The caller (`approvals.py`) manages the transaction and needs control to commit both the claims table update and the approval_requests table update atomically, or to roll back both if anything fails.

**How enforced:** The function performs only the UPDATE statement and returns the result. All transaction control (BEGIN, COMMIT, ROLLBACK) happens in `approvals.py`.

## Testing

The module is complete when these five checks pass with real output:

1. **Module tests:** `uv run pytest tests/test_module5.py` passes all tests in the locked test file.

2. **Regression:** `uv run pytest` passes all tests including earlier modules.

3. **Link generation:** `uv run approvals.py list` shows a waiting claim (RC-10 as E013) with valid Approve and Reject links.

4. **Decision recording:** `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. **Code quality:** `uv run check.py` passes every line.
