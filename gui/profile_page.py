from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
import requests
from io import BytesIO


def translate_role(role):
    roles = {
        "admin": "Админ",
        "player": "Игрок",
        "moderator": "Модератор",
        "banned": "Забанен"
    }
    return roles.get(role.lower(), role.capitalize())

class ProfilePage(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(40, 40, 40, 40)
        self.setLayout(layout)

        top_layout = QHBoxLayout()

        self.nick_label = QLabel("Ник: ")
        self.nick_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #f0d080;")
        top_layout.addWidget(self.nick_label)
        top_layout.addStretch()
        layout.addLayout(top_layout)

        self.status_label = QLabel("Статус: ")
        self.status_label.setStyleSheet("font-size: 16px; color: #c0a080;")
        layout.addWidget(self.status_label)

        self.uuid_label = QLabel("UUID: ")
        self.uuid_label.setStyleSheet("font-size: 14px; color: #b8946a;")
        layout.addWidget(self.uuid_label)

        layout.addStretch()

        btn_logout = QPushButton("Выйти из аккаунта")
        btn_logout.setStyleSheet("background: #4a3520; color: #f0d080; border: 1px solid #8b5a2b;")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout)

        btn_change = QPushButton("Сменить аккаунт")
        btn_change.setStyleSheet("background: #4a3520; color: #f0d080; border: 1px solid #8b5a2b;")
        btn_change.clicked.connect(self.switch_account)
        layout.addWidget(btn_change)

    def update_info(self, username, role, uuid):
        self.nick_label.setText(f"Ник: {username}")
        self.status_label.setText(f"Статус: {translate_role(role)}")
        self.uuid_label.setText(f"UUID: {uuid}")

    def logout(self):
        self.parent.config.set("access_token", None)
        self.parent.config.set("username", None)
        self.parent.config.set("uuid", None)
        self.parent.sidebar.hide()
        self.parent.stack.setCurrentWidget(self.parent.login_page)

    def switch_account(self):
        self.logout()