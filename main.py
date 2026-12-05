# """Main entry point for the Laya-controlled FrozenLake agent."""

# import os
# import sys
# import time
# from typing import Dict, List

# import gymnasium as gym
# from dotenv import load_dotenv

# from laya_client import LayaClient
# from utils import (
#     obs_to_row_col,
#     prepare_state_for_laya,
#     render_map,
#     get_action_name,
#     get_action_symbol,
#     FROZEN_LAKE_MAP,
# )

# load_dotenv()

# INT_TO_ACTION = {0: "LEFT", 1: "DOWN", 2: "RIGHT", 3: "UP"}
# NUM_EPISODES = int(os.getenv("NUM_EPISODES", "100"))
# MAX_STEPS_PER_EPISODE = int(os.getenv("MAX_STEPS_PER_EPISODE", "100"))
# VERBOSE = os.getenv("VERBOSE", "true").lower() == "true"
# RENDER_DELAY = float(os.getenv("RENDER_DELAY", "0.5"))
# RENDER_MAP = os.getenv("RENDER_MAP", "true").lower() == "true"


# def run_episode(
#     env: gym.Env,
#     client: LayaClient,
#     episode_idx: int,
#     max_steps: int,
#     verbose: bool = True,
# ) -> Dict:
#     """Run a single episode of FrozenLake using Laya for action selection."""
#     observation, _ = env.reset()
#     total_reward = 0.0
#     steps = 0
#     success = False
#     done = False
#     last_action = None   

#     if verbose:
#         print(f"\n{'=' * 50}")
#         print(f"Episode {episode_idx + 1}")
#         print(f"{'=' * 50}")

#     while not done and steps < max_steps:
#         # Prepare state for Laya
#         state = prepare_state_for_laya(observation)
#         state["last_action"] = last_action  

#         # Render the current map before the action
#         if verbose and RENDER_MAP:
#             print(f"\n  State at step {steps + 1}:")
#             print(render_map(FROZEN_LAKE_MAP, (state["row"], state["col"])))

#         # Get action from Laya
#         action, latency = client.get_action(state)

#         if action is None:
#             if verbose:
#                 print(
#                     f"  Step {steps + 1}: Laya failed to return an action. Skipping."
#                 )
#             break
#         last_action = INT_TO_ACTION[action]
        
#         next_observation, reward, terminated, truncated, _ = env.step(action)
#         done = terminated or truncated

#         total_reward += reward
#         steps += 1

#         row, col = obs_to_row_col(observation)
#         next_row, next_col = obs_to_row_col(next_observation)

#         if verbose:
#             action_name = get_action_name(action)
#             action_symbol = get_action_symbol(action)
#             print(
#                 f"  Step {steps:3d}: obs={observation:2d} "
#                 f"({row},{col}) --[{action_symbol} {action_name}]--> "
#                 f"obs={next_observation:2d} ({next_row},{next_col}) "
#                 f"reward={reward:.1f} "
#                 f"latency={latency:.3f}s"
#             )

#         if terminated:
#             success = reward > 0
#             if verbose:
#                 status = "SUCCESS" if success else "FELL IN HOLE"
#                 print(f"  Episode ended: {status}")
#                 # Render final map
#                 if RENDER_MAP:
#                     print(render_map(FROZEN_LAKE_MAP, (next_row, next_col)))

#         observation = next_observation

#         # Small delay so you can watch the agent play
#         if verbose and RENDER_DELAY > 0:
#             time.sleep(RENDER_DELAY)

#     if steps >= max_steps and not done:
#         if verbose:
#             print(f"  Episode ended: MAX STEPS REACHED")

#     return {
#         "total_reward": total_reward,
#         "steps": steps,
#         "success": success,
#     }


# def print_summary(results: List[Dict]) -> None:
#     """Print a summary of all episode results."""
#     total_episodes = len(results)
#     successes = sum(1 for r in results if r["success"])
#     total_reward = sum(r["total_reward"] for r in results)
#     total_steps = sum(r["steps"] for r in results)

#     success_rate = (successes / total_episodes * 100) if total_episodes > 0 else 0.0
#     avg_reward = total_reward / total_episodes if total_episodes > 0 else 0.0
#     avg_length = total_steps / total_episodes if total_episodes > 0 else 0.0

#     print("\n" + "=" * 50)
#     print("SUMMARY")
#     print("=" * 50)
#     print(f"Total episodes:  {total_episodes}")
#     print(f"Successes:       {successes}")
#     print(f"Success rate:    {success_rate:.1f}%")
#     print(f"Average reward:  {avg_reward:.3f}")
#     print(f"Average length:  {avg_length:.1f} steps")
#     print("=" * 50)


# def main() -> None:
#     """Main entry point."""
#     env = gym.make(
#         "FrozenLake-v1",
#         desc=FROZEN_LAKE_MAP,
#         is_slippery=False,
#         render_mode="ansi",
#     )

#     try:
#         client = LayaClient()
#     except ValueError as exc:
#         print(f"[ERROR] {exc}")
#         print("Please copy .env.example to .env and fill in your values.")
#         sys.exit(1)

#     print(f"Starting {NUM_EPISODES} episodes of FrozenLake with Laya...")
#     print(f"Max steps per episode: {MAX_STEPS_PER_EPISODE}")
#     print(f"Laya endpoint: {client.endpoint}")

#     results: List[Dict] = []

#     for episode_idx in range(NUM_EPISODES):
#         result = run_episode(
#             env,
#             client,
#             episode_idx,
#             MAX_STEPS_PER_EPISODE,
#             verbose=VERBOSE,
#         )
#         results.append(result)

#     env.close()

#     print_summary(results)


# if __name__ == "__main__":
#     main()

"""Main entry point for the Gemini-controlled FrozenLake agent."""

import os
import sys
import time
from typing import Dict, List

import gymnasium as gym
from dotenv import load_dotenv

from gemini_decision_client import GeminiDecisionClient
from utils import (
    obs_to_row_col,
    prepare_state_for_laya,  # unchanged: it just builds the state dict
    render_map,
    get_action_name,
    get_action_symbol,
    FROZEN_LAKE_MAP,
)

load_dotenv()

INT_TO_ACTION = {0: "LEFT", 1: "DOWN", 2: "RIGHT", 3: "UP"}
NUM_EPISODES = int(os.getenv("NUM_EPISODES", "100"))
MAX_STEPS_PER_EPISODE = int(os.getenv("MAX_STEPS_PER_EPISODE", "100"))
VERBOSE = os.getenv("VERBOSE", "true").lower() == "true"
RENDER_DELAY = float(os.getenv("RENDER_DELAY", "0.5"))
RENDER_MAP = os.getenv("RENDER_MAP", "true").lower() == "true"


def run_episode(
    env: gym.Env,
    client: GeminiDecisionClient,
    episode_idx: int,
    max_steps: int,
    verbose: bool = True,
) -> Dict:
    """Run a single episode of FrozenLake using Gemini Decision 1 for action selection."""
    observation, _ = env.reset()
    total_reward = 0.0
    steps = 0
    success = False
    done = False
    last_action = None
    latencies: List[float] = []

    if verbose:
        print(f"\n{'=' * 50}")
        print(f"Episode {episode_idx + 1}")
        print(f"{'=' * 50}")

    while not done and steps < max_steps:
        state = prepare_state_for_laya(observation)
        state["last_action"] = last_action

        if verbose and RENDER_MAP:
            print(f"\n  State at step {steps + 1}:")
            print(render_map(FROZEN_LAKE_MAP, (state["row"], state["col"])))

        # Retries help with transient errors and rate limits (HTTP 429)
        action, latency = client.get_action_with_retry(state)

        if action is None:
            if verbose:
                print(f"  Step {steps + 1}: Gemini failed to return an action. Ending episode.")
            break
        if latency is not None:
            latencies.append(latency)
        last_action = INT_TO_ACTION[action]

        next_observation, reward, terminated, truncated, _ = env.step(action)
        done = terminated or truncated

        total_reward += reward
        steps += 1

        row, col = obs_to_row_col(observation)
        next_row, next_col = obs_to_row_col(next_observation)

        if verbose:
            action_name = get_action_name(action)
            action_symbol = get_action_symbol(action)
            latency_str = f"{latency:.3f}s" if latency is not None else "n/a"
            print(
                f"  Step {steps:3d}: obs={observation:2d} "
                f"({row},{col}) --[{action_symbol} {action_name}]--> "
                f"obs={next_observation:2d} ({next_row},{next_col}) "
                f"reward={reward:.1f} "
                f"latency={latency_str}"
            )

        if terminated:
            success = reward > 0
            if verbose:
                status = "SUCCESS" if success else "FELL IN HOLE"
                print(f"  Episode ended: {status}")
                if RENDER_MAP:
                    print(render_map(FROZEN_LAKE_MAP, (next_row, next_col)))

        observation = next_observation

        if verbose and RENDER_DELAY > 0:
            time.sleep(RENDER_DELAY)

    if steps >= max_steps and not done:
        if verbose:
            print("  Episode ended: MAX STEPS REACHED")

    return {
        "total_reward": total_reward,
        "steps": steps,
        "success": success,
        "avg_latency": sum(latencies) / len(latencies) if latencies else 0.0,
    }


def print_summary(results: List[Dict]) -> None:
    """Print a summary of all episode results."""
    total_episodes = len(results)
    successes = sum(1 for r in results if r["success"])
    total_reward = sum(r["total_reward"] for r in results)
    total_steps = sum(r["steps"] for r in results)
    latencies = [r["avg_latency"] for r in results if r["avg_latency"] > 0]

    success_rate = (successes / total_episodes * 100) if total_episodes > 0 else 0.0
    avg_reward = total_reward / total_episodes if total_episodes > 0 else 0.0
    avg_length = total_steps / total_episodes if total_episodes > 0 else 0.0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0

    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total episodes:  {total_episodes}")
    print(f"Successes:       {successes}")
    print(f"Success rate:    {success_rate:.1f}%")
    print(f"Average reward:  {avg_reward:.3f}")
    print(f"Average length:  {avg_length:.1f} steps")
    print(f"Avg latency:     {avg_latency:.3f}s per decision")
    print("=" * 50)


def main() -> None:
    """Main entry point."""
    env = gym.make(
        "FrozenLake-v1",
        desc=FROZEN_LAKE_MAP,
        is_slippery=False,
        render_mode="ansi",
    )

    try:
        client = GeminiDecisionClient()
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        print("Please copy .env.example to .env and fill in your values.")
        sys.exit(1)

    print(f"Starting {NUM_EPISODES} episodes of FrozenLake with Gemini Decision 1...")
    print(f"Max steps per episode: {MAX_STEPS_PER_EPISODE}")
    print(f"Model: {client.model}")
    print(f"Endpoint: {client.url}")

    results: List[Dict] = []

    for episode_idx in range(NUM_EPISODES):
        result = run_episode(
            env,
            client,
            episode_idx,
            MAX_STEPS_PER_EPISODE,
            verbose=VERBOSE,
        )
        results.append(result)

    env.close()

    print_summary(results)


if __name__ == "__main__":
    main()