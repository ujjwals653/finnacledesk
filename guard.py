"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Match staff IDs: E followed by 3 or 4 digits, case-insensitive
    pattern = r'\bE\d{3,4}\b'
    found_ids = re.findall(pattern, text, re.IGNORECASE)
    
    # Check if any found ID is not the asker's (case-insensitive comparison)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    return None

