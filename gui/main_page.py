from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QGridLayout, QApplication, QProgressDialog
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QPixmap, QMovie
from core.launcher import launch_minecraft
from core.downloader import install_minecraft_neoforge, is_neoforge_installed
from core.auth import check_status
import os

# ---------- ПОТОК ДЛЯ УСТАНОВКИ ----------
class InstallThread(QThread):
    progress = Signal(int, str)
    finished = Signal(bool, str)

    def __init__(self, version_id, neoforge_version, install_dir):
        super().__init__()
        self.version_id = version_id
        self.neoforge_version = neoforge_version
        self.install_dir = install_dir

    def run(self):
        try:
            self.progress.emit(0, "Начинаем установку Minecraft...")
            version = install_minecraft_neoforge(self.version_id, self.neoforge_version, self.install_dir)
            self.progress.emit(100, "Установка завершена!")
            self.finished.emit(True, version)
        except Exception as e:
            self.finished.emit(False, str(e))


class MainPage(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.install_thread = None
        self.progress_dialog = None
        self.setObjectName("mainPage")

        # Основной контейнер
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        self.setLayout(main_layout)

        # Фоновый фрейм (с картинкой и анимацией)
        self.background_frame = QFrame()
        self.background_frame.setObjectName("mainBackground")
        main_layout.addWidget(self.background_frame)

        bg_layout = QVBoxLayout()
        bg_layout.setContentsMargins(30, 20, 30, 20)
        bg_layout.setSpacing(15)
        self.background_frame.setLayout(bg_layout)

        # ---------- МЕНЮ ----------
        menu_layout = QHBoxLayout()
        menu_layout.setSpacing(25)

        logo = QLabel("ГОЙДАКРАФТ")
        logo.setStyleSheet("font-size: 22px; font-weight: bold; color: #d4a017;")
        menu_layout.addWidget(logo)

        menu_layout.addStretch()
        bg_layout.addLayout(menu_layout)

        # ---------- ЗАГОЛОВОК ----------
        title = QLabel("Тихо не спеша заходи на Гойда крафт\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n"
                       "\n")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #f0d080;")
        bg_layout.addWidget(title)

        # ---------- КНОПКА "ИГРАТЬ" ----------
        self.play_btn = QPushButton("▶ ИГРАТЬ")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #d4a017, stop:1 #b8860b);
                color: #2b1a0e;
                padding: 18px 50px;
                border-radius: 12px;
                font-weight: bold;
                font-size: 20px;
                border: 2px solid #f0c060;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #e8b830, stop:1 #c8960a);
            }
        """)
        self.play_btn.clicked.connect(self.play)
        bg_layout.addWidget(self.play_btn, alignment=Qt.AlignLeft)

        bg_layout.addStretch()

    def create_server_frame(self, address, description):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: rgba(40, 30, 20, 0.6);
                border-radius: 10px;
                padding: 15px;
                border: 1px solid #6b4a2b;
            }
        """)
        layout = QVBoxLayout()
        layout.setSpacing(8)

        addr_label = QLabel(address)
        addr_label.setStyleSheet("color: #d4a017; font-weight: bold; font-size: 16px; font-family: monospace;")
        layout.addWidget(addr_label)

        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #c0a080; font-size: 12px;")
        layout.addWidget(desc_label)

        copy_btn = QPushButton("СКОПИРОВАТЬ АДРЕС")
        copy_btn.setStyleSheet("""
            QPushButton {
                background: #4a3520;
                color: #f0d080;
                padding: 6px;
                border-radius: 5px;
                border: 1px solid #8b5a2b;
                font-size: 11px;
            }
            QPushButton:hover {
                background: #5a4028;
            }
        """)
        copy_btn.clicked.connect(lambda: self.copy_to_clipboard(address))
        layout.addWidget(copy_btn)

        frame.setLayout(layout)
        return frame

    def create_tariff_card(self, title, price, description):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background: rgba(40, 30, 20, 0.7);
                border-radius: 10px;
                padding: 12px;
                border: 1px solid #6b4a2b;
            }
        """)
        layout = QVBoxLayout()
        layout.setSpacing(5)

        title_label = QLabel(title)
        title_label.setStyleSheet("color: #d4a017; font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)

        price_label = QLabel(price)
        price_label.setStyleSheet("color: #f0c060; font-weight: bold; font-size: 20px;")
        layout.addWidget(price_label)

        desc_label = QLabel(description)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("color: #c0a080; font-size: 11px;")
        layout.addWidget(desc_label)

        frame.setLayout(layout)
        return frame

    def copy_to_clipboard(self, text):
        clipboard = QApplication.clipboard()
        clipboard.setText(text)

    def play(self):
        # Проверка бана
        username = self.parent.config.get("username")
        token = self.parent.config.get("access_token")
        if username and token:
            success, role, banned, reason = check_status(username, token)
            if banned:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.critical(self, "Доступ запрещён", f"Вы забанены.\nПричина: {reason}")
                return

        # Проверка наличия установленной версии
        client_dir = self.parent.config.get("install_path", "C:\\gcl")
        if not is_neoforge_installed(client_dir):
            from PySide6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                self,
                "Установка Minecraft",
                "Версия Minecraft с Neoforge не найдена. Установить сейчас?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.install_version(client_dir)
            return
        else:
            launch_minecraft(self.parent.config, client_dir)

    def install_version(self, client_dir):
        # Блокируем кнопку, чтобы избежать повторных нажатий
        self.play_btn.setEnabled(False)
        self.play_btn.setText("Установка...")

        # Создаём диалог прогресса
        self.progress_dialog = QProgressDialog("Установка Minecraft...", "Отмена", 0, 100, self)
        self.progress_dialog.setWindowTitle("Установка")
        self.progress_dialog.setModal(True)
        self.progress_dialog.canceled.connect(self.cancel_install)

        # Создаём и запускаем поток установки
        self.install_thread = InstallThread("1.21.1", "21.1.233", client_dir)
        self.install_thread.progress.connect(self.update_progress)
        self.install_thread.finished.connect(self.install_finished)
        self.install_thread.start()

    def update_progress(self, value, message):
        if self.progress_dialog:
            self.progress_dialog.setValue(value)
            self.progress_dialog.setLabelText(message)

    def install_finished(self, success, result):
        # Закрываем диалог, разблокируем кнопку
        if self.progress_dialog:
            self.progress_dialog.close()
        self.play_btn.setEnabled(True)
        self.play_btn.setText("▶ ИГРАТЬ")

        if success:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Успех", f"Версия {result} успешно установлена!")
            # Запускаем игру
            client_dir = self.parent.config.get("install_path", "C:\\gcl")
            launch_minecraft(self.parent.config, client_dir)
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", f"Не удалось установить Minecraft:\n{result}")

    def cancel_install(self):
        if self.install_thread and self.install_thread.isRunning():
            # Поток невозможно прервать корректно, но мы можем попытаться завершить его.
            # Лучше просто завершить поток (это небезопасно, но для простоты – допустимо)
            self.install_thread.terminate()
            self.install_thread.wait()
        self.play_btn.setEnabled(True)
        self.play_btn.setText("▶ ИГРАТЬ")