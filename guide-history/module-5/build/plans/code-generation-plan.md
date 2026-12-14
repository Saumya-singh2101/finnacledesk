# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of links.py
- [x] Remove the `NotImplementedError` from `sign()`
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 digest using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest as a lowercase string using `.hexdigest()`
- [x] Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` to verify

### Step 2: Implement make_token()
- [x] Remove the `NotImplementedError` from `make_token()`
- [x] Build the payload string by joining claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`
- [ ] Run `uv run pytest tests/test_module5.py::test_a_good_link_works` to verify

### Step 3: Implement check_token() - validation and parsing
- [x] Remove the `NotImplementedError` from `check_token()`
- [x] Strip whitespace from the token and check if it's empty; return `("invalid", "", "")` if so
- [x] Split the token on dots; return `("invalid", "", "")` if it doesn't have exactly 4 parts
- [x] Unpack the four parts: `claim_id, decision, expiry_str, provided_signature = parts`
- [x] Validate claim_id matches the pattern `EXP-\d+` using a regex or startswith/isdigit check
- [x] Validate decision is either "approve" or "reject"
- [x] Try to parse expiry_str as an integer; catch ValueError and return invalid if it fails
- [x] Validate provided_signature is exactly 64 characters and all are hexadecimal (0-9a-f)
- [x] Return `("invalid", "", "")` if any validation fails

### Step 4: Implement check_token() - signature and expiry verification
- [x] Build the payload string from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if the token is expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`
- [x] Run all check_token tests: `uv run pytest tests/test_module5.py -k check_token` to verify

### Step 5: Implement record_decision()
- [x] Remove the `NotImplementedError` from `record_decision()`
- [x] Execute a guarded UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters: `(new_status, "manager", claim_id)`
- [x] Get the cursor from the execute call
- [x] Check `cursor.rowcount`: return `True` if it equals 1, `False` if it equals 0
- [x] Run `uv run pytest tests/test_module5.py -k record_decision` to verify

### Step 6: Run all module tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` to ensure no regression in earlier modules

### Step 7: Terminal command verification
- [x] Run `uv run approvals.py list` to check if RC-10 as E013 is waiting
- [x] If no claim is waiting and we haven't filed one yet, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013` then `uv run ask.py "Yes, file it" --as E013`
- [x] Run `uv run approvals.py list` again and copy the Approve link
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same decide command again and verify it prints "Decision already recorded"

### Step 8: Final verification
- [x] Run `uv run check.py` and verify all lines pass
