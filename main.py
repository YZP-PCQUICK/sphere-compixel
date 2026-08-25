import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from src.navbar import NavBar
from src.compress_page import CompressPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Compixel - 图片压缩工具")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(1000, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8fafc;
            }
        """)

        self.central_widget = QStackedWidget()
        self.setCentralWidget(self.central_widget)

        self.navbar = NavBar()
        self.navbar.switch_page.connect(self.show_page)

        self.compress_page = CompressPage()

        self.central_widget.addWidget(self.compress_page)

        self.show_page("compress")

    def show_page(self, page_name):
        if page_name == "compress":
            self.central_widget.setCurrentWidget(self.compress_page)
            self.setWindowTitle("Compixel - 图片压缩")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    palette = app.palette()
    palette.setColor(palette.ColorRole.Window, Qt.GlobalColor.white)
    palette.setColor(palette.ColorRole.WindowText, Qt.GlobalColor.black)
    palette.setColor(palette.ColorRole.Base, Qt.GlobalColor.white)
    palette.setColor(palette.ColorRole.AlternateBase, Qt.GlobalColor.lightGray)
    palette.setColor(palette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
    palette.setColor(palette.ColorRole.ToolTipText, Qt.GlobalColor.black)
    palette.setColor(palette.ColorRole.Text, Qt.GlobalColor.black)
    palette.setColor(palette.ColorRole.Button, Qt.GlobalColor.white)
    palette.setColor(palette.ColorRole.ButtonText, Qt.GlobalColor.black)
    palette.setColor(palette.ColorRole.BrightText, Qt.GlobalColor.red)
    palette.setColor(palette.ColorRole.Link, QColor(0, 102, 204))
    palette.setColor(palette.ColorRole.Highlight, QColor(0, 102, 204))
    palette.setColor(palette.ColorRole.HighlightedText, Qt.GlobalColor.white)
    app.setPalette(palette)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())
