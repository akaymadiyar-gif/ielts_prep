import sys
import requests
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QPushButton, QLineEdit, QMessageBox,
)

API = "http://127.0.0.1:8000"


class TeacherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IELTS Prep — преподаватель")
        self.resize(700, 600)

        # Таблица результатов
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Студент", "Раздел", "Балл", "Дата"])
        refresh_button = QPushButton("Обновить результаты")
        refresh_button.clicked.connect(self.load_results)

        # Форма новой карточки Speaking
        self.topic = QLineEdit()
        self.topic.setPlaceholderText("Тема, например Hobby")
        self.card_text = QLineEdit()
        self.card_text.setPlaceholderText("Текст карточки")
        add_button = QPushButton("Добавить карточку")
        add_button.clicked.connect(self.add_card)

        # Расставляем всё сверху вниз
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Результаты студентов"))
        layout.addWidget(self.table)
        layout.addWidget(refresh_button)
        layout.addWidget(QLabel("Новая карточка Speaking"))
        layout.addWidget(self.topic)
        layout.addWidget(self.card_text)
        layout.addWidget(add_button)
        self.setLayout(layout)

        self.load_results()

    def load_results(self):
        try:
            response = requests.get(API + "/admin/results")
        except requests.ConnectionError:
            QMessageBox.warning(self, "Ошибка", "Сервер не запущен")
            return

        results = response.json()
        self.table.setRowCount(len(results))
        for i in range(len(results)):
            for j in range(4):
                self.table.setItem(i, j, QTableWidgetItem(str(results[i][j])))

    def add_card(self):
        data = {"topic": self.topic.text(), "card_text": self.card_text.text()}
        try:
            response = requests.post(API + "/admin/speaking", json=data)
        except requests.ConnectionError:
            QMessageBox.warning(self, "Ошибка", "Сервер не запущен")
            return

        if response.ok:
            QMessageBox.information(self, "Готово", "Карточка добавлена")
            self.topic.clear()
            self.card_text.clear()
        else:
            QMessageBox.warning(self, "Ошибка", "Заполни тему и текст")


app = QApplication(sys.argv)
window = TeacherApp()
window.show()
sys.exit(app.exec_())