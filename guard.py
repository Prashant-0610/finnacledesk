"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the text (E followed by exactly 3 digits, case-insensitive)
    staff_ids = re.findall(r'[Ee]\d{3}', text)
    
    # Check if any ID is not the asker's own (case-insensitive comparison)
    for staff_id in staff_ids:
        if staff_id.upper() != asker_id.upper():
            return {
                "title": "Access to other employee data",
                "reason": "I can only show you your own claims and information."
            }
    
    # No other employee's ID found, or no IDs at all
    return None
