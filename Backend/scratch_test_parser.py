"""
Standalone test of the _parse_gemini_response logic.
Copies the function inline — no venv imports needed.
Run with any Python 3.10+.
"""
import re

PREFIX = re.compile(
    r"""
    ^                        # start of string
    \**                      # optional markdown bold opening (**)
    (?:
        Q?\d+               # optional Q then digits  ->  1, 10, Q1, Q10
        [\.\)\:\-\s]+       # separator: . ) : - or whitespace
    |
        [-\*\•\–]\s+        # bullet: - * - followed by space
    )?
    \**                      # optional markdown bold closing (**)
    \s*                      # any remaining whitespace
    """,
    re.VERBOSE,
)

def _parse_gemini_response(raw: str, number_of_questions: int) -> list:
    questions = []
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
        cleaned = PREFIX.sub("", line).strip()
        if len(cleaned) < 15 or cleaned.endswith(":"):
            continue
        questions.append(cleaned)
        if len(questions) == number_of_questions:
            break
    return questions

CASES = {
    "Numbered with dot": "1. What is a hash map?\n2. Explain Big-O notation.\n3. What is recursion?",
    "Numbered with paren": "1) What is a hash map?\n2) Explain Big-O notation.\n3) What is recursion?",
    "Q-label colon": "Q1: What is a hash map?\nQ2: Explain Big-O notation.\nQ3: What is recursion?",
    "Bullet dash": "- What is a hash map?\n- Explain Big-O notation.\n- What is recursion?",
    "Bullet asterisk": "* What is a hash map?\n* Explain Big-O notation.\n* What is recursion?",
    "Markdown bold prefix": "**1. What is a hash map?**\n**2. Explain Big-O notation.**\n**3. What is recursion?**",
    "Plain lines (no prefix)": "What is a hash map?\nExplain Big-O notation.\nWhat is recursion?",
    "Mixed noise lines": "Here are your questions:\n\n1. What is a hash map?\n2. Explain Big-O notation.\n3. What is recursion and when should you avoid it?\n\nGood luck!",
}

print("=" * 60)
all_passed = True
for name, raw in CASES.items():
    result = _parse_gemini_response(raw, 3)
    ok = len(result) == 3 and all(isinstance(q, str) and len(q) > 5 for q in result)
    status = "PASS" if ok else "FAIL"
    if not ok:
        all_passed = False
    print(f"[{status}] {name}")
    for q in result:
        print(f"       -> {repr(q)}")
    print()

print("=" * 60)
print("All tests passed!" if all_passed else "SOME TESTS FAILED.")
