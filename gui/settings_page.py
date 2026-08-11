from PySide6.QtWidgets import (
    QWidget, QLabel, QComboBox, QCheckBox, QPushButton,
    QVBoxLayout, QFileDialog
)
from PySide6.QtCore import Qt
from core.auth import get_public_ip
import os, subprocess

class SettingsPage(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(40, 30, 40, 30)
        self.setLayout(layout)

        layout.addWidget(QLabel("Оперативная память:"))
        self.memory_combo = QComboBox()
        self.memory_combo.addItems(["авто", "1G", "2G", "3G", "4G", "6G", "8G"])
        self.memory_combo.setCurrentText(self.parent.config.get("memory", "авто"))
        self.memory_combo.currentTextChanged.connect(self.on_memory_changed)
        self.memory_combo.setStyleSheet("background: rgba(40,30,20,0.5); border: 1px solid #6b4a2b; color: #f0d080;")
        layout.addWidget(self.memory_combo)

        self.fullscreen_check = QCheckBox("Полноэкранный режим")
        self.fullscreen_check.setStyleSheet("color: #c0a080;")
        self.fullscreen_check.setChecked(self.parent.config.get("fullscreen", False))
        self.fullscreen_check.stateChanged.connect(self.on_fullscreen_changed)
        layout.addWidget(self.fullscreen_check)

        self.auto_ip_check = QCheckBox("Авто-вход по IP (без кода)")
        self.auto_ip_check.setStyleSheet("color: #c0a080;")
        self.auto_ip_check.setChecked(self.parent.config.get("auto_login_ip", True))
        self.auto_ip_check.stateChanged.connect(self.on_auto_ip_changed)
        layout.addWidget(self.auto_ip_check)

        self.discord_check = QCheckBox("Discord Rich Presence")
        self.discord_check.setStyleSheet("color: #c0a080;")
        self.discord_check.setChecked(self.parent.config.get("discord_rpc", False))
        self.discord_check.stateChanged.connect(self.on_discord_changed)
        layout.addWidget(self.discord_check)

        current_ip = get_public_ip()
        ip_label = QLabel(f"Текущий IP: {current_ip if current_ip else 'не определён'}")
        ip_label.setStyleSheet("color: #c0a080;")
        layout.addWidget(ip_label)

        layout.addWidget(QLabel("Папка установки:"))
        self.path_label = QLabel(self.parent.config.get("install_path", "C:\\gcl"))
        self.path_label.setStyleSheet("color: #f0d080;")
        layout.addWidget(self.path_label)

        btn_change_path = QPushButton("Сменить место установки GoidaCraft")
        btn_change_path.setStyleSheet("background: #4a3520; color: #f0d080; border: 1px solid #8b5a2b;")
        btn_change_path.clicked.connect(self.change_path)
        layout.addWidget(btn_change_path)

        btn_open_folder = QPushButton("Открыть папку игры GoidaCraft")
        btn_open_folder.setStyleSheet("background: #4a3520; color: #f0d080; border: 1px solid #8b5a2b;")
        btn_open_folder.clicked.connect(self.open_folder)
        layout.addWidget(btn_open_folder)

        layout.addStretch()

    def on_memory_changed(self, text):
        self.parent.config.set("memory", text)

    def on_fullscreen_changed(self, state):
        self.parent.config.set("fullscreen", state == Qt.CheckState.Checked)

    def on_auto_ip_changed(self, state):
        self.parent.config.set("auto_login_ip", state == Qt.CheckState.Checked)

    def on_discord_changed(self, state):
        self.parent.config.set("discord_rpc", state == Qt.CheckState.Checked)
        if state == Qt.CheckState.Checked:
            self.parent.start_discord_rpc()
        else:
            self.parent.stop_discord_rpc()

    def change_path(self):
        dir = QFileDialog.getExistingDirectory(self, "Выберите папку для установки")
        if dir:
            self.path_label.setText(dir)
            self.parent.config.set("install_path", dir)

    def open_folder(self):
        path = self.parent.config.get("install_path", "C:\\gcl")
        subprocess.Popen(f'explorer "{path}"')