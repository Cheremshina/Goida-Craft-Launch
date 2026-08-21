from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QFrame
from PySide6.QtCore import Qt

class InfoPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("infoPage")
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 30, 40, 30)
        self.setLayout(layout)

        # Заголовок
        title = QLabel("О проекте")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #d4a017;")
        layout.addWidget(title)

        # Версия
        version = QLabel("Версия: 1.0.0")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("font-size: 16px; color: #f0d080;")
        layout.addWidget(version)

        # Описание
        desc = QLabel(
            "Лаунчер для проекта GoidaCraft.\n"
        )
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignCenter)
        desc.setStyleSheet("font-size: 14px; color: #c0a080;")
        layout.addWidget(desc)

        # Разделитель
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("background-color: #6b4a2b;")
        layout.addWidget(separator)

        # Ссылки
        links_layout = QVBoxLayout()
        links_layout.setSpacing(10)

        support_label = QLabel(
            '<a href="https://boosty.to/yeba_dev_tim" style="color: #d4a017; text-decoration: none; font-size: 14px;">'
            '💛 Поддержать проект на Boosty</a>'
        )
        support_label.setOpenExternalLinks(True)
        support_label.setAlignment(Qt.AlignCenter)
        links_layout.addWidget(support_label)

        order_label = QLabel(
            '<a href="https://www.donationalerts.com/r/arane" style="color: #d4a017; text-decoration: none; font-size: 14px;">'
            '💻 Заказать приложения / услуги</a>'
        )
        order_label.setOpenExternalLinks(True)
        order_label.setAlignment(Qt.AlignCenter)
        links_layout.addWidget(order_label)

        layout.addLayout(links_layout)

        # Футер
        footer = QLabel("© 2026 GoidaCraft Team. Все права защищены.")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #8b7a5a; font-size: 12px;")
        layout.addWidget(footer)