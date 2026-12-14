# Execution Plan: Module 5

## Files to change

### links.py
Fill in four empty functions that currently raise `NotImplementedError`:

1. **sign(payload, key)** - Compute HMAC-SHA256 signature and return as hex
2. **make_token(claim_id, decision, expires_at, key)** - Build the four-part token string
3. **check_token(token, key, now)** - Validate form, signature, and expiry
4. **record_decision(conn, claim_id, new_status)** - Execute guarded UPDATE and return rowcount result

## Implementation order

1. **sign()** - Start here because make_token() and check_token() both need it
2. **make_token()** - Uses sign() to create tokens
3. **check_token()** - Uses sign() to validate tokens, requires careful parsing and validation
4. **record_decision()** - Independent of the other three, implements the database UPDATE

## Tests to run

All tests are in the locked file `tests/test_module5.py`:
- `test_the_signature_is_hmac_sha256_in_hex` - validates sign()
- `test_a_good_link_works` - validates make_token() and check_token() together
- `test_a_changed_letter_is_refused` - validates signature checking in check_token()
- `test_a_link_signed_with_another_key_is_refused` - validates key checking
- `test_a_badly_formed_token_is_refused` - validates token form checking
- `test_an_expired_link_is_refused` - validates expiry checking
- `test_the_first_click_records_the_decision` - validates record_decision() first click
- `test_a_second_click_changes_nothing` - validates second click returns False
- `test_a_claim_that_is_not_waiting_is_never_changed` - validates status guard

After all module tests pass, run `uv run pytest` to verify no regression in earlier modules, then run the terminal commands and `uv run check.py`.

## What we will NOT do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (all are given and locked)
- We will not add transaction management to `record_decision()` (the caller owns the transaction)
- We will not add logging to any of the four functions (approvals.py handles logging)
- We will not create or manage the secret key file (approvals.py handles that)
- We will not add extra validation beyond what the requirements specify (keep the functions focused)
