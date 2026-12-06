"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot name an employee."""
    pass


def _read_expense_claims(asker_id: str) -> list[dict]:
    """Read expense claims for the given employee from data/expense_claims.csv.
    
    Returns claims where employee_id matches asker_id, sorted newest first by submitted_on.
    """
    claims_file = Path("data/expense_claims.csv")
    matching_claims = []
    
    with claims_file.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker_id:
                # Convert amount from string to int
                row["amount"] = int(row["amount"])
                matching_claims.append(row)
    
    # Sort by submitted_on descending (newest first)
    matching_claims.sort(key=lambda claim: claim["submitted_on"], reverse=True)
    
    return matching_claims


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the calling employee's expense claims.
    
    This tool takes NO input. It returns the expense claims of the employee who is asking.
    
    Returns: a JSON list of expense claims, newest first (by submission date). Each claim has:
    - claim_id: the claim's ID, for example EXP-0033
    - employee_id: the employee who submitted it
    - expense_date: the date the expense occurred, in YYYY-MM-DD format
    - vendor: who was paid
    - category: expense type (meal, local_conveyance, client_entertainment, etc.)
    - amount: amount in rupees, as an integer
    - status: pending or approved
    - decided_by: who approved it, or empty if pending
    - submitted_on: when the claim was submitted, in YYYY-MM-DD format
    
    Returns only the calling employee's claims. If the employee has no claims, returns an empty list.
    """
    asker_id = asker_id_from(ctx)
    
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    claims = _read_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)
