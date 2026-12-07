# Code Generation Plan: Module 5

File: `links.py`

## Step 1: Implement `sign()`
- [x] Import `hmac` and `hashlib` at the top of the file
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest and convert to lowercase hex string using `.hexdigest()`
- [x] Return the 64-character hex string
- [x] Remove the `raise NotImplementedError` line

## Step 2: Implement `make_token()`
- [x] Join claim_id, decision, and str(expires_at) with dots to form the payload
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload + "." + signature
- [x] Remove the `raise NotImplementedError` line

## Step 3: Implement `check_token()`
- [x] Import `re` at the top of the file for regex pattern matching
- [x] Split the token on "." to get the parts
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Parse the parts: claim_id, decision, expiry_str, signature_in_token
- [x] Validate claim_id matches the pattern `EXP-\d+` using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is all digits
- [x] Validate signature_in_token is exactly 64 characters and all hex (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert expiry_str to integer: expires_at
- [x] Reconstruct the payload: claim_id + "." + decision + "." + expiry_str
- [x] Calculate the expected signature using `sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature_in_token, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if now >= expires_at; if so, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`
- [x] Remove the `raise NotImplementedError` line

## Step 4: Implement `record_decision()`
- [x] Execute UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters (new_status, claim_id)
- [x] Get the cursor from the execute result
- [x] Check cursor.rowcount: if it's 1, return True; otherwise return False
- [x] Remove the `raise NotImplementedError` line

## Step 5: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run approvals.py list` and verify a waiting claim shows with links (file RC-10 as E013 if needed)
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass
