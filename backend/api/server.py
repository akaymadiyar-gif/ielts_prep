from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal
from psycopg2.errors import UniqueViolation, ForeignKeyViolation

from backend.services.bands import TestAnswer, Scores, get_band, get_overall, get_weakest
from backend.services.checker import check_answers, to_40
from backend.services.explainer import explain_mistakes
from backend.database.db import get_test, save_result, get_results, get_random_card, get_writing_task, save_essay, create_student, find_student, get_stats
from backend.services.essay_checker import check_essay
from backend.database import admin_db
from backend.database.backup import make_backup


app = FastAPI()

class CheckRequest(BaseModel):
    student_id: int
    test_id: int
    answers: list[str]

class EssayRequest(BaseModel):
    student_id: int
    essay_text: str

class RegisterRequest(BaseModel):
    name: str = Field(min_length=1)
    login: str = Field(min_length=3)
    password: str = Field(min_length=6)


class LoginRequest(BaseModel):
    login: str
    password: str


class TestData(BaseModel):
    section: Literal["Reading", "Listening"]
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)
    audio_file: str | None = None
    questions: list[str] = Field(min_length=1)
    answers: list[str] = Field(min_length=1)


class WritingData(BaseModel):
    task_type: Literal[1, 2]
    title: str = Field(min_length=1)
    prompt: str = Field(min_length=1)
    chart_data: dict | None = None


class CardData(BaseModel):
    topic: str = Field(min_length=1)
    card_text: str = Field(min_length=1)





@app.get("/tests/{section}")
def read_test(section: Literal["Reading", "Listening"]):
    test = get_test(section)
    if test is None:
        raise HTTPException(status_code=404, detail="Тест не найден")

    del test["answers"]
    if section == "Listening":
        test["text"] = None
    return test


@app.post("/tests/{section}/check")
def check_test(section: Literal["Reading", "Listening"], request: CheckRequest):
    test = get_test(section, request.test_id)
    if test is None:
        raise HTTPException(status_code=404, detail="Тест не найден")
    if len(request.answers) != len(test["answers"]):
        raise HTTPException(status_code=400, detail="Неверное количество ответов")

    count, mistakes = check_answers(request.answers, test["answers"])
    total = len(test["answers"])
    score = to_40(count, total)
    band = get_band(TestAnswer(section=section, correct=score))
    save_result(request.student_id, test["id"], section, count, total, band)

    explanations = {}
    try:
        for e in explain_mistakes(section, test["text"], test["questions"], mistakes):
            explanations[e.number] = e.explanation
    except Exception:
        pass

    for m in mistakes:
        m["explanation"] = explanations.get(m["number"], "Объяснение недоступно")

    return {"correct": count, "total": total, "band": band, "mistakes": mistakes}


@app.get("/results/{student_id}")
def read_results(student_id: int):
    results = []
    for date, section, correct, total, band in get_results(student_id):
        results.append({"date": date, "section": section, "correct": correct, "total": total, "band": band})
    return results


@app.post("/overall")
def overall(scores: Scores):
    name, band = get_weakest(scores)
    return {"overall": get_overall(scores), "weakest_section": name, "weakest_band": band}


@app.get("/speaking/random")
def random_card():
    row = get_random_card()
    if row is None:
        raise HTTPException(status_code=404, detail="Карточек пока нет")

    card_id, topic, text = row
    return {"id": card_id, "topic": topic, "text": text}


@app.get("/writing/{task_type}")
def read_writing_task(task_type: int):
    task = get_writing_task(task_type)
    if task is None:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    return task


@app.post("/writing/{task_type}/check")
def check_writing(task_type: int, request: EssayRequest):
    task = get_writing_task(task_type)
    if task is None:
        raise HTTPException(status_code=404, detail="Задание не найдено")

    word_count = len(request.essay_text.split())
    if word_count == 0:
        raise HTTPException(status_code=400, detail="Эссе пустое")

    try:
        feedback = check_essay(task, request.essay_text)
    except Exception:
        raise HTTPException(status_code=503, detail="ИИ сейчас недоступен, попробуй позже")

    save_essay(request.student_id, task["id"], request.essay_text, word_count, feedback.overall, feedback.model_dump())
    save_result(request.student_id, None, "Writing", None, None, feedback.overall)

    if task_type == 1:
        min_words = 150
    else:
        min_words = 250

    return {"word_count": word_count, "min_words": min_words, "feedback": feedback}


@app.post("/register")
def register(request: RegisterRequest):
    try:
        student_id = create_student(request.name, request.login, request.password)
    except UniqueViolation:
        raise HTTPException(status_code=409, detail="Такой логин уже занят")
    return {"student_id": student_id, "name": request.name}


@app.post("/login")
def login(request: LoginRequest):
    row = find_student(request.login, request.password)
    if row is None:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    student_id, name = row
    return {"student_id": student_id, "name": name}


#Преподаватель: тесты

def check_count(data):
    if len(data.questions) != len(data.answers):
        raise HTTPException(status_code=400, detail="Вопросов и ответов должно быть одинаково")


@app.get("/admin/tests")
def admin_list_tests():
    return admin_db.list_tests()


@app.post("/admin/tests")
def admin_create_test(data: TestData):
    check_count(data)
    test_id = admin_db.create_test(data.model_dump())
    return {"id": test_id}


@app.put("/admin/tests/{test_id}")
def admin_update_test(test_id: int, data: TestData):
    check_count(data)
    if not admin_db.update_test(test_id, data.model_dump()):
        raise HTTPException(status_code=404, detail="Тест не найден")
    return {"message": "Тест обновлён"}


@app.delete("/admin/tests/{test_id}")
def admin_delete_test(test_id: int):
    if not admin_db.delete_test(test_id):
        raise HTTPException(status_code=404, detail="Тест не найден")
    return {"message": "Тест удалён"}


#Преподаватель: Writing

@app.get("/admin/writing")
def admin_list_writing():
    return admin_db.list_writing_tasks()


@app.post("/admin/writing")
def admin_create_writing(data: WritingData):
    task_id = admin_db.create_writing_task(data.model_dump())
    return {"id": task_id}


@app.delete("/admin/writing/{task_id}")
def admin_delete_writing(task_id: int):
    try:
        deleted = admin_db.delete_writing_task(task_id)
    except ForeignKeyViolation:
        raise HTTPException(status_code=409, detail="Нельзя удалить: по этому заданию уже есть эссе")
    if not deleted:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    return {"message": "Задание удалено"}


#Преподаватель: Speaking

@app.get("/admin/speaking")
def admin_list_cards():
    return admin_db.list_cards()


@app.post("/admin/speaking")
def admin_create_card(data: CardData):
    card_id = admin_db.create_card(data.model_dump())
    return {"id": card_id}


@app.delete("/admin/speaking/{card_id}")
def admin_delete_card(card_id: int):
    if not admin_db.delete_card(card_id):
        raise HTTPException(status_code=404, detail="Карточка не найдена")
    return {"message": "Карточка удалена"}


#Преподаватель: все результаты

@app.get("/admin/results")
def admin_results():
    return admin_db.all_results()


@app.get("/stats/{student_id}")
def read_stats(student_id: int):
    return get_stats(student_id)


@app.get("/admin/stats/sections")
def admin_section_stats():
    return admin_db.section_stats()


@app.get("/admin/stats/students")
def admin_student_rating():
    return admin_db.student_rating()

@app.post("/admin/backup")
def admin_backup():
    file_name = make_backup()
    if file_name is None:
        raise HTTPException(status_code=500, detail="Не удалось сделать бэкап, ошибка в терминале сервера")
    return {"message": "Бэкап сохранён", "file": file_name}

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")