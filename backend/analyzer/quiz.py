"""
Generates interview-style rehearsal questions from a project's stored explanations:
- one "why does this file exist" question per file
- a handful of "what does this line do" questions per file, sampled evenly
"""
import random


def generate_quiz(files_data, max_questions: int = 40, seed=None):
    """
    files_data: list of {path, purpose, explanations}
    where explanations is a list of {line, code, explanation}
    """
    rng = random.Random(seed)
    questions = []

    for f in files_data:
        questions.append({
            "type": "purpose",
            "file": f["path"],
            "question": f"Why does the file '{f['path']}' exist in this project — what's its job?",
            "answer": f["purpose"],
        })

        candidates = [e for e in f.get("explanations", []) if e.get("code")]
        if not candidates:
            continue
        # sample up to 3 evenly spaced lines so we don't just quiz the first few lines every time
        take = min(3, len(candidates))
        step = max(1, len(candidates) // take)
        sampled = candidates[::step][:take]
        for e in sampled:
            questions.append({
                "type": "line",
                "file": f["path"],
                "question": f"In '{f['path']}', what does this line/statement do?\n\n{e['code']}",
                "answer": e["explanation"],
            })

    rng.shuffle(questions)
    return questions[:max_questions]
