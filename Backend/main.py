import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pymongo.errors import PyMongoError

from database import (
    close_mongodb_connection,
    connect_to_mongodb,
    get_interviews_collection,
)
from services.ai_service import generate_questions, evaluate_answer

load_dotenv()


logger = logging.getLogger(__name__)
allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://ai-interview-prep-omega-gilt.vercel.app",
]
for variable in ("FRONTEND_URL", "CORS_ORIGINS"):
    for origin in os.getenv(variable, "").split(","):
        origin = origin.strip().rstrip("/")
        if origin and origin not in allowed_origins:
            allowed_origins.append(origin)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        connect_to_mongodb()
    except RuntimeError as exc:
        logger.warning("MongoDB connection skipped: %s", exc)
    except ConnectionError as exc:
        logger.error("MongoDB connection failed: %s", exc)

    try:
        yield
    finally:
        close_mongodb_connection()


app = FastAPI(title="AI Interview Prep API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


class InterviewRequest(BaseModel):
    interview_type: str
    difficulty: str
    number_of_questions: int


@app.get("/")
def home():
    return {
        "message": "AI Interview Prep API is running"
    }


@app.post("/api/interview/generate")
def generate_interview(request: InterviewRequest):

    questions = generate_questions(
        request.interview_type,
        request.difficulty,
        request.number_of_questions
    )

    return {
        "interview_type": request.interview_type,
        "difficulty": request.difficulty,
        "questions": questions
    }


class EvaluateRequest(BaseModel):
    question: str
    answer: str


class SaveInterviewRequest(BaseModel):
    interview_type: str
    difficulty: str
    questions: list[str]
    answers: list[str]
    score: float = Field(ge=0, le=10)
    feedback: str
    strengths: list[str]
    improvements: list[str]


@app.post("/api/interview/evaluate")
def evaluate_interview_answer(request: EvaluateRequest):

    result = evaluate_answer(request.question, request.answer)

    return {
        "score":        result["score"],
        "feedback":     result["feedback"],
        "strengths":    result["strengths"],
        "improvements": result["improvements"],
    }


@app.post("/api/interview/save", status_code=status.HTTP_201_CREATED)
def save_completed_interview(request: SaveInterviewRequest):
    interview = {
        "interview_type": request.interview_type,
        "difficulty": request.difficulty,
        "questions": request.questions,
        "answers": request.answers,
        "score": request.score,
        "feedback": request.feedback,
        "strengths": request.strengths,
        "improvements": request.improvements,
        "created_at": datetime.now(timezone.utc),
    }

    try:
        result = get_interviews_collection().insert_one(interview)
    except (ConnectionError, RuntimeError, PyMongoError) as exc:
        logger.exception("Failed to save completed interview to MongoDB.")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Interview could not be saved because MongoDB is unavailable.",
        ) from exc

    return {"interview_id": str(result.inserted_id)}