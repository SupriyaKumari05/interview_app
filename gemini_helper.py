import google.generativeai as genai
from dotenv import load_dotenv
import os

# Load Environment Variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Load Model
model = genai.GenerativeModel("models/gemini-2.5-flash")


# Generate Questions
def generate_questions(role, difficulty, interview_type):

    prompt = f"""
    You are an expert interviewer.

    Generate 5 {difficulty} level interview questions
    for a {role} role.

    Interview Type:
    {interview_type}

    Rules:
    - Questions should be realistic
    - Questions should be professional
    - Avoid repeating questions
    - Keep questions concise

    Return only questions.
    """

    response = model.generate_content(prompt)

    questions = response.text.split("\n")

    clean_questions = []

    for q in questions:

        q = q.strip()

        if q and len(q) > 10:
            clean_questions.append(q)

    return clean_questions


# Evaluate Answer
def evaluate_answer(question, answer):

    prompt = f"""
    You are a professional interviewer.

    Evaluate the candidate answer.

    Question:
    {question}

    Candidate Answer:
    {answer}

    STRICTLY use this format:

    Score: <score>/10

    Technical Accuracy:
    <evaluation>

    Communication Skills:
    <evaluation>

    Strengths:
    <strengths>

    Weaknesses:
    <weaknesses>

    Improvements:
    <suggestions>

    Overall Feedback:
    <final feedback>
    """

    response = model.generate_content(prompt)

    return response.text

# Generate Resume Based Questions
def generate_resume_questions(resume_text, role):

    prompt = f"""
    You are an expert interviewer.

    Candidate Resume:
    {resume_text}

    Job Role:
    {role}

    Generate 5 personalized interview questions
    based on the candidate's resume.

    Focus on:
    - skills
    - projects
    - technologies
    - experience

    Keep questions professional.
    """

    response = model.generate_content(prompt)

    questions = response.text.split("\n")

    clean_questions = []

    for q in questions:

        q = q.strip()

        if q and len(q) > 10:
            clean_questions.append(q)

    return clean_questions