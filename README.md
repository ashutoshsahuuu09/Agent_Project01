# CrowdWisdomTrading Predictions Agent

Assessment backend project in Python with an agent-based workflow for:
- discovering near-term crypto prediction markets on Polymarket and Kalshi,
- collecting latest market bars (target: 1000 bars),
- forecasting next move (up/down) with a Kronos integration hook,
- sizing positions with Kelly criterion,
- running a Hermes-style feedback loop that adapts risk based on outcomes.

## Architecture

1. `SearchAgent`: finds BTC/ETH prediction markets from Polymarket + Kalshi.
2. `DataAgent`: fetches latest OHLCV bars (prefers Apify actor, falls back to Binance API).
3. `PredictionAgent`: predicts next 5m direction using Kronos adapter (fallback baseline if Kronos unavailable).
4. `RiskAgent`: computes Kelly position size from estimated edge.
5. `FeedbackLoopAgent`: stores outcomes and scales risk multiplier over time.
6. `Orchestrator`: runs all agents as a looped pipeline.

## Project layout

`src/crowdwisdom_trading/`
- `config.py` - environment settings
- `logging_config.py` - structured logging setup
- `models.py` - typed data structures
- `services/` - external API clients (Apify, market APIs, bars)
- `agents/` - agent implementations
- `orchestrator.py` - end-to-end pipeline coordinator
- `main.py` - executable entrypoint

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate    # Windows PowerShell
pip install -r requirements.txt
```

## Environment variables

Create `.env` (optional) or export variables:

```bash
OPENROUTER_API_KEY=...
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
APIFY_TOKEN=...
APIFY_OHLCV_ACTOR_ID=your-actor-id
RISK_FREE_BET_SIZE=100.0
DATABASE_PATH=./runtime/predictions.db
```

Notes:
- If `APIFY_TOKEN` or actor id is missing, bars fallback to Binance klines API.
- If Kronos package/model is unavailable, prediction falls back to momentum baseline.

## Run

```bash
python run.py
```

This executes one full cycle:
- market discovery,
- bars fetch,
- prediction and confidence,
- Kelly sizing,
- result logging to SQLite.

## Hermes-agent framework note

The repository implements a Hermes-like autonomous loop (observe -> decide -> act -> learn) in code.
For production deployment with Hermes Agent runtime, use these modules as callable skills/tools from Hermes.

## Scaling ideas implemented in code hooks

- Add assets by extending `DEFAULT_ASSETS`.
- Support 15m arb logic by adding additional horizons in `PredictionAgent`.
- Add user visibility via API/websocket layer (not included in this backend-only assessment scaffold).
