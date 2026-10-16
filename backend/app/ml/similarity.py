"""
Semantic similarity utilities for resume-job matching.

This module is responsible for:
- computing cosine similarity between embedding vectors
"""

import math

# Compute cosine similarity between two vectors.
def cosine_similarity(a: list[float], b: list[float]) -> float:

    if not a or not b:
        return 0.0
    if len(a) != len(b):
        return 0.0
    dot = 0.0
    na = 0.0
    nb = 0.0
    for x, y in zip(a, b):
        dot += x * y
        na += x * x
        nb += y * y
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return float(dot / (math.sqrt(na) * math.sqrt(nb)))
