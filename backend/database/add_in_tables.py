from backend.database.db import get_connection

SQL = """
TRUNCATE students, tests, questions, results, writing_tasks, essays, speaking_cards RESTART IDENTITY CASCADE;

INSERT INTO students (name) VALUES ('Мадияр');

INSERT INTO tests (section, title, content) VALUES
('Reading', 'The history of coffee', 'Coffee was first discovered in Ethiopia. According to legend, a goat herder noticed that his goats became very energetic after eating berries from a certain plant. By the 15th century, coffee was being grown in Yemen. Coffee reached Europe in the 17th century, where coffee houses quickly became popular meeting places.'),
('Listening', 'Booking a hotel', 'Receptionist: Good morning, how can I help you? Man: I''d like to book a room. My surname is Grant, that''s G-R-A-N-T. Receptionist: When would you like to arrive? Man: On Tuesday, please. Receptionist: Breakfast costs 15 pounds. Man: How do I get to the hotel from the airport? Receptionist: The easiest way is by train. The bus takes much longer. Our building is the blue one next to the park.');

INSERT INTO questions (test_id, number, question_text, correct_answer) VALUES
(1, 1, 'Coffee was first discovered in Ethiopia. (True / False / Not Given)', 'True'),
(1, 2, 'Coffee reached Europe in the 15th century. (True / False / Not Given)', 'False'),
(1, 3, 'The goat herder became rich by selling coffee. (True / False / Not Given)', 'Not Given'),
(1, 4, 'Coffee houses became popular in Europe. (True / False / Not Given)', 'True'),
(2, 1, 'Surname: ______', 'Grant'),
(2, 2, 'Arrival day: ______', 'Tuesday'),
(2, 3, 'Price of breakfast: £______', '15'),
(2, 4, 'Best way from the airport: by ______', 'train'),
(2, 5, 'Colour of the building: ______', 'blue');

INSERT INTO writing_tasks (task_type, title, prompt, chart_data) VALUES
(1, 'Jobs in the US', 'The graph below gives information about the number of jobs in four sectors of the economy in the US between 1960 and 2020. Summarise the information by selecting and reporting the main features, and make comparisons where relevant. Write at least 150 words.', '{"chart_type": "line", "x_label": "Year", "y_label": "Jobs in millions", "labels": [1960, 1980, 2000, 2020], "series": [{"name": "Manufacturing", "values": [15, 20, 17, 13]}, {"name": "Retail", "values": [6, 10, 15, 16]}, {"name": "Agriculture", "values": [6, 3, 3, 2]}, {"name": "Healthcare", "values": [2, 5, 11, 16]}]}'),
(2, 'Free university education', 'Some people believe that university education should be free for all students. Others think students should pay for their own studies. Discuss both views and give your own opinion. Write at least 250 words.', NULL);

INSERT INTO speaking_cards (topic, card_text) VALUES
('Place', 'Describe a place you like to visit. You should say: where it is, how often you go there, what you do there, and explain why you like it.'),
('Person', 'Describe a person who has influenced you. You should say: who this person is, how you know them, what they did, and explain how they influenced you.'),
('Skill', 'Describe a skill you would like to learn. You should say: what the skill is, why you want to learn it, how you would learn it, and explain how it would help you.');
"""

connection = get_connection()
cursor = connection.cursor()
cursor.execute(SQL)
connection.commit()
connection.close()

print("База заполнена!")