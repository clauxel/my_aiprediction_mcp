"""Local forecasting tools for MCP clients."""
from datetime import date
from math import fsum
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict, Field, StrictInt, StrictStr

mcp = FastMCP("AI Prediction Forecast Tools", website_url="https://aiprediction.io/")
local = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)


class Forecast(BaseModel):
    """A probability recorded before resolution and its binary outcome."""
    model_config = ConfigDict(extra="forbid", strict=True)
    probability: float = Field(ge=0, le=1, allow_inf_nan=False)
    outcome: StrictInt = Field(ge=0, le=1)


Batch = Annotated[list[Forecast], Field(min_length=1, max_length=10000)]


@mcp.tool(annotations=local)
def forecast_brief(goal: StrictStr, deadline: StrictStr, options: list[StrictStr],
                   evidence: StrictStr = "") -> dict:
    """Turn a measurable goal, YYYY-MM-DD deadline and distinct choices into a decision brief."""
    choices = [v.strip() for v in options]
    if not goal.strip() or not 2 <= len(choices) <= 30 or not all(choices):
        raise ValueError("Supply a goal and 2 to 30 nonblank options.")
    if len(set(x.casefold() for x in choices)) != len(choices):
        raise ValueError("Use distinct options.")
    if date.fromisoformat(deadline).isoformat() != deadline:
        raise ValueError("Use YYYY-MM-DD.")
    return {"question": f"Which option is most likely to achieve this goal by the end of {deadline} UTC?",
            "success_criterion": goal.strip(), "options": choices, "evidence": evidence.strip(),
            "follow_up": "What assumptions drive the ranking and what evidence could reverse it?"}


@mcp.tool(annotations=local)
def brier_score(records: Batch) -> dict:
    """Calculate mean squared error for resolved forecasts and compare with a 50% baseline."""
    score = fsum((r.probability - r.outcome) ** 2 for r in records) / len(records)
    return {"count": len(records), "brier": score, "skill_vs_half": 1 - score / 0.25}


@mcp.tool(annotations=local)
def calibration_table(records: Batch, bins: Annotated[StrictInt, Field(ge=1, le=100)] = 10) -> dict:
    """Group forecasts by probability and measure observed frequencies and weighted absolute gaps."""
    groups = {}
    for r in records:
        i = min(bins - 1, int(r.probability * bins))
        groups.setdefault(i, []).append(r)
    rows = []
    for i, group in sorted(groups.items()):
        predicted = fsum(r.probability for r in group) / len(group)
        observed = sum(r.outcome for r in group) / len(group)
        rows.append({"bin": i, "count": len(group), "mean_probability": predicted,
                     "observed": observed, "gap": abs(predicted - observed)})
    return {"bins": rows, "ece": fsum(x["gap"] * x["count"] for x in rows) / len(records)}


if __name__ == "__main__":
    mcp.run(transport="stdio")
