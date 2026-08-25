from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont, QIcon


class NavBar(QWidget):
    switch_page = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setStyleSheet("""
            NavBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e2e8f0;
                padding: 0 24px;
                height: 64px;
            }
        """)

        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)

        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(12)
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        logo_label = QLabel("Compixel")
        logo_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        logo_label.setStyleSheet("""
            color: #1e293b;
        """)

        logo_accent = QLabel("")
        logo_accent.setFixedSize(4, 24)
        logo_accent.setStyleSheet("""
            background-color: #3b82f6;
            border-radius: 2px;
        """)

        logo_layout.addWidget(logo_label)
        logo_layout.addWidget(logo_accent)

        nav_items = QHBoxLayout()
        nav_items.setSpacing(0)
        nav_items.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        self.compress_btn = QPushButton("图片压缩")
        self.compress_btn.setFixedHeight(40)
        self.compress_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 0 24px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
        """)
        self.compress_btn.clicked.connect(lambda: self.switch_page.emit("compress"))

        nav_items.addWidget(self.compress_btn)

        spacer = QWidget()
        spacer.setSizePolicy(
            spacer.sizePolicy().Policy.Expanding,
            spacer.sizePolicy().Policy.Preferred
        )

        layout.addLayout(logo_layout)
        layout.addWidget(spacer)
        layout.addLayout(nav_items)
