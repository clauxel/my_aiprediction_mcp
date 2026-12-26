"""Exercise the real server through the official MCP stdio client."""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))])
    async with stdio_client(params) as streams, ClientSession(*streams) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == {"brier_score", "forecast_brief", "calibration_table"}
        for t in tools:
            assert t.annotations.readOnlyHint and not t.annotations.openWorldHint

        async def call(name, bad=False, **args):
            result = await client.call_tool(name, args)
            assert bool(result.isError) == bad, result
            if not bad:
                return json.loads(result.content[0].text)

        brief = dict(goal="30 paid trials", deadline="2028-02-29", options=["Guided", "Self-service"])
        assert "UTC" in (await call("forecast_brief", **brief))["question"]
        for extra in [dict(deadline="2027-02-29"), dict(options=[" A", "a"]), dict(goal="")]:
            await call("forecast_brief", bad=True, **(brief | extra))
        data = [dict(probability=.75, outcome=1), dict(probability=.25, outcome=0)]
        assert (await call("brier_score", records=data))["brier"] == .0625
        assert (await call("calibration_table", records=data, bins=2))["ece"] == .25
        edges = [dict(probability=p, outcome=p) for p in (0, 1)]
        assert (await call("brier_score", records=edges))["skill_vs_half"] == 1
        assert [x["bin"] for x in (await call("calibration_table", records=edges))["bins"]] == [0, 9]
        for bad in [[], [dict(probability=1.2, outcome=1)], [dict(probability=.1, outcome=True)]]:
            await call("brier_score", bad=True, records=bad)
        await call("calibration_table", bad=True, records=data, bins=0)
        print("MCP initialization, discovery, 3 tools and 12 calls passed.")


if __name__ == "__main__":
    asyncio.run(main())
