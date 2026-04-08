#!/usr/bin/env python3
"""Test ARC-AGI-3 with a simple random agent"""

import arc_agi
from arcengine import GameAction
import random

# Create arcade instance
arc = arc_agi.Arcade()

# Try to play ls20 (the example game)
print("🎮 Starting ls20 game...")

env = arc.make("ls20")
print("✅ Game loaded!")

# Reset to start
frame = env.reset()
print(f"🎯 Initial state: levels={frame.levels_completed}/{frame.win_levels}, state={frame.state}")

# Take some random actions
print("\n🎯 Taking 50 random actions...")
actions = [GameAction.ACTION1, GameAction.ACTION2, GameAction.ACTION3, GameAction.ACTION4]

total_reward = 0
for i in range(50):
    action = random.choice(actions)
    frame = env.step(action)
    total_reward += 1
    
    if frame.state == "FINISHED" or frame.levels_completed >= frame.win_levels:
        print(f"  Step {i+1}: WIN! levels={frame.levels_completed}/{frame.win_levels}")
        break
    
    if i % 10 == 0:
        print(f"  Step {i+1}: levels={frame.levels_completed}/{frame.win_levels}")

print(f"\n🎯 Final: levels completed = {frame.levels_completed}/{frame.win_levels}")

# Get score
print("\n📊 Scorecard:")
scorecard = arc.get_scorecard()
print(scorecard)