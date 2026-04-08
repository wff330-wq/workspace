#!/bin/bash
cd /root/.openclaw/workspace
echo '<html><body><h1>L3 Steps</h1>' > l3_solution.html
for f in $(ls -1 l3_step*.npy | sort -t_ -k2 -n); do
    step=$(echo $f | sed 's/l3_step//g;s/.npy//g')
    echo "<h2>Step $step</h2>" >> l3_solution.html
    python3 -c "
import numpy as np
grid = np.load('$f')
print('<div>')" >> l3_solution.html
    echo "<p>Block at: $(python3 -c "import numpy as np; g=np.load('$f'); print(np.where(g==12))")</p>" >> l3_solution.html
done
echo '</body></html>' >> l3_solution.html
