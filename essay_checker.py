import json

from pydantic import BaseModel
from google import genai

client = genai.Client()


# Одна ошибка в эссе
class EssayMistake(BaseModel):
    original: str
    correction: str
    explanation: str


# Полный разбор эссе от ИИ
class EssayFeedback(BaseModel):
    task_score: float
    coherence: float
    vocabulary: float
    grammar: float
    overall: float
    mistakes: list[EssayMistake]
    advice: str


# Отправляем эссе ИИ и получаем разбор
def check_essay(task, essay_text):
    if task["task_type"] == 1:
        task_info = "Это Writing Task 1. Данные графика: " + json.dumps(task["chart_data"])
    else:
        task_info = "Это Writing Task 2."

    instruction = f"""Ты опытный экзаменатор IELTS Writing.
{task_info}
Оцени работу студента по 4 критериям IELTS от 0 до 9:
task_score (Task Achievement для Task 1 или Task Response для Task 2),
coherence (Coherence and Cohesion), vocabulary (Lexical Resource),
grammar (Grammatical Range and Accuracy), и общий балл overall с шагом 0.5.
Для Task 1 проверь, правильно ли описаны цифры графика.
Найди главные ошибки: как написано, как правильно и короткое объяснение на русском.
В конце дай один совет на русском, как повысить балл."""

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=instruction + "\n\nЗадание:\n" + task["prompt"] + "\n\nРабота студента:\n" + essay_text,
        config={
            "response_mime_type": "application/json",
            "response_schema": EssayFeedback,
        },
    )

    return response.parsed