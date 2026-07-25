import math
from typing import Dict, Any


class EntropyAnalyzer:
    """Estimate entropy of text to spot randomized-looking strings."""

    def analyze(self, text: str) -> Dict[str, Any]:
        if not text:
            return {"entropy": 0.0, "score": 0, "is_high": False}

        frequencies = {}
        for ch in text:
            frequencies[ch] = frequencies.get(ch, 0) + 1

        length = len(text)
        entropy = 0.0
        for count in frequencies.values():
            p = count / length
            entropy -= p * math.log2(p)

        score = 0
        is_high = entropy > 3.5
        if is_high:
            score = 10

        return {"entropy": round(entropy, 4), "score": score, "is_high": is_high}
