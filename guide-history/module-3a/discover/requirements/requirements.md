# Requirements - Module 3a: get_my_expense_claims Tool

## Goal
Add a secure tool to the FinnacleDesk MCP server that returns an employee's own expense claims. The tool enforces the critical security rule: **an employee must never see another employee's claims**, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Return Only the Asker's Claims
The tool returns expense claims where `employee_id` matches the asker, newest first (sorted by `submitted_on` date descending).

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_claims_come_newest_first` verifies E012's claims are ordered EXP-0031, then EXP-0027 (by submission date).

### FR2: No Input Parameters
The tool accepts no arguments. An empty Pydantic BaseModel with no fields enforces this, preventing the AI model from naming an employee.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

### FR3: Asker from System Metadata
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr()`, never from tool arguments. This separates authentication (the desk's responsibility) from tool logic.

**Test:** `test_a_call_with_no_asker_is_refused` verifies a call without meta fails with an error mentioning "asker".

### FR4: Complete Claim Data
Each claim includes all 9 CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (integer, rupees), `status`, `decided_by`, `submitted_on` (YYYY-MM-DD).

**Test:** `test_each_claim_has_the_described_fields` verifies all fields are present and dates are in YYYY-MM-DD format.

### FR5: Unknown Employee Handling
If the asker_id doesn't match any claim's employee_id, return an empty list (not an error). This is safe: non-existent employees have no claims.

**Test:** `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

## Guardrails (What Must Never Happen)

### G1: Cross-Employee Data Leakage
**Risk:** An employee sees another employee's claims through prompt injection or argument manipulation.

**How code enforces it:**
- The tool has zero input parameters (enforced by empty Pydantic model)
- The asker_id comes from `ctx.request_context.meta`, which the AI model never writes
- The filter `employee_id == asker_id` is applied in Python, not by the model
- Even if the model hallucinates arguments, FastMCP's validation rejects them

**Test:** `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify filtering works correctly.

### G2: MCP Protocol Breakage
**Risk:** Printing to stdout breaks the MCP server's JSON-RPC communication with the desk.

**How code enforces it:**
- All logging uses the existing `logger` instance, which writes to stderr
- No print statements are added
- Tool output is JSON returned via FastMCP, not printed

**Test:** Manual verification - the tool must work when called through `tools_check.py`, which uses the full MCP protocol.

### G3: Undefined Behavior on Missing Asker
**Risk:** A call without asker_id silently returns all claims or crashes.

**How code enforces it:**
- Check `asker_id is None` after reading from meta
- Raise a clear error: "No asker_id in request metadata"
- The error prevents any database/file access

**Test:** `test_a_call_with_no_asker_is_refused` verifies the error is raised and mentions "asker".

## How Requirements Are Tested

1. **Unit tests** (`tests/test_module3a.py`): Seven locked tests verify tool registration, filtering, sorting, field structure, no-input enforcement, error handling, and unknown employee behavior.

2. **Manual verification** (`tools_check.py`): Call the tool as E017 and E012 to see real output and verify claim IDs.

3. **Integration check** (`check.py`): Verifies the full system still works after adding the tool.

## Summary
This module adds one MCP tool with zero AI-controllable inputs. Security is enforced by reading the asker from system metadata that the model never writes, and filtering in Python code the model never sees. The tool returns JSON with complete claim data, newest first, for use by the agent in module 3b.
