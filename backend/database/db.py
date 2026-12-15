import os
import json
import psycopg2
import hashlib


def get_connection():
    return psycopg2.connect(
        host=os.environ.get("PG_HOST"),
        port=os.environ.get("PG_PORT"),
        dbname=os.environ.get("PG_DB"),
        user=os.environ.get("PG_USER"),
        password=os.environ.get("PG_PASSWORD"),
    )


def get_test(section, test_id=None):
    connection = get_connection()
    cursor = connection.cursor()

    if test_id is None:
        cursor.execute("SELECT id, title, content, audio_file FROM tests WHERE section=%s ORDER BY RANDOM() LIMIT 1", (section,))
    else:
        cursor.execute("SELECT id, title, content, audio_file FROM tests WHERE section=%s AND id=%s", (section, test_id))
    row = cursor.fetchone()

    if row is None:
        connection.close()
        return None

    test_id, title, content, audio_file = row

    cursor.execute(
        "SELECT question_text, correct_answer FROM questions WHERE test_id = %s ORDER BY number;",
        (test_id,),
    )
    rows = cursor.fetchall()
    connection.close()

    questions = []
    answers = []
    for question_text, correct_answer in rows:
        questions.append(question_text)
        answers.append(correct_answer)

    return {
        "id": test_id,
        "title": title,
        "text": content,
        "questions": questions,
        "answers": answers,
        "audio_file": audio_file,
    }


def save_result(student_id, test_id, section, correct, total, band):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO results (student_id, test_id, section, correct_count, total, band) "
        "VALUES (%s, %s, %s, %s, %s, %s);",
        (student_id, test_id, section, correct, total, band),
    )

    connection.commit()
    connection.close()

#история
def get_results(student_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT created_at, section, correct_count, total, band FROM results "
        "WHERE student_id = %s ORDER BY created_at;",
        (student_id,),
    )
    rows = cursor.fetchall()

    connection.close()
    return rows


def get_random_card():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT id, topic, card_text FROM speaking_cards ORDER BY RANDOM() LIMIT 1;")
    row = cursor.fetchone()

    connection.close()
    return row

def get_writing_task(task_type):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, title, prompt, chart_data FROM writing_tasks WHERE task_type = %s ORDER BY id LIMIT 1;",
        (task_type,),
    )
    row = cursor.fetchone()
    connection.close()

    if row is None:
        return None

    task_id, title, prompt, chart_data = row
    return {"id": task_id, "task_type": task_type, "title": title, "prompt": prompt, "chart_data": chart_data}


def save_essay(student_id, task_id, essay_text, word_count, band, feedback):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO essays (student_id, writing_task_id, essay_text, word_count, band, feedback) "
        "VALUES (%s, %s, %s, %s, %s, %s);",
        (student_id, task_id, essay_text, word_count, band, json.dumps(feedback)),
    )

    connection.commit()
    connection.close()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


#зарегать нового студента
def create_student(name, login, password):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO students (name, login, password_hash) VALUES (%s, %s, %s) RETURNING id;",
        (name, login, hash_password(password)),
    )
    student_id = cursor.fetchone()[0]

    connection.commit()

    connection.close()
    return student_id


#найти студента по логину и паролю
def find_student(login, password):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id, name FROM students WHERE login = %s AND password_hash = %s;",
        (login, hash_password(password)),
    )
    row = cursor.fetchone()

    connection.close()
    return row


def get_stats(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT section, COUNT(*), ROUND(AVG(band)::numeric, 1), MAX(band)
        FROM results
        WHERE student_id = %s
        GROUP BY section
        ORDER BY AVG(band)
    """, (student_id,))
    rows = cur.fetchall()
    conn.close()
    return rows