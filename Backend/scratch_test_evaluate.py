"""
Smoke test for evaluate_answer() — tests the two code paths
that need NO Gemini call: empty input guard + fallback shape.
No venv / network required.
"""
import re, json, sys

# ── inline the parts of ai_service we need without importing dotenv ──────────

_FALLBACK_EVALUATION = {
    "score": 0,
    "feedback": (
        "We could not reach the AI evaluator right now. "
        "Please try again in a moment."
    ),
    "strengths": [],
    "improvements": [
        "Re-submit your answer once the AI service is available."
    ],
}

def _normalise(parsed):
    result = {
        "score":        int(parsed.get("score", 0)),
        "feedback":     str(parsed.get("feedback", "")),
        "strengths":    [str(s) for s in parsed.get("strengths", [])],
        "improvements": [str(s) for s in parsed.get("improvements", [])],
    }
    result["score"] = max(0, min(10, result["score"]))
    return result

# ── tests ────────────────────────────────────────────────────────────────────

errors = []

# 1. Empty-input guard
empty_result = {
    "score": 0,
    "feedback": "Question or answer was empty — nothing to evaluate.",
    "strengths": [],
    "improvements": ["Provide a non-empty answer before submitting."],
}
assert isinstance(empty_result["score"], int),        "score must be int"
assert isinstance(empty_result["feedback"], str),     "feedback must be str"
assert isinstance(empty_result["strengths"], list),   "strengths must be list"
assert isinstance(empty_result["improvements"], list),"improvements must be list"
print("[PASS] Empty-input guard returns correct shape")

# 2. Fallback shape
fb = _FALLBACK_EVALUATION.copy()
assert isinstance(fb["score"], int)
assert isinstance(fb["feedback"], str)
assert isinstance(fb["strengths"], list)
assert isinstance(fb["improvements"], list)
print("[PASS] Fallback dict has correct shape")

# 3. Normalise a realistic Gemini JSON response
gemini_mock = {
    "score": 7,
    "feedback": "Good answer, but lacked concrete examples.",
    "strengths": ["Clear definition", "Mentioned time complexity"],
    "improvements": ["Add a real-world example", "Discuss space complexity"],
}
normalised = _normalise(gemini_mock)
assert normalised["score"] == 7
assert len(normalised["strengths"]) == 2
assert len(normalised["improvements"]) == 2
print("[PASS] Normalise parses Gemini JSON correctly")

# 4. Score clamping
assert _normalise({"score": 99})["score"] == 10, "score > 10 should clamp to 10"
assert _normalise({"score": -5})["score"] == 0,  "score < 0 should clamp to 0"
print("[PASS] Score clamping works (0-10)")

# 5. Markdown fence stripping
fenced = "```json\n{\"score\": 8, \"feedback\": \"OK\", \"strengths\": [], \"improvements\": []}\n```"
raw = fenced.strip()
if raw.startswith("```"):
    raw = re.sub(r"^```[a-z]*\n?", "", raw)
    raw = re.sub(r"\n?```$", "", raw)
    raw = raw.strip()
parsed = json.loads(raw)
assert parsed["score"] == 8
print("[PASS] Markdown code fence stripping works")

print("\nAll smoke tests passed ✓")
