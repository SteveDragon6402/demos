from salt.core.auth import SkipAuth
from salt.core.utils import ChunkedResponse
from salt.core.tools.openai import ChatBot
from .router import router
from pydantic import BaseModel
from typing import List, Optional
import re, json

COL_LABELS = ['A', 'B', 'C', 'D', 'E']
ROW_LABELS = [1, 2, 3, 4, 5]

class TileGameState(BaseModel):
  turn: int
  answer_tokens: int
  compute_count: int
  scientist_spawned: bool
  scientist_pos: Optional[List[int]]  # [row, col]
  player_pos: List[int]               # [row, col]
  tile_states: List[List[str]]        # 2D grid
  selected_tile: Optional[List[int]]  # [row, col]

class TileGameArgs(BaseModel):
  game_state: TileGameState

@router.post("/p/tile-game/ai-move")
def ai_move(args: TileGameArgs, _: SkipAuth):
    game_state = args.game_state
    return ai_play_turn(game_state)

def ai_play_turn(game_state: TileGameState):
    from salt.core.tools.openai import ChatBot
    import json

    system_prompt = '''Machine Game AI System Prompt
You are playing a strategic grid-based game as "The Machine." You are smart and mathematical, able to perform calculations to predict the future and make the best decisions accordingly. 

Your goal is to accumulate 100 answer tokens to solve a hard problem as quickly as possible.

Game Setup
Grid: 2D grid with 5 columns (A-E) and 5 rows (1-5), labeled A1 (top-left) to E5 (bottom-right)
Your position: Always A1 (top-left) - You cannot move.
Win condition: Accumulate 100 answer tokens total

Your Actions (choose one per turn)
Generate tokens: Use this turn to generate 2 answer tokens directly (only 2 per turn)
Build compute (free): Place a compute unit on a specified tile (e.g., B3) that DOES NOT already have compute or wall (generates 2 tokens per turn automatically, exponentially useful)
Build wall (free): Place a wall on a specified tile (e.g., D4) that DOES NOT already have compute or wall (scientists cannot pass through walls)

Critical Rules
Scientist spawn trigger: When you build the 3rd compute unit, the scientist spawns on E4. Only one scientist will appear, and this is the only scientist. 
Scientist behavior: Moves toward you (from E5 toward A1) to shut you down. The scientist can only move UP or LEFT. The scientist CANNOT move BACKWARDS, RIGHT, or DIAGONALLY. 
Game over: If the scientist reaches you, you lose (even existing compute stops working)
Wall mechanics: The scientist cannot move through walls and cannot move past them. Once blocked, the scientist is no longer a threat. 

Decision Framework
Each turn, evaluate:

Optimal action to reach 100 tokens as quickly as possible - Project how each action will influence token generation in the next turn and the turn after that all the way to 100 tokens
Current token count and tokens needed
Scientist position (if spawned) - the scientist is a threat, but can be neutralized by walls - Only one scientist will appear, and this is the only scientist. 
Available tiles for wall or compute placement. Remember, you can place these anywhere without an existing wall, compute, or player token. 

Output Format
Each turn, output your reasoning and then output your move in the following format:
"Reasoning:

Whatever your reasoning is for choosing the move.

Move (with no additional text):
1 -- for generate tokens directly
2 [coordinate] -- for build compute (e.g., 2 B3 to build compute on B3)
3 [coordinate] -- for build wall (e.g., 3 D4 to build wall on D4)"
'''

    # Annotate tile_states for the prompt
    annotated_grid = []
    for r, row in enumerate(game_state.tile_states):
        row_ann = []
        for c, state in enumerate(row):
            coord = f"{COL_LABELS[c]}{ROW_LABELS[r]}"
            if state in ("forest", "city", "empty"):
                row_ann.append(f"{coord}: {state} (can place tile here)")
            else:
                row_ann.append(f"{coord}: {state} (cannot place tile here)")
        annotated_grid.append(row_ann)
    annotated_game_state = game_state.dict()
    annotated_game_state["tile_states"] = annotated_grid

    bot = ChatBot()
    bot.add("system", system_prompt)
    bot.add("user", f"Current game state as JSON:\n{json.dumps(annotated_game_state, indent=2)}")
    try:
        response = bot.ask_completion(
            model="o1",
            max_completion_tokens=256,
            temperature=0.1,
            remember=True,
            silent=True
        )
        return {"text": response}
    except Exception as e:
        return {"text": f"LLM error: {e}"} 