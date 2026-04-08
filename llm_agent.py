#!/usr/bin/env python3
"""
ARC-AGI-3 LLM Agent
Uses LLM to decide what action to take based on game state
"""

import arc_agi
from arcengine import GameAction
import numpy as np
import matplotlib.pyplot as plt
import os
import json
import time
import requests

# Configuration - set your API key here or use environment
LLM_API_KEY = os.environ.get("OPENAI_API_KEY", "")
LLM_MODEL = "gpt-4o-mini"  # or gpt-4o, claude-3.5-sonnet, etc.

class LLMArcAgent:
    def __init__(self, api_key=None, model="gpt-4o-mini"):
        self.api_key = api_key or LLM_API_KEY
        self.model = model
        
    def call_llm(self, prompt, max_tokens=500):
        """Call LLM API - currently supports OpenAI format"""
        if not self.api_key:
            return None, "No API key"
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"], None
            else:
                return None, f"API error: {response.status_code}"
        except Exception as e:
            return None, str(e)
    
    def analyze_frame(self, frame, action_history):
        """Use LLM to analyze the game state and decide next action"""
        
        # Convert frame to a simple representation
        frame_data = frame.frame[0] if isinstance(frame.frame, list) else frame.frame
        
        # Get basic stats
        unique_vals = np.unique(frame_data)
        stats = {
            "shape": frame_data.shape,
            "unique_values": list(unique_vals),
            "value_counts": {int(v): int(np.sum(frame_data == v)) for v in unique_vals}
        }
        
        # Simple grid visualization - just show a text representation
        # Take a smaller sample for the prompt
        small_grid = frame_data[::4, ::4]  # 16x16 sample
        
        prompt = f"""You are playing an ARC-AGI game called LS20. 

Game state:
- Grid size: {stats['shape']}
- Available actions: {frame.available_actions}
- Levels completed: {frame.levels_completed}/{frame.win_levels}
- Action history: {action_history[-5:] if action_history else 'None'}

Unique values and counts:
{json.dumps(stats['value_counts'], indent=2)}

Current grid (16x16 downsampled, showing each cell's value):
{small_grid.tolist()}

What action should you take? Available actions are:
- ACTION1, ACTION2, ACTION3, ACTION4 (simple actions)

Based on the game state, what do you think the goal is and which action would be best? 
Just respond with the action name (e.g., "ACTION1") and a brief reason."""
        
        return prompt
    
    def decide_action(self, frame, action_history):
        """Decide which action to take"""
        
        if not self.api_key:
            # Fallback to heuristic if no API key
            print("⚠️ No LLM API key - using heuristic")
            return self._heuristic_action(frame, action_history)
        
        prompt = self.analyze_frame(frame, action_history)
        response, error = self.call_llm(prompt)
        
        if error:
            print(f"❌ LLM error: {error}")
            return self._heuristic_action(frame, action_history)
        
        # Parse response to get action
        response = response.upper()
        for action_name in ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]:
            if action_name in response:
                print(f"🧠 LLM chose: {action_name}")
                return GameAction[action_name]
        
        # Default fallback
        return self._heuristic_action(frame, action_history)
    
    def _heuristic_action(self, frame, action_history):
        """Fallback heuristic - try different actions"""
        actions = [GameAction.ACTION1, GameAction.ACTION2, 
                   GameAction.ACTION3, GameAction.ACTION4]
        
        # If we've tried all actions, reset or pick random
        recent = action_history[-4:] if action_history else []
        for a in actions:
            if a.name not in recent:
                return a
        return actions[len(action_history) % 4]


def play_game(game_id="ls20", max_actions=200, use_llm=True):
    """Play a game with the LLM agent"""
    
    print(f"🎮 Starting game: {game_id}")
    print("=" * 50)
    
    # Initialize
    arc = arc_agi.Arcade()
    env = arc.make(game_id)
    
    # Initialize agent
    agent = LLMArcAgent() if use_llm else None
    
    # Reset
    frame = env.reset()
    print(f"📍 Initial: Level {frame.levels_completed + 1}/{frame.win_levels}")
    
    action_history = []
    start_time = time.time()
    
    # Play loop
    for step in range(max_actions):
        # Decide action
        if use_llm and agent:
            action = agent.decide_action(frame, action_history)
        else:
            action = GameAction.ACTION1
        
        # Take action
        frame = env.step(action)
        action_history.append(action.name)
        
        # Progress update
        if step % 20 == 0:
            elapsed = time.time() - start_time
            print(f"  Step {step}: Level {frame.levels_completed + 1}/{frame.win_levels} | "
                  f"Action: {action.name}")
        
        # Check completion
        if frame.levels_completed >= frame.win_levels:
            print(f"\n🎉 WIN! Completed all {frame.win_levels} levels!")
            break
            
        if frame.state.value == "FINISHED":
            print(f"\n✅ Game finished: {frame.levels_completed}/{frame.win_levels}")
            break
    
    # Final score
    print("\n" + "=" * 50)
    print("📊 FINAL SCORECARD:")
    print(arc.get_scorecard())
    
    return arc.get_scorecard()


if __name__ == "__main__":
    import sys
    
    game = sys.argv[1] if len(sys.argv) > 1 else "ls20"
    max_actions = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    
    print(f"Playing {game} with up to {max_actions} actions")
    play_game(game, max_actions, use_llm=False)  # Start with no LLM for testing