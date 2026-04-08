#!/usr/bin/env python3
import numpy as np
import os

frames = []
for f in os.listdir('/root/.openclaw/workspace'):
    if f.startswith('l3_step') and f.endswith('.npy'):
        frames.append((int(f.split('step')[1].split('.')[0]), f))

frames.sort(key=lambda x: x[0])
print(f"Found {len(frames)} frames")

html = '''<!DOCTYPE html>
<html>
<head>
    <title>L3 Solution - Step by Step</title>
    <style>
        body { background: #000; color: #fff; font-family: monospace; padding: 20px; }
        h1 { color: #00d4ff; text-align: center; }
        h2 { color: #ff6b35; text-align: center; margin: 10px; }
        .grid { display: inline-grid; grid-template-columns: repeat(64, 8px); background: #000; }
        .c { width: 8px; height: 8px; }
    </style>
</head>
<body>
    <h1>L3 Solution - Step by Step</h1>
'''

for step_num, fname in frames:
    grid = np.load(f'/root/.openclaw/workspace/{fname}')
    action_names = {0:'Start L3',1:'UP 1',2:'UP 2',3:'UP 3',4:'UP 4',5:'UP 5',6:'UP 6',7:'UP 7',8:'UP 8',9:'UP 9',10:'UP 10',11:'UP 11',12:'UP 12',13:'UP 13',14:'UP 14',15:'UP 15',16:'LEFT',17:'DOWN 1',18:'DOWN 2',19:'RIGHT',20:'LEFT 2'}
    title = action_names.get(step_num, f'Step {step_num}')
    
    html += f'<h2>{title}</h2><div class="grid">'
    for y in range(64):
        for x in range(64):
            v = grid[y,x]
            if v == 12: color = '#ff6b35'
            elif v == 1: color = '#ffffff'
            elif v == 0: color = '#ffd93d'
            elif v == 11: color = '#1e93ff'
            else: color = '#111111'
            html += f'<div class="c" style="background:{color}"></div>'
    html += '</div>'

html += '</body></html>'

with open('/root/.openclaw/workspace/l3_solution.html', 'w') as f:
    f.write(html)

print("Done!")
