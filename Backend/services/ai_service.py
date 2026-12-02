import json
import os
import re
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client: genai.Client | None = None


def _get_gemini_client() -> genai.Client:
    """Create the Gemini client on demand so missing credentials don't break API startup."""
    global client
    if client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=30000),
        )
    return client

# Single place to update the model name when Google deprecates a version
GEMINI_MODEL = "gemini-3.5-flash-lite"

# ---------------------------------------------------------------------------
# Fallback question bank — keyed by interview type and difficulty.
# Used when Gemini is unavailable (e.g. 503 UNAVAILABLE).
# ---------------------------------------------------------------------------
FALLBACK_QUESTIONS = {
    "technical": {
        "easy": [
            "What is a variable, and how is it used in a program?",
            "Explain the difference between a stack and a queue.",
            "What is a loop, and when would you use one?",
            "What does Big-O notation describe?",
            "What is a function, and why do programs use functions?",
            "What is the difference between a process and a thread?",
            "What is a database table?",
            "What is an API, in simple terms?",
            "What does recursion mean in programming?",
            "What is the purpose of an if-else statement?",
        ],
        "medium": [
            "Compare a stack and a queue, and give a practical use case for each.",
            "How would you choose a data structure for fast lookups in a growing collection?",
            "A database query is slow on a large table; how would you investigate it?",
            "Compare processes and threads for a task that performs many network requests.",
            "How would you handle invalid input in an API endpoint?",
            "When might a hash map be a better choice than a list for a lookup task?",
            "How would you find and fix a performance bottleneck in an existing function?",
            "Compare TCP and UDP for a live video application.",
            "How would you structure a small service to keep its business logic testable?",
            "A concurrent task occasionally reads stale data; how would you diagnose it?",
        ],
        "hard": [
            "How would you design a thread-safe cache with bounded memory and predictable eviction?",
            "An API is slow under burst traffic; how would you profile and optimize its full request path?",
            "Compare lock-based and lock-free approaches for a highly contended data structure.",
            "How would you find and resolve a deadlock that occurs only under production load?",
            "Design a distributed job-processing system that handles retries without duplicate side effects.",
            "How would you optimize a graph algorithm when both memory and runtime are constrained?",
            "A service has rising tail latency despite stable average latency; how would you investigate?",
            "How would you make a database migration safe for a large, continuously used table?",
            "Compare consistency, availability, and partition tolerance for a distributed storage design.",
            "How would you diagnose a memory leak in a long-running, concurrent service?",
        ],
    },
    "behavioral": {
        "easy": [
            "Tell me about yourself and the kind of work you enjoy.",
            "What is one strength you bring to a team?",
            "What is one skill you are currently trying to improve?",
            "Describe a goal you set and how you worked toward it.",
            "How do you stay organized when you have several tasks?",
            "What motivates you to do your best work?",
            "How do you prefer to receive feedback?",
            "Describe a time you helped a teammate.",
            "How do you adapt when plans change?",
            "What does good communication mean to you?",
        ],
        "medium": [
            "Tell me about a time you resolved a conflict with a teammate.",
            "Describe a project where you had to meet a tight deadline.",
            "Give an example of a mistake you made and what you learned from it.",
            "How do you prioritize tasks when multiple deadlines compete?",
            "Tell me about a time you took initiative without being asked.",
            "Describe a situation where you adapted to a significant change.",
            "How did you respond to critical feedback and apply it?",
            "Tell me about a time you influenced a decision without authority.",
            "Describe a goal you achieved despite a setback.",
            "How have you helped a remote team collaborate effectively?",
        ],
        "hard": [
            "Two teammates disagree on a high-impact decision and the deadline is near; how would you help resolve it?",
            "Describe a time you had to deliver difficult feedback to someone more senior than you.",
            "A project is likely to miss its deadline, but stakeholders have not been told; what would you do?",
            "Tell me about a decision you made with incomplete information and significant consequences.",
            "How would you respond if a manager asked you to conceal a risk from a customer?",
            "Describe a time you changed your position after new evidence challenged your assumptions.",
            "A strong performer is harming team trust; how would you address the situation?",
            "Tell me about a conflict between team goals and an individual commitment you had made.",
            "How would you rebuild credibility after a decision you owned caused a serious setback?",
            "Describe how you would balance competing stakeholder needs during a major organizational change.",
        ],
    },
    "machine learning": {
        "easy": [
            "What is supervised learning, and how does it use labeled examples?",
            "What is the difference between a feature and a label in a dataset?",
            "What is NumPy commonly used for when working with machine learning data?",
            "How can pandas help you inspect missing values in a small dataset?",
            "What is a training set, and what is it used for?",
            "What does a scikit-learn classifier do?",
            "What does overfitting mean in basic terms?",
            "What is a neural network, in simple terms?",
            "What kind of data might you give to a CNN?",
            "What does a model's accuracy measure?",
            "What is the difference between classification and regression?",
            "Why should test data stay separate when evaluating a machine-learning model?",
            "What is a pandas DataFrame, and how does it organize data?",
            "What is a layer in a CNN?",
            "What does it mean when a model makes a prediction?",
        ],
        "medium": [
            "Compare supervised and unsupervised learning for a dataset of customer records.",
            "How would you use pandas to inspect and handle missing values before training?",
            "How would you build a scikit-learn pipeline for numerical and categorical preprocessing?",
            "How would you choose between precision and recall for a fraud-detection model?",
            "Describe a feature-engineering approach for date fields and how you would validate it.",
            "How would you split training and test data to avoid data leakage?",
            "Compare L1 and L2 regularization for a model with many input features.",
            "How can validation results help you diagnose overfitting?",
            "How would you tune the learning rate if gradient descent is converging too slowly?",
            "Which evaluation metric would you use for an imbalanced classification problem, and why?",
            "How would you combine one-hot encoding and scaling in a preprocessing pipeline?",
            "How would you use a validation set to compare two model configurations?",
            "Compare batch and stochastic gradient descent for a moderately sized dataset.",
            "A model has high precision but low recall; what changes would you investigate?",
            "How would you compare a CNN with a tree-based model for an image-classification task?",
        ],
        "hard": [
            "A model performs well offline but degrades for a new population; how would you diagnose drift and design monitoring?",
            "How would you optimize a deep-learning model for strict inference-latency and memory limits?",
            "Design an end-to-end machine-learning system that keeps training and serving features consistent.",
            "A CNN overfits on a small dataset; how would you compare augmentation, regularization, and transfer learning?",
            "How would you choose a decision threshold when false positives and false negatives have different costs?",
            "A time-based prediction task may have target leakage; how would you redesign validation and feature generation?",
            "Training is unstable across runs; how would you investigate gradients, initialization, and optimizer settings?",
            "When would you use feature extraction versus fine-tuning a pretrained transformer under limited compute?",
            "How would you distinguish data drift from concept drift and decide when to retrain a model?",
            "Design an experiment to determine whether a model relies on a spurious feature before deployment.",
            "A deployed model's performance drifts over time; how would you identify the cause and set retraining criteria?",
            "Design a low-latency machine-learning serving path that keeps online features consistent with training.",
            "How would you evaluate accuracy and latency trade-offs when quantizing a model under a strict memory budget?",
            "How would you validate a time-series model with rolling windows while preventing leakage?",
            "An online feature store disagrees with offline training data; how would you detect and fix the resulting model skew?",
        ],
    },
    "system design": {
        "easy": [
            "What is the difference between horizontal and vertical scaling?",
            "What is a load balancer, and what problem does it solve?",
            "What is caching, and when can it help an application?",
            "What is a database index used for?",
            "What does high availability mean for a service?",
            "What is a CDN, and what kind of content does it serve?",
            "What is the difference between SQL and NoSQL databases?",
            "What does eventual consistency mean?",
            "What is a rate limiter used to control?",
            "What is sharding in a database?",
        ],
        "medium": [
            "How would you design a URL-shortening service for a small product?",
            "How would you design a rate limiter for an API used by several clients?",
            "Design a notification service that supports email and push delivery.",
            "How would you choose between SQL and NoSQL for an order-management service?",
            "How would you cache frequently requested product data and keep it reasonably fresh?",
            "Design a file-upload service that stores metadata and object content.",
            "How would you scale a read-heavy service as traffic grows?",
            "What components would you use for a basic event-booking system?",
            "How would you add retries to a message-processing service without losing messages?",
            "How would you monitor the availability and latency of a web service?",
        ],
        "hard": [
            "Design a globally available URL-shortening service with high write volume and custom aliases.",
            "Design a notification platform that handles retries, deduplication, user preferences, and delivery spikes.",
            "A distributed service has stale reads during regional failures; how would you reason about consistency and recovery?",
            "Design a multi-tenant rate limiter that remains fair under burst traffic across regions.",
            "How would you migrate a large database to a new schema with no planned downtime?",
            "Design an event-ingestion system that handles ordering, replay, and backpressure at high throughput.",
            "How would you isolate noisy tenants while preserving utilization in a shared service?",
            "A cache reduces average latency but causes stale data and load spikes on expiry; how would you redesign it?",
            "Design a resilient storage service with replication, failover, and a clear recovery-point objective.",
            "How would you identify and resolve a scaling bottleneck that appears only during regional traffic peaks?",
        ],
    },
}

# Default fallback when interview_type doesn't match any key above
_DEFAULT_FALLBACK = [
    "Tell me about yourself and your background.",
    "What are your greatest professional strengths?",
    "Where do you see yourself in five years?",
    "Why do you want this role?",
    "Describe a challenging problem you solved recently.",
    "How do you keep your technical skills up to date?",
    "What motivates you at work?",
    "Describe your ideal work environment.",
    "How do you handle ambiguity in a project?",
    "Do you have any questions for us?",
]


def _normalize_interview_type(interview_type: str) -> str:
    key = re.sub(r"\s+", " ", interview_type.casefold()).strip()
    if (
        re.search(r"\bai\s*/\s*ml\b|\bai\s*&\s*ml\b|\bai\s+and\s+ml\b|\bml\b", key)
        or "machine learning" in key
        or "artificial intelligence" in key
    ):
        return "machine learning"
    if re.search(r"\bhr\b|human resources|behavioral|behavioural", key):
        return "behavioral"
    if "technical" in key or "coding" in key:
        return "technical"
    return key


_DIFFICULTY_INSTRUCTIONS = {
    "easy": (
        "Use beginner-level questions about basic definitions and fundamental concepts. "
        "Prefer simple examples and one-step reasoning; do not require advanced knowledge."
    ),
    "medium": (
        "Use application-based questions, comparisons, and practical scenarios. "
        "Require moderate technical reasoning and ask candidates to explain their choices."
    ),
    "hard": (
        "Use advanced questions requiring deep technical understanding and multi-step reasoning. "
        "Include complex scenarios, optimization or troubleshooting, and system-design-style "
        "trade-offs where appropriate to the selected interview type. Avoid simple definition-only questions."
    ),
}


def _normalize_difficulty(difficulty: str) -> str:
    key = re.sub(r"\s+", " ", difficulty.casefold()).strip()
    return key if key in _DIFFICULTY_INSTRUCTIONS else "medium"


def _get_fallback(
    interview_type: str,
    difficulty: str,
    number_of_questions: int,
) -> list[str]:
    """Return fallback questions matched to the requested type and difficulty."""
    type_key = _normalize_interview_type(interview_type)
    difficulty_key = _normalize_difficulty(difficulty)
    type_questions = FALLBACK_QUESTIONS.get(type_key)
    pool = (
        type_questions.get(difficulty_key, type_questions["medium"])
        if type_questions
        else _DEFAULT_FALLBACK
    )
    # Cycle through the pool if more questions are requested than available
    result = []
    while len(result) < number_of_questions:
        result.extend(pool)
    return result[:number_of_questions]


def _parse_gemini_response(raw: str, number_of_questions: int) -> list[str]:
    """
    Turn Gemini's raw text response into a clean list of question strings.

    Handles all common formats Gemini might return:
      - "1. Question"   "1) Question"   "Q1. Question"   "Q1: Question"
      - "- Question"    "* Question"    "• Question"
      - "**Question**"  (markdown bold)
      - Plain lines with no prefix at all
    """
    # Regex: strip any leading numbering / bullet / label / markdown bold
    PREFIX = re.compile(
        r"""
        ^                        # start of string
        \**                      # optional markdown bold opening (**)
        (?:
            Q?\d+               # optional Q then digits  →  1, 10, Q1, Q10
            [\.\)\:\-\s]+       # separator: . ) : - or whitespace
        |
            [-\*\•\–]\s+        # bullet: - * • –  followed by space
        )?
        \**                      # optional markdown bold closing (**)
        \s*                      # any remaining whitespace
        """,
        re.VERBOSE,
    )

    questions: list[str] = []

    for line in raw.splitlines():
        line = line.strip()

        # Skip blank lines and pure section headers (no "?" and very short)
        if not line:
            continue

        # Strip markdown bold anywhere in the line  (**text** → text)
        line = re.sub(r"\*\*(.+?)\*\*", r"\1", line)

        # Remove leading prefix (number, bullet, label)
        cleaned = PREFIX.sub("", line).strip()

        # Skip obvious preamble / header lines:
        #   - too short  (< 15 chars)
        #   - ends with a colon  ("Here are your questions:")
        if len(cleaned) < 15 or cleaned.endswith(":"):
            continue

        questions.append(cleaned)

        if len(questions) == number_of_questions:
            break

    return questions


def _get_question_type_instructions(interview_type: str) -> str:
    key = _normalize_interview_type(interview_type)
    if key == "machine learning":
        return """The selected interview type is AI/ML. Ask only AI/ML questions about
Python, machine learning, deep learning, NumPy, pandas, scikit-learn, model evaluation,
CNNs, preprocessing, feature engineering, or other AI/ML concepts.
Do NOT generate HR, behavioral, communication, personality, or general career questions."""
    if key == "technical":
        return """The selected interview type is Technical. Ask coding, computer science,
software engineering, data structures, algorithms, databases, operating systems,
networking, or system design questions.
Do NOT generate HR, behavioral, communication, personality, or general career questions."""
    if key == "behavioral":
        return """The selected interview type is HR. Ask behavioral, communication,
teamwork, conflict resolution, leadership, or situational questions."""
    if key == "system design":
        return """The selected interview type is System Design. Ask architecture,
scalability, reliability, data storage, networking, and distributed systems questions.
Do NOT generate HR, behavioral, communication, personality, or general career questions."""
    return f"""The selected interview type is {interview_type!r}. Ask questions that directly
match this type; do not substitute generic HR or career questions."""


_QUESTION_TYPE_TERMS = {
    "machine learning": (
        "ai", "ml", "machine learning", "deep learning", "python", "numpy", "pandas",
        "scikit-learn", "sklearn", "model", "cnn", "convolution", "preprocess",
        "preprocessing", "feature", "features", "evaluation", "evaluate", "evaluating",
        "precision", "recall", "f1", "roc", "auc", "threshold", "gradient", "neural",
        "classification", "regression", "overfit", "overfitting",
        "regularization", "cross-validation", "supervised", "unsupervised",
        "training", "train", "validation", "transformer", "embedding", "tensor",
        "data leakage", "class imbalance", "bias-variance", "activation",
        "backpropagation", "transfer learning",
    ),
    "technical": (
        "technical", "code", "coding", "programming", "program", "variable", "loop",
        "function", "if-else", "conditional", "algorithm", "data structure", "data structures",
        "stack", "queue", "hash", "big-o", "heap", "tree", "graph", "array", "linked list",
        "complexity", "complexities", "recursion", "process", "thread", "multi-threaded",
        "multithreaded", "mutex", "lock", "locking", "reader-writer", "semaphore",
        "tcp", "udp", "http", "https", "rest", "api", "cache", "caching",
        "database", "sql", "index", "deadlock", "operating system", "network",
        "memory", "software", "class", "object", "inheritance", "interface",
        "computer science", "system design", "design pattern", "service",
        "business logic", "testable", "concurrent", "concurrency", "stale data",
        "distributed", "latency", "consistency", "availability", "partition",
        "storage", "retry", "side effect", "async", "asynchronous", "query",
    ),
    "behavioral": (
        "behavioral", "behavioural", "team", "conflict", "leadership", "communication",
        "feedback", "failure", "deadline", "strength", "weakness", "motivation",
        "motivate", "motivates", "career", "adapt", "initiative", "challenge",
        "goal", "prioritise", "prioritize", "yourself", "situation", "time you",
        "skill", "improve", "organized", "organised", "mistake", "decision",
        "incomplete information", "manager", "risk", "customer", "credibility",
        "setback", "stakeholder", "organizational", "organization", "competing",
    ),
    "system design": (
        "design", "architecture", "scalability", "scale", "scaling", "service",
        "database", "sql", "nosql", "cache", "caching", "load balancer",
        "sharding", "availability", "consistency", "distributed", "system",
        "cap theorem", "cdn", "rate limiter",
    ),
}


_OFF_TOPIC_HR_PATTERNS = (
    r"\btell me about yourself\b",
    r"\bgreatest strengths?\b",
    r"\bgreatest weakness(?:es)?\b",
    r"\bwhere do you see yourself in (?:five|5) years\b",
    r"\bwhy do you want this role\b",
    r"\bconflict with a teammate\b",
)


def _question_matches_interview_type(question: str, interview_type: str) -> bool:
    terms = _QUESTION_TYPE_TERMS.get(_normalize_interview_type(interview_type))
    if terms is None:
        return True
    question_lower = question.casefold()
    return any(
        re.search(rf"(?<!\w){re.escape(term)}(?!\w)", question_lower)
        for term in terms
    )


def _validate_generated_questions(
    questions: list[str],
    interview_type: str,
    number_of_questions: int,
) -> None:
    """Validate parsed Gemini questions without rejecting valid wording variations."""
    if len(questions) != number_of_questions:
        raise ValueError(
            f"Expected {number_of_questions} questions, got {len(questions)}."
        )

    for question in questions:
        if not isinstance(question, str):
            raise ValueError("Validation failed: question item is not a string.")
        cleaned = question.strip()
        if len(cleaned) < 15 or not re.search(r"[A-Za-z]{3,}", cleaned):
            raise ValueError(
                f"Validation failed: malformed or empty question ({cleaned!r})."
            )
        if re.match(
            r"^(?:i cannot|i'm sorry|sorry,|as an ai|here are|note:)\b",
            cleaned.casefold(),
        ):
            raise ValueError(
                f"Validation failed: non-question boilerplate ({cleaned!r})."
            )

    normalized_type = _normalize_interview_type(interview_type)
    if normalized_type not in _QUESTION_TYPE_TERMS:
        return

    matched_count = sum(
        1
        for question in questions
        if _question_matches_interview_type(question, interview_type)
    )

    if normalized_type != "behavioral":
        hr_cliche_count = sum(
            1
            for question in questions
            if any(
                re.search(pattern, question.casefold())
                for pattern in _OFF_TOPIC_HR_PATTERNS
            )
        )
        if hr_cliche_count > len(questions) // 2 and matched_count == 0:
            raise ValueError(
                f"Validation failed: response appears to be HR/behavioral questions instead of {interview_type!r}."
            )

    if matched_count == 0:
        raise ValueError(
            f"Validation failed: none of the {len(questions)} questions appeared relevant to {interview_type!r}."
        )


def generate_questions(interview_type: str, difficulty: str, number_of_questions: int) -> list[str]:
    """
    Generate interview questions.

    1. Try Gemini (up to MAX_RETRIES attempts, with back-off).
    2. Parse the response into a clean list[str] — one item per question.
    3. Validate count, structure, and overall relevance to the interview type.
    4. On genuine failure after retries, fall back to curated questions.
    5. Always returns list[str] so the API route is consistent.
    """
    if number_of_questions <= 0:
        return []

    prompt = f"""You are an expert interviewer. Treat the selected interview type as a strict constraint.

Generate exactly {number_of_questions} interview questions.

Interview type: {interview_type}
Difficulty: {difficulty}

{_get_question_type_instructions(interview_type)}

Difficulty guidance:
{_DIFFICULTY_INSTRUCTIONS[_normalize_difficulty(difficulty)]}

Rules:
- Return ONLY the questions, one per line, numbered (e.g. "1. Question text").
- Do NOT include answers, explanations, or section headers.
- Every question must be unique.
- Every question must match the selected interview type; do not mix categories.
"""

    MAX_RETRIES = 2
    RETRY_DELAY = 2  # seconds between retries

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = _get_gemini_client().models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = (response.text or "").strip()
            if not raw:
                raise ValueError("Gemini returned an empty response.")
            print(f"[ai_service] Gemini raw response (attempt {attempt}):\n{raw}\n")

            questions = _parse_gemini_response(raw, number_of_questions)
            if not questions:
                raise ValueError("Gemini response could not be parsed into individual questions.")

            _validate_generated_questions(questions, interview_type, number_of_questions)
            print(f"[ai_service] Gemini generated {len(questions)} questions successfully.")
            print("[ai_service] Returning Gemini-generated questions.")
            return questions

        except ValueError as e:
            print(f"[ai_service] Gemini attempt {attempt}/{MAX_RETRIES} rejected: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)
        except Exception as e:
            print(f"[ai_service] Gemini attempt {attempt}/{MAX_RETRIES} failed: {e}")
            if attempt < MAX_RETRIES:
                time.sleep(RETRY_DELAY)

    # All Gemini attempts failed — use type-aware fallback
    print("[ai_service] Gemini generation failed after retries.")
    print("[ai_service] Using fallback questions.")
    return _get_fallback(interview_type, difficulty, number_of_questions)



# ---------------------------------------------------------------------------
# Answer evaluation
# ---------------------------------------------------------------------------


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


def evaluate_answer(question: str, answer: str) -> dict:
    """Evaluate an interview answer with Gemini, falling back safely on failure."""
    if not question.strip() or not answer.strip():
        return {
            "score": 0,
            "feedback": "Question or answer was empty — nothing to evaluate.",
            "strengths": [],
            "improvements": ["Provide a non-empty answer before submitting."],
        }

    prompt = f"""You are an expert technical interviewer evaluating a candidate's answer.

Question:
{question}

Candidate's Answer:
{answer}

Evaluate the answer and respond with ONLY valid JSON in this exact format:
{{
  "score": <integer from 0 to 10>,
  "feedback": "<one or two sentence overall assessment>",
  "strengths": ["<strength 1>", "<strength 2>"],
  "improvements": ["<improvement 1>", "<improvement 2>"]
}}

The object must contain exactly these four fields: score, feedback, strengths, improvements.
Scoring guide:
  9-10  Excellent — thorough, accurate, well-structured
  7-8   Good — correct with minor gaps
  5-6   Average — partially correct or lacking depth
  3-4   Weak — significant gaps or misconceptions
  0-2   Poor — largely incorrect or off-topic

Rules:
- Return ONLY the JSON object, no markdown, no extra text.
- "strengths" and "improvements" must each be a JSON array of strings.
- Be constructive and specific.
"""

    max_retries = 2
    retry_delay = 2

    for attempt in range(1, max_retries + 1):
        try:
            response = _get_gemini_client().models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )
            raw = response.text.strip()

            if raw.startswith("```"):
                raw = re.sub(r"^```[a-z]*\n?", "", raw, flags=re.IGNORECASE)
                raw = re.sub(r"\n?```$", "", raw).strip()

            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError("Gemini response must be a JSON object.")

            score = parsed.get("score")
            feedback = parsed.get("feedback")
            strengths = parsed.get("strengths")
            improvements = parsed.get("improvements")
            if (
                isinstance(score, bool)
                or not isinstance(score, int)
                or not 0 <= score <= 10
                or not isinstance(feedback, str)
                or not isinstance(strengths, list)
                or not all(isinstance(item, str) for item in strengths)
                or not isinstance(improvements, list)
                or not all(isinstance(item, str) for item in improvements)
            ):
                raise ValueError("Gemini response is missing valid evaluation fields.")

            result = {
                "score": score,
                "feedback": feedback,
                "strengths": strengths,
                "improvements": improvements,
            }
            print(f"[ai_service] Evaluation complete — score: {result['score']}/10")
            return result
        except Exception as e:
            print(f"[ai_service] evaluate_answer attempt {attempt}/{max_retries} failed: {e}")
            if attempt < max_retries:
                time.sleep(retry_delay)

    print("[ai_service] evaluate_answer fallback triggered.")
    answer_text = answer.strip()
    if not answer_text:
        return {
            "score": 0,
            "feedback": "No answer was provided, so it could not be evaluated.",
            "strengths": [],
            "improvements": ["Provide an answer to receive feedback."],
        }

    answer_lower = answer_text.lower()
    word_count = len(re.findall(r"\b[\w'-]+\b", answer_text))
    has_example = bool(
        re.search(r"\b(?:for example|for instance|such as|e\.g\.|example)\b", answer_lower)
    )
    has_explanation = bool(
        re.search(
            r"\b(?:because|therefore|means|refers to|uses|using|works|involves|enables|allows)\b",
            answer_lower,
        )
    )

    if word_count <= 3:
        score = 2
    elif word_count <= 8:
        score = 4
    elif word_count <= 15:
        score = 5
    elif word_count <= 30:
        score = 7
    else:
        score = 8
    score = min(10, score + int(has_explanation) + int(has_example))

    strengths = ["You provided a response to the question."]
    if word_count >= 8:
        strengths.append("The answer includes supporting detail.")
    if has_explanation:
        strengths.append("The answer explains how or why the concept works.")
    if has_example:
        strengths.append("The answer includes an example or concrete illustration.")

    improvements = []
    if not has_explanation:
        improvements.append("Explain how or why the concept works.")
    if not has_example:
        improvements.append("Add a practical example or concrete detail.")
    if word_count < 12:
        improvements.append("Expand the answer with additional relevant detail.")
    if not improvements:
        improvements.append("Connect each detail clearly to the question.")

    fallback = _FALLBACK_EVALUATION.copy()
    fallback.update({
        "score": score,
        "feedback": (
            "Gemini was unavailable, so this preliminary score is based on answer "
            "length and visible explanatory or example language, not verified accuracy."
        ),
        "strengths": strengths,
        "improvements": improvements[:2],
    })
    return fallback
