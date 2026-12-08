from pydantic import BaseModel
from google import genai
from backend.services.checker import check_answers

client = genai.Client()


class Explanation(BaseModel):
    number: int
    explanation: str


def explain_mistakes(section, text, questions, mistakes):
    if not mistakes:
        return []

    mistakes_text = ""
    for m in mistakes:
        question = questions[m["number"] - 1]
        mistakes_text += f"Вопрос {m['number']}: {question}\n"
        mistakes_text += f"Ответ студента: {m['student']}\n"
        mistakes_text += f"Правильный ответ: {m['correct']}\n\n"

    instruction = f"""Ты помощник по подготовке к IELTS {section}.
Студент ошибся в вопросах ниже.
Для каждой ошибки объясни на русском языке в 2-3 предложениях,
почему ответ студента неправильный и где в тексте правильный ответ.
Приведи короткую цитату из текста на английском."""

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=instruction + "\n\nТекст:\n" + text + "\n\nОшибки:\n" + mistakes_text,
        config={
            "response_mime_type": "application/json",
            "response_schema": list[Explanation],
        },
    )

    return response.parsed