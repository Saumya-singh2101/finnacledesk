# Requirements Verification Questions: Module 5

## Q1: Token validation strictness
When checking a token's form in `check_token()`, should we validate that the claim_id matches the pattern `EXP-\d+`, or just check that the token has four dot-separated parts with the right character types?

A) Validate the exact claim_id pattern (EXP- followed by digits)  
B) Only check that there are four parts and the signature is 64 hex characters  
C) Trust any claim_id as long as the signature matches  
D) Other (please describe)

**Recommended:** A — The test file shows claim IDs like "EXP-0035", and validating the pattern protects against obviously malformed tokens before we do expensive signature checking.

[Answer]: A

## Q2: Expiry boundary condition
The docstring says a link at exactly its expiry time is expired. Should `check_token()` return "expired" when `now == expires_at`, or only when `now > expires_at`?

A) Return "expired" when `now >= expires_at` (at or after)  
B) Return "expired" only when `now > expires_at` (strictly after)  
C) Other (please describe)

**Recommended:** A — The docstring says "now is at or after the expiry", and treating the boundary as expired is safer: a link that expires at second X shouldn't work during second X.

[Answer]: A

## Q3: Invalid token return values
When a token is invalid (wrong form, bad signature, etc.), should `check_token()` return empty strings for claim_id and decision, as the docstring says, or should it return the parsed claim_id and decision even though the token failed validation?

A) Return ("invalid", "", "") for all invalid tokens  
B) Return the parsed claim_id and decision even if the signature is wrong  
C) Other (please describe)

**Recommended:** A — The docstring explicitly says "For 'invalid', return '' for claim_id and decision." This prevents using unverified data.

[Answer]: A

## Q4: record_decision transaction behavior
The function runs inside a transaction managed by `approvals.py`. Should `record_decision()` catch any database exceptions, or let them propagate to the caller?

A) Let all exceptions propagate; the caller manages the transaction  
B) Catch and log exceptions, returning False  
C) Other (please describe)

**Recommended:** A — The docstring says "approvals.py runs it inside its own transaction." The caller has a try-except block and handles rollback, so we should let exceptions propagate normally.

[Answer]: A

## Q5: Signature comparison timing safety
The rules say to use `hmac.compare_digest()` to prevent timing attacks. Should we also validate the signature length before comparing, or rely on `compare_digest()` to handle mismatched lengths safely?

A) Check the signature is exactly 64 hex characters before calling `compare_digest()`  
B) Call `compare_digest()` directly; it handles length mismatches safely  
C) Other (please describe)

**Recommended:** A — Validating the form first (64 hex characters) catches obvious errors early and makes the code clearer. `compare_digest()` is safe either way, but validating first is good practice.

[Answer]: A

## Q6: Empty or whitespace-only tokens
How should `check_token()` handle an empty string or whitespace-only token?

A) Return ("invalid", "", "") immediately  
B) Try to parse it and let it fail naturally when splitting  
C) Other (please describe)

**Recommended:** A — An empty or whitespace-only token is obviously invalid, and checking for it early makes the function more robust and the code clearer.

[Answer]: A

---

## Assumptions

1. **Signature encoding:** The signature is computed over the UTF-8 bytes of the payload string "claim_id.decision.expires_at", and returned as lowercase hexadecimal.

2. **Decision values:** Only "approve" and "reject" are valid decision values in a token.

3. **Expiry format:** The expiry in a token is a Unix timestamp (seconds since 1970-01-01 00:00:00 UTC) represented as a decimal integer string.

4. **Database atomicity:** The UPDATE in `record_decision()` is atomic; if two calls run simultaneously, exactly one will update the row.

5. **Claim status values:** A claim waiting for the manager has `status = 'manager_review'`. After a decision, the status becomes "approved" or "rejected".

6. **No logging in links.py:** The four functions do not log anything; `approvals.py` handles all logging.
