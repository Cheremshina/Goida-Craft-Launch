from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from core.auth import request_code, verify_code

class LoginPage(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.setObjectName("loginPage")
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(40, 30, 40, 30)
        self.setLayout(layout)

        title = QLabel("GoidaCraft v3.1.3")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #d4a017;")
        layout.addWidget(title)

        subtitle = QLabel(
            '<a href="https://t.me/Goida_login_bot" style="color: #e8a317; text-decoration: none; font-size: 16px;">'
            'Вход через Telegram</a>'
        )
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setOpenExternalLinks(True)
        subtitle.setStyleSheet("font-size: 16px;")
        layout.addWidget(subtitle)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Имя пользователя")
        self.username_input.setStyleSheet("padding: 12px; border-radius: 8px; font-size: 14px; background: rgba(40,30,20,0.5); border: 1px solid #6b4a2b; color: #f0d080;")
        layout.addWidget(self.username_input)

        self.request_btn = QPushButton("Запросить код в Telegram")
        self.request_btn.setStyleSheet("""
            QPushButton {
                background: #4a3520;
                color: #f0d080;
                padding: 12px;
                border-radius: 8px;
                font-weight: bold;
                border: 1px solid #8b5a2b;
            }
            QPushButton:hover {
                background: #5a4028;
                border-color: #d4a017;
            }
            QPushButton:disabled {
                background: #2a1a0e;
                color: #6b4a2b;
            }
        """)
        self.request_btn.clicked.connect(self.request_code)
        layout.addWidget(self.request_btn)

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Код из Telegram")
        self.code_input.setStyleSheet("padding: 12px; border-radius: 8px; font-size: 14px; background: rgba(40,30,20,0.5); border: 1px solid #6b4a2b; color: #f0d080;")
        self.code_input.setMaxLength(6)
        layout.addWidget(self.code_input)

        self.login_btn = QPushButton("Войти")
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #d4a017, stop:1 #b8860b);
                color: #2b1a0e;
                padding: 14px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #e8b830, stop:1 #c8960a);
            }
        """)
        self.login_btn.clicked.connect(self.do_login)
        layout.addWidget(self.login_btn)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #ff6644; font-weight: bold;")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.hide()
        layout.addWidget(self.error_label)

        self.cooldown_timer = QTimer()
        self.cooldown_timer.timeout.connect(self.reset_request_btn)
        self.cooldown_seconds = 0

    def request_code(self):
        username = self.username_input.text().strip()
        if not username:
            self.show_error("Введите имя пользователя")
            return
        self.request_btn.setEnabled(False)
        self.request_btn.setText("Отправка...")
        success, msg = request_code(username)
        if success:
            self.show_error("")
            QMessageBox.information(self, "Успех", "Код отправлен в Telegram!")
            self.cooldown_seconds = 30
            self.request_btn.setText(f"Повторить через {self.cooldown_seconds}с")
            self.cooldown_timer.start(1000)
        else:
            self.show_error(msg)
            self.request_btn.setEnabled(True)
            self.request_btn.setText("Запросить код в Telegram")

    def reset_request_btn(self):
        self.cooldown_seconds -= 1
        if self.cooldown_seconds <= 0:
            self.cooldown_timer.stop()
            self.request_btn.setEnabled(True)
            self.request_btn.setText("Запросить код в Telegram")
        else:
            self.request_btn.setText(f"Повторить через {self.cooldown_seconds}с")

    def do_login(self):
        username = self.username_input.text().strip()
        code = self.code_input.text().strip()
        if not username or not code:
            self.show_error("Заполните все поля")
            return
        if len(code) != 6:
            self.show_error("Код должен состоять из 6 цифр")
            return

        success, token, uuid, role = verify_code(username, code)
        if success:
            self.parent.on_login_success(username, token, uuid, role)
        else:
            self.show_error("Неверный или просроченный код")

    def show_error(self, msg):
        if msg:
            self.error_label.setText(msg)
            self.error_label.show()
        else:
            self.error_label.hide()