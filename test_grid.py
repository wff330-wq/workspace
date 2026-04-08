#!/usr/bin/env python3
import arc_agi
from arcengine import GameAction
import numpy as np

arc = arc_agi.Arcade()
env = arc.make('ls20')
frame = env.reset()

# L1
actions = [3,3,3,3,1,1,1,1,4,4,4,1,1,1]
for a in actions:
    frame = env.step(GameAction(a))

print("After L1: Block at", np.where(frame.frame[0]==12))

# L2 first 10 steps
seq = [4,1,1,1,1,1,1,4,4,4]
for a in seq:
    frame = env.step(GameAction(a))
    p = np.where(frame.frame[0]==12)
    print(f"Step: pos=({p[0][0]},{p[1][0]})")

grid = frame.frame[0]
print("Cross at:", np.where(grid==1))
print("Yellow at:", np.where(grid==0))
print("Blue at:", np.where(grid==11))
print("Value 9 at:", np.where(grid==9))

# Save simple HTML test
html = '<html><body><h1>Test</h1><p>Block at ' + str(np.where(grid==12)) + '</p></body></html>'
with open('/root/.openclaw/workspace/test.html', 'w') as f:
    f.write(html)
print("Saved test.html")