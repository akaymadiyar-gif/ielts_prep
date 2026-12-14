from backend.database.db import get_connection

SQL = """
CREATE TABLE IF NOT EXISTS students (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    login TEXT UNIQUE,
    password_hash TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS tests (
    id SERIAL PRIMARY KEY,
    section TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    audio_file TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS questions (
    id SERIAL PRIMARY KEY,
    test_id INTEGER REFERENCES tests(id) ON DELETE CASCADE,
    number INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    correct_answer TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS results (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    test_id INTEGER REFERENCES tests(id) ON DELETE SET NULL,
    section TEXT NOT NULL,
    correct_count INTEGER,
    total INTEGER,
    band REAL NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS writing_tasks (
    id SERIAL PRIMARY KEY,
    task_type INTEGER NOT NULL,
    title TEXT NOT NULL,
    prompt TEXT NOT NULL,
    chart_data JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS essays (
    id SERIAL PRIMARY KEY,
    student_id INTEGER REFERENCES students(id),
    writing_task_id INTEGER REFERENCES writing_tasks(id),
    essay_text TEXT NOT NULL,
    word_count INTEGER NOT NULL,
    band REAL,
    feedback JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS speaking_cards (
    id SERIAL PRIMARY KEY,
    part INTEGER DEFAULT 2,
    topic TEXT NOT NULL,
    card_text TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_results_student ON results(student_id);
CREATE INDEX IF NOT EXISTS idx_questions_test ON questions(test_id);
CREATE INDEX IF NOT EXISTS idx_essays_student ON essays(student_id);
"""

connection = get_connection()
cursor = connection.cursor()
cursor.execute(SQL)
connection.commit()
connection.close()

print("Таблицы созданы")