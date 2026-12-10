import json
from backend.database.db import get_connection


#Тесты Reading и Listening

def list_tests():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, section, title FROM tests ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows


def add_questions(cur, test_id, questions, answers):
    for i in range(len(questions)):
        cur.execute(
            "INSERT INTO questions (test_id, number, question_text, correct_answer) VALUES (%s, %s, %s, %s)",
            (test_id, i + 1, questions[i], answers[i]),
        )


def create_test(data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tests (section, title, content, audio_file) VALUES (%s, %s, %s, %s) RETURNING id",
        (data["section"], data["title"], data["content"], data["audio_file"]),
    )
    test_id = cur.fetchone()[0]
    add_questions(cur, test_id, data["questions"], data["answers"])
    conn.commit()
    conn.close()
    return test_id


def update_test(test_id, data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE tests SET section=%s, title=%s, content=%s, audio_file=%s WHERE id=%s",
        (data["section"], data["title"], data["content"], data["audio_file"], test_id),
    )
    if cur.rowcount == 0:
        conn.close()
        return False
    cur.execute("DELETE FROM questions WHERE test_id=%s", (test_id,))
    add_questions(cur, test_id, data["questions"], data["answers"])
    conn.commit()
    conn.close()
    return True


def delete_test(test_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tests WHERE id=%s", (test_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


#Writing

def list_writing_tasks():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, task_type, title FROM writing_tasks ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows


def create_writing_task(data):
    chart = None
    if data["chart_data"] is not None:
        chart = json.dumps(data["chart_data"])

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO writing_tasks (task_type, title, prompt, chart_data) VALUES (%s, %s, %s, %s) RETURNING id",
        (data["task_type"], data["title"], data["prompt"], chart),
    )
    task_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return task_id


def delete_writing_task(task_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM writing_tasks WHERE id=%s", (task_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


#Speaking

def list_cards():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, topic, card_text FROM speaking_cards ORDER BY id")
    rows = cur.fetchall()
    conn.close()
    return rows


def create_card(data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO speaking_cards (topic, card_text) VALUES (%s, %s) RETURNING id",
        (data["topic"], data["card_text"]),
    )
    card_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return card_id


def delete_card(card_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM speaking_cards WHERE id=%s", (card_id,))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


#Результаты всех студентов

def all_results():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT students.name, results.section, results.band, results.created_at
        FROM results
        JOIN students ON results.student_id = students.id
        ORDER BY results.created_at DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


# Статистика

def section_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT section, COUNT(*), ROUND(AVG(band)::numeric, 1)
        FROM results
        GROUP BY section
        ORDER BY section
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def student_rating():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT students.name, COUNT(*), ROUND(AVG(results.band)::numeric, 1)
        FROM results
        JOIN students ON results.student_id = students.id
        GROUP BY students.id, students.name
        ORDER BY AVG(results.band) DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows