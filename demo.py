"""Stem a vocabulary and show what the stems save a search index."""
import random

from porter import stem

words = [
    "connection", "connections", "connected", "connecting", "connective",
    "analysis", "analyses", "analysing", "analysed", "analytical",
    "optimization", "optimizing", "optimized", "optimal", "optimizer",
    "generation", "generating", "generated", "generative",
    "running", "runner", "runs", "easily", "happiness", "relational",
]
stems = {word: stem(word) for word in words}
print(f"  {'word':<14} {'stem':<12}")
for word in words:
    print(f"  {word:<14} {stems[word]:<12}")

groups = {}
for word, root in stems.items():
    groups.setdefault(root, []).append(word)
merged = sum(len(group) - 1 for group in groups.values() if len(group) > 1)
print()
print(f"  {len(words)} words collapse to {len(groups)} stems, so {merged} index entries would be saved")
for root, group in sorted(groups.items()):
    if len(group) > 1:
        print(f"    {root:<12} <- {', '.join(group)}")

rng = random.Random(0)
vocabulary = [f"token{index}" for index in range(5000)] + words * 200
rng.shuffle(vocabulary)
import time
start = time.perf_counter()
stemmed = [stem(word) for word in vocabulary]
seconds = time.perf_counter() - start
print()
print(f"  stemmed {len(vocabulary)} tokens in {seconds:.3f} s ({len(vocabulary) / seconds:.0f} per second)")
print(f"  distinct stems {len(set(stemmed))} against {len(set(vocabulary))} distinct tokens")
