from backend.services.bands import TestAnswer, Scores, get_band, get_overall, get_weakest
from backend.services.checker import check_answers, to_40
from backend.services.explainer import explain_mistakes
from backend.database.db import get_test, save_result, get_results

import csv
import psycopg2


STUDENT_ID = 1


def take_test(section):
    test = get_test(section)
    if test is None:
        print("Тест не найден")
        return

    print(f"\n----- {section}: {test['title']} -----")
    if section == "Reading":
        print(test["text"])
    else:
        print("(Здесь будет аудио)")

    #ответы студента
    answers = []
    for i in range(len(test["questions"])):
        answer = input(f"\n{i + 1}. {test['questions'][i]}\nОтвет: ")
        answers.append(answer)

    #проверяет ответы и считает балл
    count, mistakes = check_answers(answers, test["answers"])
    total = len(test["answers"])
    score = to_40(count, total)
    band = get_band(TestAnswer(section=section, correct=score))

    print(f"\nПравильно: {count} из {total}")
    print(f"Балл: {band}")
    save_result(STUDENT_ID, test["id"], section, count, total, band)

    if len(mistakes) == 0:
        print("Ошибок нет!")
        return

    
    print("\nИИ разбирает ошибки...")
    try:
        explanations = explain_mistakes(section, test["text"], test["questions"], mistakes)
        for e in explanations:
            print(f"\nВопрос {e.number}: {e.explanation}")
    except Exception:
        print("ИИ не ответил. Проверь интернет или лимит запросов.")


def overall_menu():
    print("\n----- Общий балл -----")
    try:
        listening = float(input("Listening: ").replace(",", "."))
        reading = float(input("Reading: ").replace(",", "."))
        writing = float(input("Writing: ").replace(",", "."))
        speaking = float(input("Speaking: ").replace(",", "."))
        scores = Scores(listening=listening, reading=reading, writing=writing, speaking=speaking)
    except ValueError:
        print("Ошибка: введи балл от 0 до 9 с шагом 0.5, например 6.5")
        return

    name, band = get_weakest(scores)
    print(f"\nОбщий балл: {get_overall(scores)}")
    print(f"Самая слабая секция: {name} ({band})")



def show_history():
    rows = get_results(STUDENT_ID)
    if len(rows) == 0:
        print("\nРезультатов пока нет")
        return

    print("\n----- История результатов -----")
    for created_at, section, correct, total, band in rows:
        date = created_at.strftime("%Y-%m-%d %H:%M")
        if correct is None:
            print(f"{date}  {section}: балл {band}")
        else:
            print(f"{date}  {section}: {correct} из {total}, балл {band}")


#все результаты сохраняются в файл results.csv
def export_csv():
    rows = get_results(STUDENT_ID)
    with open("results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["date", "section", "correct", "total", "band"])
        for created_at, section, correct, total, band in rows:
            date = created_at.strftime("%Y-%m-%d %H:%M")
            writer.writerow([date, section, correct, total, band])
    print(f"\nСохранено в results.csv ({len(rows)} результатов)")



def main():
    while True:
        print("\n----- IELTS Prep -----")
        print("1. Reading")
        print("2. Listening")
        print("3. Посчитать общий балл")
        print("4. История результатов")
        print("5. Экспорт результатов в CSV")
        print("0. Выход")
        choice = input("Выбери пункт: ").strip()

        try:
            if choice == "1":
                take_test("Reading")
            elif choice == "2":
                take_test("Listening")
            elif choice == "3":
                overall_menu()
            elif choice == "4":
                show_history()
            elif choice == "5":
                export_csv()
            elif choice == "0":
                print("Выход")
                break
            else:
                print("Нет такого пункта")
        except (psycopg2.OperationalError, UnicodeDecodeError):
            print("\nОшибка: нет подключения к базе данных")
            print("Проверь, что PostgreSQL запущен и пароль правильный")
        except psycopg2.Error:
            print("\nОшибка при работе с базой данных")
            print("Возможно, не созданы таблицы: запусти create_table.py")


main()