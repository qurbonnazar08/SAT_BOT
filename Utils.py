import json
import sqlite3


def load_answers():
    """To‘g‘ri javoblarni JSON fayldan yuklaydi"""
    with open("data/correct_answers.json", "r", encoding="utf-8") as f:
        return json.load(f)


def get_answers(test_code):
    """Berilgan test kodi uchun to‘g‘ri javoblarni oladi"""
    all_answers = load_answers()
    return all_answers.get(str(test_code))


def check(user_answers, correct_answers):
    """Javoblarni tekshiradi, xato raqamlarini qaytaradi"""
    wrong_questions = []

    for i in range(len(correct_answers)):
        user_ans = user_answers[i].strip().lower()
        correct_ans = correct_answers[i].strip().lower()

        if user_ans != correct_ans:
            wrong_questions.append(i + 1)

    correct_count = len(correct_answers) - len(wrong_questions)
    return correct_count, wrong_questions


def save_to_db(user_id, username, test_code, correct, total, wrong):
    """Natijani ma'lumotlar bazasiga saqlaydi"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS results
                 (
                     user_id
                     INTEGER,
                     username
                     TEXT,
                     test_code
                     TEXT,
                     correct
                     INTEGER,
                     total
                     INTEGER,
                     wrong
                     TEXT
                 )""")

    wrong_str = ",".join(map(str, wrong))
    c.execute("INSERT INTO results VALUES (?,?,?,?,?,?)",
              (user_id, username, test_code, correct, total, wrong_str))

    conn.commit()
    conn.close()