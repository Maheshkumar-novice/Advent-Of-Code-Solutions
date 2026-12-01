import sys
from collections import Counter
from math import prod

# uv run part-2.py sample.txt  -> the example
# uv run part-2.py             -> your input
path = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
with open(path) as f:
    print(prod(map(lambda x: x[0], sorted(Counter(map(int, f.read().splitlines())).items(), reverse=False, key=lambda x: x[1])[:3])))
