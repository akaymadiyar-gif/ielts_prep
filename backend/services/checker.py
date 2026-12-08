from backend.services.bands import get_band, TestAnswer


def check_answers(student_answers, correct_answers):
    correct_count = 0
    mistakes = []

    for i in range(len(correct_answers)):
        student = student_answers[i].strip().lower()
        right = correct_answers[i].strip().lower()

        if student == right:
            correct_count += 1
        else:
            mistakes.append({
                "number": i + 1,
                "student": student_answers[i],
                "correct": correct_answers[i]
            })

    return correct_count, mistakes



def to_40(correct_count, total):
    return round(correct_count / total * 40)


def show_result(section, student_answers, correct_answers):
    count, mistakes = check_answers(student_answers, correct_answers)
    total = len(correct_answers)
    score = to_40(count, total)
    band = get_band(TestAnswer(section=section, correct=score))

    print(f"----- {section} -----")
    print(f"Правильно: {count} из {total}")
    print(f"Из 40 это: {score}")
    print(f"Балл: {band}")

    if len(mistakes) > 0:
        print("Ошибки:")
        for m in mistakes:
            print(f'Вопрос {m["number"]}: твой ответ "{m["student"]}", правильно "{m["correct"]}"')
    else:
        print("Ошибок нет!")
    print()