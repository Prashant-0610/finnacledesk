# Requirements: Module 5 — Signed approval links and "first click wins"

## Goal
Implement four security functions in `links.py` that allow the manager to approve or reject expense claims through signed links, where each link can only record a decision once, even if clicked multiple times.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` creates a cryptographic signature of the payload string using HMAC-SHA256 with the given key. The signature is returned as 64 lowercase hexadecimal characters. This ensures that any change to the payload, even a single character, produces a completely different signature.

**Test:** Call `sign()` with the test payload "EXP-0035.approve.1800172800" and a 32-byte key; verify it returns exactly 64 hex characters and that changing the payload or key changes the signature.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC of the first three parts joined by dots. The token uniquely identifies one approval or rejection link for one claim with an expiry time.

**Test:** Call `make_token()` with valid inputs; verify the token has four dot-separated parts and starts with the claim ID and decision.

### FR3: Token validation
`check_token(token, key, now)` validates a token and returns `(outcome, claim_id, decision)`. The outcome is "invalid" if the token has the wrong format (not four dot-separated parts, claim ID doesn't match `EXP-\d+`, decision is not "approve" or "reject", expiry is not digits, signature is not 64 hex characters, or the signature doesn't match). The outcome is "expired" if `now >= expires_at`. The outcome is "ok" if all checks pass. For "invalid", return empty strings for claim_id and decision.

Signature comparison uses `hmac.compare_digest()` instead of `==` to prevent timing attacks: a regular comparison stops at the first different character, so measuring how long it takes reveals how much of a forged signature was correct. `hmac.compare_digest()` takes constant time regardless of where the difference is.

**Test:** Verify that a good token returns ("ok", claim_id, decision), a token with one character changed returns ("invalid", "", ""), an expired token returns ("expired", claim_id, decision), and a malformed token returns ("invalid", "", "").

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` records the manager's decision by updating the claim's status to `new_status` (either "approved" or "rejected") and setting `decided_by` to "manager", but only if the claim's current status is "manager_review". It returns `True` if the update changed a row (this click was first), or `False` if no row matched (the claim was already decided, or doesn't exist).

The function uses one SQL UPDATE with a WHERE clause that includes `status = 'manager_review'`. The database's row count after the UPDATE tells us whether the status was still "manager_review": if two clicks arrive at the same moment, only one will find the status still set to "manager_review"; the other will find it already changed, and the WHERE clause will match zero rows. This guarantees that only the first click records a decision, with no race condition.

The function does not commit; `approvals.py` manages the transaction.

**Test:** Verify that the first call to `record_decision()` returns `True` and updates the status, and a second call returns `False` and changes nothing.

## Guardrails

### G1: Links cannot be forged or altered
Every token carries an HMAC-SHA256 signature made with a secret key that only the desk holds. Changing any part of the token (the claim ID, the decision, the expiry, or even one character of the signature) makes the signature invalid, and `check_token()` refuses it. An attacker cannot create a valid token without the key, and cannot change an existing token without breaking the signature.

**Enforcement:** `check_token()` recalculates the signature for the payload and compares it with the token's signature using `hmac.compare_digest()`. If they don't match, the outcome is "invalid".

### G2: Only the first decision is recorded
If the manager clicks Approve twice, or Approve and then Reject, or two people open the same link at the same moment, only the first click records a decision. The second click changes nothing, even if it arrives in the same millisecond as the first.

**Enforcement:** `record_decision()` uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause includes the current status, so only one UPDATE will find `status = 'manager_review'`. The row count after the UPDATE tells the caller whether this click was first. No separate SELECT; the WHERE clause is the check.

### G3: Timing attacks are prevented
Signature comparison must not leak information about how many characters of a forged signature are correct. A regular `==` comparison stops at the first mismatch, so an attacker who measures response time can discover the signature one character at a time.

**Enforcement:** `check_token()` uses `hmac.compare_digest()` to compare signatures. This function takes constant time regardless of where the difference is, so timing measurements reveal nothing.

### G4: The secret key never leaves approvals.py
The key is stored in `data/approval.key` and is never printed, logged, or committed to version control. `links.py` receives the key as a parameter and uses it only for signing and checking; it never stores or exposes it.

**Enforcement:** `links.py` treats `key` as a local parameter. `data/approval.key` is already in `.gitignore`. `check.py` verifies the key is ignored. The module's rules forbid printing or logging the key.

## Summary
This module adds cryptographic security to the manager's approval links and ensures that decisions are recorded exactly once, with no race conditions and no way to forge or alter a link. The four functions in `links.py` are small, focused, and testable, with all security guarantees enforced in code.
