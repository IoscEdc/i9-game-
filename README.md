# FrozenLake Agent (Gemini Decision 1)

A Reinforcement Learning agent that plays **FrozenLake-v1** using Google's **Gemini Decision API** (`gemini-decision-1`) for action selection. The agent navigates a 4×4 grid from Start (S) to Goal (G) while avoiding Holes (H).

## Features

- **Gemini Decision 1 integration** — sends the current grid state as structured input and receives a discrete action choice (LEFT, DOWN, RIGHT, UP).
- **Retry logic** — automatic retries on transient API failures (e.g., HTTP 429 rate limits).
- **Configurable** — number of episodes, max steps per episode, render delay, and map rendering via environment variables.
- **Per-episode and aggregate summary** — success rate, average reward, average episode length, and average decision latency.
- **Unsafe-action masking** — the client masks probabilities for actions that would hit a wall or fall into a hole.

## Project Structure

```
Production-Rag/
└── frozenlake-agent/
    ├── main.py                 # Entry point: runs episodes, prints summary
    ├── gemini_decision_client.py  # HTTP client for Gemini Decision API w/ retries
    ├── utils.py                # Grid rendering, state prep, action helpers
    ├── requirements.txt        # Python dependencies
    ├── .env.example            # Config template (copy to .env)
    ├── .env                    # Your local config (gitignored — never commit)
    ├── .gitignore
    └── README.md
```

## Prerequisites

- Python 3.10+
- A Google Gemini API key with access to the Gemini Decisions API

## Installation

```bash
# 1. Navigate to the agent directory
cd /workspaces/Production-Rag/frozenlake-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy the example env file and fill in your values
cp .env.example .env

# 4. Edit .env and add your GEMINI_API_KEY
```

## Usage

```bash
cd /workspaces/Production-Rag/frozenlake-agent
python main.py
```

### Example Output

```
==================================================
Episode 1
==================================================

  State at step 1:
  S F F F
  F H F H
  F F F H
  H F F G

  Step   1: obs= 0 (0,0) --[▶ RIGHT]--> obs= 1 (0,1) reward=0.0 latency=1.234s
  ...

  Episode ended: SUCCESS
  ...
==================================================
SUMMARY
==================================================
Total episodes:        100
Successes:             78
Success rate:          78.0%
Average reward:        0.780
Average length:        12.4 steps
Avg latency:           1.456s per decision
==================================================
```

## How It Works

1. `main.py` creates a `gymnasium` FrozenLake-v1 environment and a `GeminiDecisionClient`.
2. For each episode:
   - The environment resets to the start state.
   - At each step, the current grid state (position, adjacent tiles, last action) is prepared and sent to the Gemini Decision API.
   - The API returns an action choice; the client applies unsafe-action masking if enabled.
   - The environment steps forward with that action.
   - The episode ends when the agent reaches the goal, falls into a hole, or hits the step limit.
3. After all episodes, a summary is printed with success rate, average reward, average length, and average latency.

## Files

- **`main.py`** — Orchestrates episodes, interacts with `gymnasium`, prints results.
- **`gemini_decision_client.py`** — Builds API payloads, sends requests to Gemini Decision API, parses responses, handles retries and unsafe-action masking.
- **`utils.py`** — Converts observations to grid coordinates, renders the ASCII map, prepares state dicts for the API.
- **`.env.example`** — Template for environment variables. Copy to `.env` and fill in your API key.

## Notes

- The `.env` file is gitignored. Never commit your API key to version control.
- If you hit rate limits (HTTP 429), the client will automatically retry with a delay.
- Set `VERBOSE=false` and `RENDER_MAP=false` in `.env` to run quietly (useful for batch evaluation).
