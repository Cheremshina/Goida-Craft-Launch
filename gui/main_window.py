from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow, QStackedWidget, QWidget, QVBoxLayout,
    QHBoxLayout, QPushButton, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from .login_page import LoginPage
from .profile_page import ProfilePage
from .settings_page import SettingsPage
from .main_page import MainPage
from .info_page import InfoPage
from core.config import Config
from core.auth import get_public_ip, check_status, send_heartbeat, get_online_list
import sys
import os

try:
    from pypresence import Presence
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False

class LauncherWindow(QMainWindow):
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.username = None
        self.token = None
        self.rpc = None
        self.heartbeat_timer = QTimer()
        self.heartbeat_timer.timeout.connect(self.do_heartbeat)

        if not self.config.get("install_path"):
            self.config.set("install_path", "C:\\gcl")

        self.setWindowTitle("GoidaCraft")
        self.setWindowIcon(QIcon("assets/goida.png"))
        self.setFixedSize(1000, 700)
        self.setStyleSheet(self.load_styles())

        main_widget = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(80)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(10)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setAlignment(Qt.AlignTop)
        self.sidebar.setLayout(sidebar_layout)
        main_layout.addWidget(self.sidebar)

        self.btn_main = self.create_sidebar_button("🏠", "Главная")
        self.btn_profile = self.create_sidebar_button("👤", "Профиль")
        self.btn_settings = self.create_sidebar_button("⚙", "Настройки")
        self.btn_info = self.create_sidebar_button("ℹ️", "О проекте")
        self.btn_logout = self.create_sidebar_button("🚪", "Выйти")

        sidebar_layout.addWidget(self.btn_main)
        sidebar_layout.addWidget(self.btn_profile)
        sidebar_layout.addWidget(self.btn_settings)
        sidebar_layout.addWidget(self.btn_info)
        sidebar_layout.addStretch()
        sidebar_layout.addWidget(self.btn_logout)

        self.btn_main.clicked.connect(self.show_main)
        self.btn_profile.clicked.connect(self.show_profile)
        self.btn_settings.clicked.connect(self.show_settings)
        self.btn_info.clicked.connect(self.show_info)
        self.btn_logout.clicked.connect(self.close)

        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        self.login_page = LoginPage(self)
        self.main_page = MainPage(self)
        self.profile_page = ProfilePage(self)
        self.settings_page = SettingsPage(self)
        self.info_page = InfoPage(self)
        self.stack.addWidget(self.info_page)

        self.stack.addWidget(self.login_page)
        self.stack.addWidget(self.main_page)
        self.stack.addWidget(self.profile_page)
        self.stack.addWidget(self.settings_page)

        self.sidebar.hide()
        self.stack.setCurrentWidget(self.login_page)

        self.check_auto_login()

    def create_sidebar_button(self, icon_text, tooltip):
        btn = QPushButton(icon_text)
        btn.setToolTip(tooltip)
        btn.setObjectName("sidebarButton")
        btn.setFixedSize(60, 60)
        btn.setCheckable(True)
        return btn

    def load_styles(self):
        base_path = os.path.dirname(os.path.abspath(__file__))
        style_path = os.path.join(base_path, "styles.qss")
        try:
            with open(style_path, "r") as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def check_auto_login(self):
        if not self.config.get("auto_login_ip", True):
            return
        last_ip = self.config.get("last_ip")
        if not last_ip:
            return
        current_ip = get_public_ip()
        if not current_ip:
            return
        if current_ip == last_ip:
            token = self.config.get("access_token")
            username = self.config.get("username")
            if token and username:
                success, role, banned, reason = check_status(username, token)
                if success and not banned:
                    self.username = username
                    self.token = token
                    self.role = role
                    self.start_discord_rpc()
                    self.heartbeat_timer.start(30000)
                    self.show_main()
                    return
        self.stack.setCurrentWidget(self.login_page)

    def on_login_success(self, username, token, uuid, role):
        self.username = username
        self.token = token
        self.role = role
        self.config.set("username", username)
        self.config.set("access_token", token)
        self.config.set("uuid", uuid)
        current_ip = get_public_ip()
        if current_ip:
            self.config.set("last_ip", current_ip)
        self.start_discord_rpc()
        self.heartbeat_timer.start(30000)
        self.show_main()

    def start_discord_rpc(self):
        if not DISCORD_AVAILABLE:
            return
        if not self.config.get("discord_rpc", False):
            return
        try:
            client_id = "1536429165819990016"  # замените на реальный Client ID
            self.rpc = Presence(client_id)
            self.rpc.connect()
            self.rpc.update(
                state=f"Ник: {self.username}",
                details="Играет в GoidaCraft",
                large_image="goida",
                large_text="GoidaCraft",
                small_image="small_icon",
                small_text="Create + Aeronautics"
            )
        except Exception as e:
            print("")

    def stop_discord_rpc(self):
        if self.rpc:
            try:
                self.rpc.clear()
                self.rpc.close()
            except:
                pass
            self.rpc = None

    def do_heartbeat(self):
        if self.username and self.token:
            send_heartbeat(self.username, self.token)

    def show_main(self):
        self.stack.setCurrentWidget(self.main_page)
        self.sidebar.show()
        self.select_sidebar_button(self.btn_main)

    def show_profile(self):
        self.profile_page.update_info(self.username, self.role, self.config.get("uuid"))
        self.stack.setCurrentWidget(self.profile_page)
        self.sidebar.show()
        self.select_sidebar_button(self.btn_profile)

    def show_settings(self):
        self.stack.setCurrentWidget(self.settings_page)
        self.sidebar.show()
        self.select_sidebar_button(self.btn_settings)

    def show_info(self):
        self.stack.setCurrentWidget(self.info_page)
        self.sidebar.show()
        self.select_sidebar_button(self.btn_info)

    def select_sidebar_button(self, selected):
        for btn in [self.btn_main, self.btn_profile, self.btn_settings, self.btn_info]:
            btn.setChecked(btn is selected)

    def closeEvent(self, event):
        self.stop_discord_rpc()
        event.accept()