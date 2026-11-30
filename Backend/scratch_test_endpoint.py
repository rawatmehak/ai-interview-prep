"""
End-to-end test for POST /api/interview/generate.

Uses FastAPI TestClient — no running server needed.
Gemini will fail (no network in this environment) and fall back to
curated questions, which is exactly the behaviour we want to verify.
"""
import sys, json
sys.path.insert(0, ".")

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

PAYLOAD = {
    "interview_type": "Python AI/ML",
    "difficulty": "Medium",
    "number_of_questions": 5
}

print("=" * 60)
print("POST /api/interview/generate")
print("Payload:", json.dumps(PAYLOAD, indent=2))
print("=" * 60)

response = client.post("/api/interview/generate", json=PAYLOAD)

print(f"\nStatus code : {response.status_code}")
print(f"Content-Type: {response.headers.get('content-type')}")

body = response.json()
print("\nResponse body:")
print(json.dumps(body, indent=2))

# --- Assertions ---
errors = []

if response.status_code != 200:
    errors.append(f"Expected 200, got {response.status_code}")

if body.get("interview_type") != PAYLOAD["interview_type"]:
    errors.append(f"interview_type mismatch: {body.get('interview_type')!r}")

if body.get("difficulty") != PAYLOAD["difficulty"]:
    errors.append(f"difficulty mismatch: {body.get('difficulty')!r}")

questions = body.get("questions")
if not isinstance(questions, list):
    errors.append(f"'questions' must be a list, got {type(questions).__name__}")
elif len(questions) != PAYLOAD["number_of_questions"]:
    errors.append(f"Expected {PAYLOAD['number_of_questions']} questions, got {len(questions)}")
elif not all(isinstance(q, str) and len(q) > 5 for q in questions):
    errors.append("Not all questions are non-empty strings")

print("\n" + "=" * 60)
if errors:
    print("FAILED:")
    for e in errors:
        print(f"  ✗ {e}")
    sys.exit(1)
else:
    print("ALL CHECKS PASSED ✓")
    print(f"  ✓ Status 200")
    print(f"  ✓ interview_type = {body['interview_type']!r}")
    print(f"  ✓ difficulty     = {body['difficulty']!r}")
    print(f"  ✓ questions is list[str] with {len(questions)} items")
print("=" * 60)
