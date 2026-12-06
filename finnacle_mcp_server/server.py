"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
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


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. Empty: the tool takes no parameters."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: none. This tool takes no parameters. The employee is identified from the system context.
    
    Returns: a JSON list of expense claims, newest first by expense_date. Each claim has:
    - claim_id: string, the unique claim identifier (e.g. "EXP-0033")
    - employee_id: string, the employee who made the claim (e.g. "E017")
    - expense_date: string, date in YYYY-MM-DD format (e.g. "2026-12-07")
    - vendor: string, where the expense was made (e.g. "The Bay Leaf")
    - category: string, type of expense (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: integer, amount in rupees (e.g. 650, 1840)
    - status: string, approval status (e.g. "pending", "approved")
    - decided_by: string, who approved it, or empty string if pending
    - submitted_on: string, submission date in YYYY-MM-DD format (e.g. "2026-12-08")
    
    Returns an empty list if the employee has no claims.
    """
    import csv
    from pathlib import Path
    
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise RuntimeError("No asker_id in request")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read the expense claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter claims for this employee
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Convert amount to integer
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    # Sort by expense_date descending (newest first)
    my_claims_sorted = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(my_claims_sorted, ensure_ascii=False)
