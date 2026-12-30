# AI Prediction Forecast Tools

[![Listed on Open Source Alternative](https://opensourcealternative.dev/badges/listed.svg)](https://opensourcealternative.dev/)

A local MCP server for preparing decision questions and checking the accuracy of binary forecasts. Use it with [AI Prediction](https://aiprediction.io/) or your own forecast log.

The server runs over standard input and output. Once installed, the three tools work offline without API keys. They process the arguments supplied by your MCP client, do not save a forecast history and do not call a prediction model.

## Run with Python

Install Python 3.11 or later and [uv](https://docs.astral.sh/uv/). Clone the repository and run the client test.

```sh
git clone https://github.com/clauxel/my_aiprediction_mcp.git
cd my_aiprediction_mcp
uv sync --frozen
uv run --frozen python test_server.py
```

Replace the directory below with the absolute path to your checkout in your MCP client configuration.

```json
{
  "mcpServers": {
    "forecast-tools": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/my_aiprediction_mcp", "run", "--frozen", "python", "server.py"]
    }
  }
}
```

## Prepare a decision

Ask your client to call `forecast_brief` with a measurable goal, an inclusive UTC deadline and two or more options.

```json
{
  "goal": "At least 30 of 200 invited teams start a paid plan",
  "deadline": "2027-03-31",
  "options": ["Guided demo", "Self-service trial"],
  "evidence": "The team can host ten demos per week."
}
```

The result separates the question, success criterion, options and evidence. The [forecast workshop](https://aiprediction.io/ai-prediction-agent/) explains how to refine the question before recording probabilities.

## Evaluate resolved events

Use the probability recorded before each outcome became known. Exclude unresolved events. Encode an event that happened as 1 and one that did not as 0.

```json
{"records":[{"probability":0.75,"outcome":1},{"probability":0.25,"outcome":0}]}
```

- `brier_score` returns a mean squared error of 0.0625 for these two events. The skill score is 0.75 relative to predicting 0.5 every time. Negative skill means the baseline did better.
- `calibration_table` returns the mean probability, observed event frequency and absolute gap in each occupied bin. The expected calibration error is the count-weighted mean gap, 0.25 here. The optional bin count defaults to 10. Probability 1 belongs to the last bin.

Each call accepts up to 10,000 resolved events. Use larger samples before drawing conclusions about calibration.

## Docker

```sh
docker build -t aiprediction-mcp .
docker run --rm -i --network none aiprediction-mcp
```

The process waits for an MCP client on stdin. Use interactive input without a pseudo-terminal.

MIT License.
