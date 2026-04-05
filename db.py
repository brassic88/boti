import sqlite3

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("study_assistant.db")
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        # Таблица для расписания
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, day TEXT, subject TEXT)""")
        # Таблица для задач
        self.cursor.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, category TEXT, title TEXT, date TEXT, time TEXT)""")
        self.conn.commit()

    def add_lesson(self, uid, day, sub):
        self.cursor.execute("INSERT INTO schedule (user_id, day, subject) VALUES (?, ?, ?)", (uid, day, sub))
        self.conn.commit()

    def get_schedule(self, uid, day):
        self.cursor.execute("SELECT subject FROM schedule WHERE user_id = ? AND day = ?", (uid, day))
        return self.cursor.fetchall()

    def add_task(self, uid, cat, title, date, time):
        self.cursor.execute("INSERT INTO tasks (user_id, category, title, date, time) VALUES (?, ?, ?, ?, ?)", 
                           (uid, cat, title, date, time))
        self.conn.commit()

    def delete_task(self, task_id, user_id):
        self.cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        self.conn.commit()

db = Database()