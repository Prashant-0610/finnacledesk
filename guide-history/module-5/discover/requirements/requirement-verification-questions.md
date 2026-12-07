# Requirements Verification Questions: Module 5

## Q1: Token format validation
When `check_token()` receives a malformed token (wrong number of parts, claim ID doesn't match the pattern EXP-\d+, decision is not "approve" or "reject", expiry is not digits, or signature is not 64 hex characters), what should it return?

A. Return ("invalid", "", "") immediately without checking the signature  
B. Return ("invalid", claim_id, decision) with whatever could be parsed  
C. Try to parse what it can and check the signature anyway  
D. Raise a ValueError  
E. Other (please describe)

**Recommended: A** — The docstring says return "" for claim_id and decision when the outcome is "invalid", and checking a signature for a malformed token wastes time and could leak timing information.

[Answer]:

---

## Q2: Expiry boundary condition
When `check_token()` receives a token where the expiry exactly equals `now` (not before, not after, but equal), should it be considered expired?

A. Yes, expired (now >= expiry means expired)  
B. No, still valid (only now > expiry means expired)  
C. Other (please describe)

**Recommended: A** — The docstring says "now is at or after the expiry" means expired, so equality counts as expired.

[Answer]:

---

## Q3: Database operation for "first click wins"
The `record_decision()` function must ensure only the first click records the decision, even if two clicks arrive at the same moment. Which approach should it use?

A. Read the status first with SELECT, check if it's 'manager_review', then UPDATE if it was  
B. One UPDATE with WHERE claim_id = ? AND status = 'manager_review', check the row count  
C. Use a UNIQUE constraint and catch the exception  
D. Lock the row with SELECT FOR UPDATE, then UPDATE  
E. Other (please describe)

**Recommended: B** — The module's rules say "one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write."

[Answer]:

---

## Q4: What record_decision() sets
When `record_decision()` updates a claim, what columns should it set?

A. Only `status` to the new_status  
B. `status` to new_status and `decided_by` to 'manager'  
C. `status`, `decided_by`, and a timestamp  
D. Other (please describe)

**Recommended: B** — The docstring says "set status to new_status and decided_by to 'manager'". Timestamps are approvals.py's job, not ours.

[Answer]:

---

## Q5: Signature comparison timing safety
When comparing the signature in a token with the expected signature, which method should `check_token()` use?

A. Regular string comparison with ==  
B. `hmac.compare_digest()`  
C. Compare byte by byte until a mismatch  
D. Other (please describe)

**Recommended: B** — The module's rules say "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right."

[Answer]:

---

## Assumptions

1. **Token parsing is strict**: Any deviation from the exact format `claim_id.decision.expires_at.signature` returns "invalid".

2. **The signature is case-sensitive**: HMAC produces lowercase hex, so uppercase letters in a signature mean it's invalid.

3. **The key is always 32 bytes**: The tests use 32-byte keys, and approvals.py creates 32-byte keys, so we can assume that's the standard.

4. **UTF-8 encoding for signatures**: When signing a payload string, we encode it as UTF-8 bytes before passing it to HMAC.

5. **No logging or error messages in links.py**: The functions return outcomes; the caller (approvals.py) handles logging.

6. **record_decision() assumes the claim exists**: If the WHERE clause matches zero rows because the claim doesn't exist or its status is not 'manager_review', both cases return False (this click was not first).

---

Please fill in [Answer]: for each question, then I'll write the requirements document.
