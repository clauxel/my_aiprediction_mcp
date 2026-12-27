---
name: ai-prediction
description: Turn a decision into a measurable yes/no forecast or score a log of resolved predictions with Brier scores and calibration gaps. Use with AI Prediction or a local forecast log.
---

# AI Prediction

## Frame a decision

Start with the choice the forecast will change. Keep the population, threshold, deadline and evidence source fixed across options.

For example, “Will demos help?” leaves the denominator open. Try “If we offer guided demos to the 200 teams on the invitation list, will at least 30 distinct teams make their first paid purchase by March 31, 2027, inclusive UTC, according to the billing export?”

Compare that with a self-service trial for the same cohort. If only one offer runs, the other forecast remains unobserved. Never score the untested option as a failure.

If available, use the local MCP tool `forecast_brief` with a measurable `goal`, a YYYY-MM-DD UTC `deadline`, distinct `options` and known `evidence`. Otherwise write the question directly. For an interactive comparison, the user can take the question to [AI Prediction](https://aiprediction.io/?utm_source=skills.sh&utm_medium=referral&utm_campaign=forecast). Keep private records local unless the user authorizes sharing.

## Record and resolve

Keep one row per event with the question, forecast timestamp, probability, resolution rule and source. Preserve revisions separately. Agree on a forecast cutoff before comparing models. Leave missing probabilities blank.

Use 1 for a confirmed yes and 0 for a confirmed no. Report unresolved and void counts separately. For each eligible event, pair the probability recorded before resolution with the observed outcome.

## Check accuracy

Pass `records` to `brier_score` and `calibration_table` when available. Otherwise average the squared differences between probability and outcome. Lower scores are better.

For example, `[{"probability":0.8,"outcome":1},{"probability":0.6,"outcome":0}]` scores (0.04 + 0.36) / 2 = 0.20. The second event accounts for 90% of total squared error.

For each probability band report the count, mean forecast and observed yes rate. A band averaging 70% with 12 successes in 20 cases overshot by 10 percentage points. Show the sample size before suggesting a change to future forecasts.
