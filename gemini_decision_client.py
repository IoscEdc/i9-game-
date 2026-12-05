"""Client for the Gemini Decisions API (gemini-decision-1) as the FrozenLake decision-maker.

Sends the current FrozenLake state as shared input plus one `choice` question
and receives an action (LEFT, DOWN, RIGHT, UP). Measures latency and handles
API errors gracefully.
"""

import json
import os
import time
from typing import Dict, Optional, Tuple

import requests
from dotenv import load_dotenv

load_dotenv()

VALID_ACTIONS = {"LEFT", "DOWN", "RIGHT", "UP"}

ACTION_TO_INT: Dict[str, int] = {"LEFT": 0, "DOWN": 1, "RIGHT": 2, "UP": 3}

ACTIONS = {"LEFT": (0, -1), "DOWN": (1, 0), "RIGHT": (0, 1), "UP": (-1, 0)}
TILE_LABEL = {"F": "safe", "S": "safe", "H": "hole", "G": "goal"}

QUESTION_KEY = "next_move"

DECISIONS_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"

class GeminiDecisionClient:
    """HTTP client for the Gemini Decisions API."""

    ACTIONS = ACTIONS

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None,
        mask_unsafe: bool = True,
    ) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.model = model or os.getenv("GEMINI_DECISION_MODEL", "gemini-decision-1")
        self.timeout = timeout or int(os.getenv("GEMINI_REQUEST_TIMEOUT", "30"))
        self.mask_unsafe = mask_unsafe
        self.url = os.getenv("GEMINI_DECISIONS_URL", DECISIONS_URL)

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is not set. "
                "Please configure it in your .env file or pass it directly."
            )

    # ------------------------------------------------------------------ #
    # Request building
    # ------------------------------------------------------------------ #
    def _build_headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key,
        }

    @staticmethod
    def _parse_grid(m):
        if isinstance(m, str):
            rows = [ln.strip() for ln in m.strip().splitlines() if ln.strip()]
            return [ln.split() if " " in ln else list(ln) for ln in rows]
        return [list(r) for r in m]

    def _adjacent_tiles(self, grid, r, c) -> Dict[str, str]:
        n = len(grid)
        out = {}
        for name, (dr, dc) in self.ACTIONS.items():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < n and 0 <= nc < n):
                out[name] = "WALL"
            else:
                t = grid[nr][nc]
                out[name] = f"{t} ({TILE_LABEL[t]}, row {nr}, col {nc})"
        return out

    def _build_payload(self, state: Dict) -> Dict:
        grid = self._parse_grid(state["grid"])  # clean base grid: S F H G only
        n = len(grid)
        r, c = state["row"], state["col"]

        marked = [row[:] for row in grid]
        marked[r][c] = "A"
        grid_lines = [" ".join(row) for row in marked]

        last = n - 1
        # Structured data goes in as a JSON string, per the docs.
        shared_input = json.dumps(
            {
                "grid": grid_lines,
                "position": {"row": r, "col": c},
                "goal": {"row": last, "col": last},
                "adjacent_tiles": self._adjacent_tiles(grid, r, c),
                "last_action": state.get("last_action"),
            }
        )

        payload = {
            "model": self.model,
            "input": shared_input,
            "questions": {
                QUESTION_KEY: {
                    "type": "choice",
                    "instructions": (
                        f"An agent A is on a {n}x{n} FrozenLake grid (`grid`; rows increase "
                        "downward, columns increase to the right) and must reach G at `goal`. "
                        "Legend: S=start, F=safe frozen tile, H=hole (fatal, never enter), "
                        "G=goal, A=current agent position. Using `adjacent_tiles`, which "
                        "single move is safe (not a WALL, not a hole) and gets the agent "
                        "closest to G?"
                    ),
                    # Option keys are sorted alphabetically by the API; order here is irrelevant.
                    "criteria": {
                        "UP": "Move to the tile above A (row decreases).",
                        "DOWN": "Move to the tile below A (row increases).",
                        "LEFT": "Move to the tile left of A (column decreases).",
                        "RIGHT": "Move to the tile right of A (column increases).",
                    },
                }
            },
        }
        return payload

    # ------------------------------------------------------------------ #
    # Response parsing
    # ------------------------------------------------------------------ #
    def _legal_actions(self, state: Dict) -> set:
        """Actions that don't hit a wall or a hole."""
        grid = self._parse_grid(state["grid"])
        adjacent = self._adjacent_tiles(grid, state["row"], state["col"])
        return {
            a for a, desc in adjacent.items()
            if desc != "WALL" and not desc.startswith("H ")
        }

    def _parse_action(self, response_data: Dict, state: Dict) -> Optional[str]:
        answer = response_data.get("answers", {}).get(QUESTION_KEY, {})
        probs = answer.get("probabilities") or {}
        choice = answer.get("choice")

        if self.mask_unsafe and probs:
            legal = self._legal_actions(state)
            candidates = {a: p for a, p in probs.items() if a in legal}
            if candidates:
                choice = max(candidates, key=candidates.get)

        if choice is None:
            return None
        choice = str(choice).strip().upper()
        return choice if choice in VALID_ACTIONS else None

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def get_action(self, state: Dict) -> Tuple[Optional[int], Optional[float]]:
        """Send the current state to Gemini Decision 1 and receive an action.

        Returns (action_int, latency_seconds). action_int is one of
        0 (LEFT), 1 (DOWN), 2 (RIGHT), 3 (UP), or None on failure.
        """
        payload = self._build_payload(state)
        headers = self._build_headers()

        start_time = time.perf_counter()

        try:
            response = requests.post(
                self.url, json=payload, headers=headers, timeout=self.timeout
            )
            if not response.ok:
                print(f"[GeminiDecisionClient] Status: {response.status_code}")
                print(f"[GeminiDecisionClient] Server response: {response.text}")
                return None, time.perf_counter() - start_time
        except requests.exceptions.RequestException as exc:
            elapsed = time.perf_counter() - start_time
            print(f"[GeminiDecisionClient] API request failed after {elapsed:.3f}s: {exc}")
            return None, None

        elapsed = time.perf_counter() - start_time

        try:
            response_data = response.json()
        except ValueError as exc:
            print(f"[GeminiDecisionClient] Failed to parse JSON response: {exc}")
            return None, elapsed

        action_str = self._parse_action(response_data, state)
        if action_str is None:
            print(f"[GeminiDecisionClient] Invalid or missing action in response: {response_data}")
            return None, elapsed

        return ACTION_TO_INT[action_str], elapsed

    def get_action_with_retry(
        self,
        state: Dict,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ) -> Tuple[Optional[int], Optional[float]]:
        """Get an action with automatic retries on failure."""
        for attempt in range(1, max_retries + 1):
            action_int, latency = self.get_action(state)
            if action_int is not None:
                return action_int, latency

            if attempt < max_retries:
                print(
                    f"[GeminiDecisionClient] Retry {attempt}/{max_retries} "
                    f"after {retry_delay}s delay..."
                )
                time.sleep(retry_delay)

        print(f"[GeminiDecisionClient] All {max_retries} attempts failed.")
        return None, None