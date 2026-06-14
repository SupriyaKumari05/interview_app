import re


def extract_score(feedback):
    """Extract numeric score from feedback text. Handles 'Score: 7/10' and 'Score: 7'."""
    match = re.search(r"Score:\s*(\d+)(?:/\d+)?", feedback)
    if match:
        return int(match.group(1))
    return 0


def validate_answer(answer):
    """Check if an answer is long enough to evaluate."""
    return answer and len(answer.strip()) >= 20
