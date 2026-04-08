#!/usr/bin/env python3
"""
ARC-AGI-3 Smart Heuristic Agent
Uses basic game analysis and learning to decide actions
"""

import arc_agi
from arcengine import GameAction
import numpy as np
from collections import defaultdict
import time

class SmartHeuristicAgent:
    def __init__(self):
        self.action_effects = defaultdict(list)  # Track what each action does
        self.successful_actions = {}  # Actions that helped complete levels
        self.seen_states = {}  # Remember states and what worked
        
    def get_frame_hash(self, frame):
        """Create a simple hash of the game state"""
        frame_data = frame.frame[0] if isinstance(frame.frame, list) else frame.frame
        # Simple hash - just use some statistics
        return tuple(sorted([
            int(np.sum(frame_data == v)) for v in np.unique(frame_data)
        ]))
    
    def analyze_grid(self, frame):
        """Analyze the grid and extract features"""
        frame_data = frame.frame[0] if isinstance(frame.frame, list) else frame.frame
        
        features = {
            "unique_values": list(np.unique(frame_data)),
            "shape": frame_data.shape,
            "color_counts": {int(v): int(np.sum(frame_data == v)) for v in np.unique(frame_data)},
            "non_zero_cells": int(np.sum(frame_data != 0)),
            "max_val": int(np.max(frame_data)),
            "min_val": int(np.min(frame_data)),
        }
        
        # Find connected components (simple)
        # Look for largest value
        max_val = features['max_val']
        if max_val > 0:
            positions = np.where(frame_data == max_val)
            features['max_val_positions'] = list(zip(positions[0][:5], positions[1][:5]))
        
        return features
    
    def decide_action(self, frame, action_history, level_completed):
        """Decide action based on analysis"""
        
        # Analyze current state
        current_hash = self.get_frame_hash(frame)
        features = self.analyze_grid(frame)
        
        # Track if we completed a level
        if level_completed:
            # Record what action led to success
            if action_history:
                last_action = action_history[-1]
                self.successful_actions[last_action] = \
                    self.successful_actions.get(last_action, 0) + 1
                print(f"  ✅ Level completed! Last action: {last_action}")
        
        # If we've seen this exact state before, try something different
        if current_hash in self.seen_states:
            seen_actions = self.seen_states[current_hash]
            # Try an action we haven't tried for this state
            all_actions = ["ACTION1", "ACTION2", "ACTION3", "ACTION4"]
            for a in all_actions:
                if a not in seen_actions:
                    self.seen_states[current_hash].add(a)
                    return GameAction[a]
            # If we've tried all, pick random
            return GameAction[all_actions[len(action_history) % 4]]
        
        # First time seeing this state
        self.seen_states[current_hash] = set()
        
        # Simple heuristic: try to understand what changes things
        # Try different actions and see what happens
        if len(action_history) < 4:
            # Try each action at least once
            actions = [GameAction.ACTION1, GameAction.ACTION2, 
                      GameAction.ACTION3, GameAction.ACTION4]
            return actions[len(action_history) % 4]
        
        # After trying all once, try to learn
        # Basic strategy: if we're stuck, try ACTION1 more (common in simple games)
        # or reset
        return GameAction.ACTION1


def play_and_analyze(game_id="ls20", max_actions=300):
    """Play and show what's happening"""
    
    print(f"🎮 Starting game: {game_id}")
    print("=" * 60)
    
    arc = arc_agi.Arcade()
    env = arc.make(game_id)
    
    agent = SmartHeuristicAgent()
    
    frame = env.reset()
    print(f"📍 Initial: Level {frame.levels_completed + 1}/{frame.win_levels}")
    
    # Show initial state
    features = agent.analyze_grid(frame)
    print(f"📊 Initial features: {features['unique_values']}, "
          f"non-zero cells: {features['non_zero_cells']}")
    
    action_history = []
    start_time = time.time()
    prev_level = 0
    
    for step in range(max_actions):
        # Decide action
        level_just_completed = frame.levels_completed > prev_level
        prev_level = frame.levels_completed
        
        action = agent.decide_action(frame, action_history, level_just_completed)
        
        # Take action
        frame = env.step(action)
        action_history.append(action.name)
        
        # Show progress
        if step % 30 == 0 or level_just_completed:
            elapsed = time.time() - start_time
            features = agent.analyze_grid(frame)
            print(f"  Step {step:3d}: L{frame.levels_completed + 1}/{frame.win_levels} | "
                  f"{action.name} | unique={features['unique_values']}")
        
        # Check completion
        if frame.levels_completed >= frame.win_levels:
            print(f"\n🎉 COMPLETED ALL LEVELS!")
            break
            
        if frame.state.value == "FINISHED":
            print(f"\n✅ Game finished")
            break
    
    # Results
    print("\n" + "=" * 60)
    print("📊 FINAL RESULT:")
    scorecard = arc.get_scorecard()
    env_result = scorecard['environments'][0]
    print(f"  Levels completed: {env_result['levels_completed']}/{env_result['level_count']}")
    print(f"  Total actions: {env_result['actions']}")
    print(f"  Score: {env_result['score']:.4f}")
    
    return scorecard


if __name__ == "__main__":
    import sys
    game = sys.argv[1] if len(sys.argv) > 1 else "ls20"
    play_and_analyze(game, max_actions=300)