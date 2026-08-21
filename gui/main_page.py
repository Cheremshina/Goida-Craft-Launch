from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QGridLayout, QApplication, QProgressDialog, QComboBox
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QPixmap, QMovie
from core.launcher import launch_minecraft
from core.downloader import install_minecraft_neoforge, is_neoforge_installed
from core.auth import check_status
from core.updater import check_and_update_build, get_build_info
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

        # ---------- ЗАГОЛОВОК ----------
        title = QLabel("Тихо не спеша заходи на Гойда крафт")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #f0d080;")
        bg_layout.addWidget(title)

        # ---------- ОПИСАНИЕ ----------
        opis = QLabel("GoidaCraft — технологическая сборка на базе мода Create.\n"
                      "Автоматизация, сложные механизмы, поезда, cамолёты \n"
                      "И большие производственные цепочки.\n"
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
                      "\n"
                      "\n"
                      "\n"
                      "\n"
                      "\n"
                      "\n"
                      "\n"
                      "\n"
                      "\n")
        opis.setAlignment(Qt.AlignLeft)
        opis.setStyleSheet("font-size: 20px; color: #c0a080;")
        bg_layout.addWidget(opis)

        # ---------- ВЫБОР СБОРКИ + КНОПКА "ИГРАТЬ" ----------
        play_layout = QHBoxLayout()
        play_layout.setSpacing(20)


        # Кнопка "ИГРАТЬ"
        self.play_btn = QPushButton("▶ ИГРАТЬ")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #d4a017, stop:1 #b8860b);
                color: #2b1a0e;
                padding: 12px 40px;
                border-radius: 12px;
                font-weight: bold;
                font-size: 18px;
                border: 2px solid #f0c060;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                            stop:0 #e8b830, stop:1 #c8960a);
            }
        """)
        self.play_btn.clicked.connect(self.play)
        play_layout.addWidget(self.play_btn)

        # Выбор сборки (ComboBox)
        self.build_combo = QComboBox()
        self.build_combo.addItems(["GoidaSlon", "GoidaBase"])  # начальные названия, можно загрузить с сервера
        self.build_combo.setStyleSheet("""
            QComboBox {
                background: rgba(40, 30, 20, 0.6);
                border: 1px solid #6b4a2b;
                border-radius: 8px;
                padding: 10px 15px;
                color: #f0d080;
                font-size: 14px;
                min-width: 200px;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: url(data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMiIgaGVpZ2h0PSI4Ij48cGF0aCBkPSJNMiAybDQgNCA0LTQiIHN0cm9rZT0iI2YwZDA4MCIgc3Ryb2tlLXdpZHRoPSIyIiBmaWxsPSJub25lIi8+PC9zdmc+);
                width: 12px;
                height: 8px;
            }
            QComboBox QAbstractItemView {
                background: #2a1a0e;
                color: #f0d080;
                selection-background-color: #d4a017;
                border: 1px solid #6b4a2b;
            }
        """)
        play_layout.addWidget(self.build_combo)


        play_layout.addStretch()
        bg_layout.addLayout(play_layout)


        # ---------- ОБНОВЛЕНИЕ СПИСКА СБОРОК И ПРОВЕРКА ----------
        self.build_combo.currentIndexChanged.connect(self.on_build_changed)
        self.current_build = self.build_combo.currentText()
        # Загружаем список сборок с сервера (асинхронно)
        self.load_builds_from_server()

    def load_builds_from_server(self):
        """Запрашивает список сборок с сервера и обновляет ComboBox."""
        try:
            from core.auth import SERVER_URL
            import requests
            resp = requests.get(f"{SERVER_URL}/api/list_builds", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get('success'):
                    builds = data.get('builds', [])
                    if builds:
                        current = self.build_combo.currentText()
                        self.build_combo.clear()
                        for build in builds:
                            self.build_combo.addItem(build['name'])
                        # Восстанавливаем текущий выбор, если он был
                        index = self.build_combo.findText(current)
                        if index >= 0:
                            self.build_combo.setCurrentIndex(index)
        except:
            pass  # если не загрузилось, оставляем дефолтный список


    def on_build_changed(self, index):
        """При смене сборки проверяем обновления."""
        build_name = self.build_combo.currentText()
        client_dir = self.parent.config.get("install_path", "C:\\gcl")
        need_update, version, msg = check_and_update_build(build_name, client_dir)
        if need_update:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Обновление", msg)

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

        build_name = self.build_combo.currentText()
        client_dir = self.parent.config.get("install_path", "C:\\gcl")

        # Проверяем обновление сборки перед запуском
        need_update, version, msg = check_and_update_build(build_name, client_dir)
        if need_update:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Обновление", msg)

        # Далее идёт проверка наличия Neoforge и запуск игры
        # (можете оставить свою логику или вызывать существующий код)
        if not is_neoforge_installed(client_dir):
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
        self.play_btn.setEnabled(False)
        self.play_btn.setText("Установка...")
        self.progress_dialog = QProgressDialog("Установка Minecraft...", "Отмена", 0, 100, self)
        self.progress_dialog.setWindowTitle("Установка")
        self.progress_dialog.setModal(True)
        self.progress_dialog.canceled.connect(self.cancel_install)
        self.install_thread = InstallThread("1.21.1", "21.1.233", client_dir)
        self.install_thread.progress.connect(self.update_progress)
        self.install_thread.finished.connect(self.install_finished)
        self.install_thread.start()

    def update_progress(self, value, message):
        if self.progress_dialog:
            self.progress_dialog.setValue(value)
            self.progress_dialog.setLabelText(message)

    def install_finished(self, success, result):
        if self.progress_dialog:
            self.progress_dialog.close()
        self.play_btn.setEnabled(True)
        self.play_btn.setText("▶ ИГРАТЬ")
        if success:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self, "Успех", f"Версия {result} успешно установлена!")
            client_dir = self.parent.config.get("install_path", "C:\\gcl")
            launch_minecraft(self.parent.config, client_dir)
        else:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.critical(self, "Ошибка", f"Не удалось установить Minecraft:\n{result}")

    def cancel_install(self):
        if self.install_thread and self.install_thread.isRunning():
            self.install_thread.terminate()
            self.install_thread.wait()
        self.play_btn.setEnabled(True)
        self.play_btn.setText("▶ ИГРАТЬ")