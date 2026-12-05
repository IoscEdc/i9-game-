"""Utility functions for the FrozenLake agent.

Handles observation-to-coordinate conversion, map rendering,
and state preparation for the Laya model.
"""

from typing import Tuple, List, Dict


FROZEN_LAKE_MAP: List[str] = [
    "SFFF",
    "FHFH",
    "FFFH",
    "HFFG",
]

CELL_START = "S"
CELL_FROZEN = "F"
CELL_HOLE = "H"
CELL_GOAL = "G"
CELL_AGENT = "A"

ACTION_LEFT = 0
ACTION_DOWN = 1
ACTION_RIGHT = 2
ACTION_UP = 3

ACTION_NAMES: Dict[int, str] = {
    ACTION_LEFT: "LEFT",
    ACTION_DOWN: "DOWN",
    ACTION_RIGHT: "RIGHT",
    ACTION_UP: "UP",
}

ACTION_SYMBOLS: Dict[int, str] = {
    ACTION_LEFT: "◀",
    ACTION_DOWN: "▼",
    ACTION_RIGHT: "▶",
    ACTION_UP: "▲",
}


def obs_to_row_col(observation: int, grid_size: int = 4) -> Tuple[int, int]:
    """Convert a numerical observation to (row, col) coordinates."""
    row = observation // grid_size
    col = observation % grid_size
    return row, col


def row_col_to_obs(row: int, col: int, grid_size: int = 4) -> int:
    """Convert (row, col) coordinates to a numerical observation."""
    return row * grid_size + col


def render_map(
    grid: List[str],
    agent_pos: Tuple[int, int],
    cell_symbols: Dict[str, str] | None = None,
) -> str:
    """Render the base grid with A drawn on the agent's cell.

    The base grid never contains A, so the start cell shows A while the
    agent is on it and goes back to S as soon as the agent moves away.
    """
    cell_symbols = cell_symbols or {}
    lines: List[str] = []

    for row_idx, row_str in enumerate(grid):
        cells: List[str] = []
        for col_idx, cell in enumerate(row_str):
            if (row_idx, col_idx) == agent_pos:
                cells.append(CELL_AGENT)
            else:
                cells.append(cell_symbols.get(cell, cell))
        lines.append(" ".join(cells))

    return "\n".join(lines)


def prepare_state_for_laya(
    observation: int,
    grid: List[str] = FROZEN_LAKE_MAP,
    grid_size: int = 4,
) -> Dict:
    """Prepare the current environment state for sending to Laya."""
    row, col = obs_to_row_col(observation, grid_size)
    map_str = render_map(grid, (row, col))

    return {
        "observation": observation,
        "row": row,
        "col": col,
        "agent_row": row,
        "agent_col": col,
        "map": map_str,
        "grid_size": grid_size,
        "grid": grid,
    }


def get_action_name(action: int) -> str:
    """Get the human-readable name for an action integer."""
    return ACTION_NAMES.get(action, f"UNKNOWN({action})")


def get_action_symbol(action: int) -> str:
    """Get the symbol for an action integer."""
    return ACTION_SYMBOLS.get(action, "?")