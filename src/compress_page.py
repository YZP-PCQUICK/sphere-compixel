import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog,
    QLineEdit, QLabel, QScrollArea, QFrame, QProgressBar,
    QCheckBox, QSplitter, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QPixmap, QFont, QColor
from src.compressor import ImageCompressor


class UnitPopup(QWidget):
    selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        container = QFrame(self)
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }
        """)

        shadow = QGraphicsDropShadowEffect(container)
        shadow.setBlurRadius(16)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setSpacing(4)
        layout.setContentsMargins(6, 6, 6, 6)

        self.kb_btn = QPushButton("KB")
        self.mb_btn = QPushButton("MB")
        for btn in (self.kb_btn, self.mb_btn):
            btn.setFixedHeight(32)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: 500;
                    color: #475569;
                }
                QPushButton:hover {
                    background-color: #eff6ff;
                    color: #3b82f6;
                }
            """)
            layout.addWidget(btn)

        self.kb_btn.clicked.connect(lambda: self.select("KB"))
        self.mb_btn.clicked.connect(lambda: self.select("MB"))

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(container)

    def select(self, value):
        self.selected.emit(value)
        self.close()

    def show_at(self, pos):
        self.move(pos)
        self.show()


class UnitSelector(QPushButton):
    value_changed = pyqtSignal(str)

    def __init__(self, current_value="KB", parent=None):
        super().__init__(parent)
        self.setText(f"{current_value}  ▼")
        self.setFixedWidth(70)
        self.setStyleSheet("""
            QPushButton {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 8px;
                font-size: 14px;
                font-weight: 500;
                color: #475569;
                text-align: center;
            }
            QPushButton:hover {
                border-color: #cbd5e1;
                background-color: #f1f5f9;
            }
            QPushButton:pressed {
                background-color: #e2e8f0;
            }
        """)
        self.popup = UnitPopup(self)
        self.popup.selected.connect(self.set_value)
        self.clicked.connect(self.show_popup)

    def show_popup(self):
        self.popup.show_at(self.mapToGlobal(self.rect().bottomLeft()))

    def set_value(self, value):
        self.setText(f"{value}  ▼")
        self.value_changed.emit(value)

    def current_text(self):
        return self.text().replace("  ▼", "")


class ImagePreview(QWidget):
    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            ImagePreview {
                background-color: #f8fafc;
                border-radius: 12px;
                overflow: hidden;
                border: 1px solid #e2e8f0;
            }
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet("""
            QLabel {
                background-color: transparent;
            }
        """)
        layout.addWidget(self.label)

        if pixmap:
            self.set_pixmap(pixmap)

    def set_pixmap(self, pixmap):
        if pixmap.isNull():
            return
        self.original_pixmap = pixmap
        self.update_preview()

    def update_preview(self):
        if hasattr(self, 'original_pixmap'):
            size = self.size()
            scaled = self.original_pixmap.scaled(
                size.width() - 20, size.height() - 20,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.label.setPixmap(scaled)

    def resizeEvent(self, event):
        self.update_preview()
        super().resizeEvent(event)


class ImageItem(QFrame):
    delete_requested = pyqtSignal(object)

    def __init__(self, file_path, parent=None):
        super().__init__(parent)
        self.file_path = file_path
        self.compressed_path = None
        self.target_size = 100
        self.target_unit = "KB"
        self.is_compressing = False
        self.compressed = False

        self.setStyleSheet("""
            ImageItem {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 16px;
                padding: 20px;
                margin-bottom: 16px;
            }
            ImageItem:hover {
                border-color: #93c5fd;
                box-shadow: 0 8px 25px rgba(59, 130, 246, 0.08);
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(16)
        self.setLayout(layout)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        file_name = os.path.basename(file_path)
        name_label = QLabel(file_name)
        name_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Medium))
        name_label.setStyleSheet("color: #1e293b;")
        name_label.setMaximumWidth(350)
        name_label.setToolTip(file_path)

        size = os.path.getsize(file_path)
        size_label = QLabel(self.format_size(size))
        size_label.setFont(QFont("Segoe UI", 13))
        size_label.setStyleSheet("color: #64748b;")

        self.checkbox = QCheckBox()
        self.checkbox.setStyleSheet("""
            QCheckBox {
                width: 20px;
                height: 20px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #e2e8f0;
                border-radius: 6px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #3b82f6;
                border-color: #3b82f6;
            }
        """)

        delete_btn = QPushButton("删除")
        delete_btn.setFixedSize(64, 36)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f8fafc;
                color: #94a3b8;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #fee2e2;
                color: #dc2626;
                border-color: #fecaca;
            }
        """)
        delete_btn.clicked.connect(lambda: self.delete_requested.emit(self))

        top_row.addWidget(self.checkbox)
        top_row.addWidget(name_label)
        top_row.addWidget(size_label)

        spacer = QWidget()
        spacer.setSizePolicy(
            spacer.sizePolicy().Policy.Expanding,
            spacer.sizePolicy().Policy.Preferred
        )
        top_row.addWidget(spacer)
        top_row.addWidget(delete_btn)

        preview_splitter = QSplitter(Qt.Orientation.Horizontal)
        preview_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #e2e8f0;
                width: 3px;
                margin: 0 12px;
                border-radius: 2px;
            }
        """)

        self.original_preview = ImagePreview(QPixmap(file_path))
        self.original_preview.setMinimumHeight(180)
        preview_splitter.addWidget(self.original_preview)

        arrow_label = QLabel("→")
        arrow_label.setFont(QFont("Segoe UI", 24))
        arrow_label.setStyleSheet("color: #bfdbfe;")
        arrow_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arrow_label.setFixedWidth(48)
        preview_splitter.addWidget(arrow_label)

        self.compressed_preview = ImagePreview(None)
        self.compressed_preview.setMinimumHeight(180)
        preview_splitter.addWidget(self.compressed_preview)

        settings_row = QHBoxLayout()
        settings_row.setSpacing(16)

        size_input = QLineEdit(str(self.target_size))
        size_input.setFixedWidth(70)
        size_input.setStyleSheet("""
            QLineEdit {
                background-color: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 14px;
                font-weight: 500;
                color: #475569;
            }
            QLineEdit:focus {
                border-color: #3b82f6;
                background-color: #ffffff;
            }
        """)
        size_input.textChanged.connect(self.on_size_changed)

        unit_combo = UnitSelector(self.target_unit)
        unit_combo.value_changed.connect(self.on_unit_changed)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #e2e8f0;
                border-radius: 4px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #3b82f6;
                border-radius: 4px;
            }
        """)
        self.progress_bar.hide()

        self.compress_btn = QPushButton("压缩")
        self.compress_btn.setFixedSize(80, 40)
        self.compress_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
            QPushButton:disabled {
                background-color: #94a3b8;
            }
        """)
        self.compress_btn.clicked.connect(self.start_compress)

        self.download_btn = QPushButton("下载")
        self.download_btn.setFixedSize(80, 40)
        self.download_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        self.download_btn.clicked.connect(self.download_compressed)
        self.download_btn.hide()

        settings_row.addWidget(QLabel("目标大小:"))
        settings_row.addWidget(size_input)
        settings_row.addWidget(unit_combo)
        settings_row.addWidget(self.progress_bar)

        spacer2 = QWidget()
        spacer2.setSizePolicy(
            spacer2.sizePolicy().Policy.Expanding,
            spacer2.sizePolicy().Policy.Preferred
        )
        settings_row.addWidget(spacer2)
        settings_row.addWidget(self.compress_btn)
        settings_row.addWidget(self.download_btn)

        layout.addLayout(top_row)
        layout.addWidget(preview_splitter)
        layout.addLayout(settings_row)

    def on_size_changed(self, text):
        try:
            self.target_size = max(1, int(text))
        except ValueError:
            self.target_size = 100

    def on_unit_changed(self, text):
        self.target_unit = text

    def format_size(self, bytes_size):
        if bytes_size < 1024:
            return f"{bytes_size} B"
        elif bytes_size < 1024 * 1024:
            return f"{bytes_size / 1024:.1f} KB"
        else:
            return f"{bytes_size / (1024 * 1024):.2f} MB"

    def start_compress(self):
        if self.is_compressing:
            return

        self.is_compressing = True
        self.compress_btn.setText("压缩中...")
        self.compress_btn.setEnabled(False)
        self.progress_bar.show()
        self.progress_bar.setValue(0)

        target_bytes = self.target_size * (1024 if self.target_unit == "KB" else 1024 * 1024)

        self.thread = QThread()
        self.compressor = ImageCompressor(self.file_path, target_bytes)
        self.compressor.moveToThread(self.thread)

        self.compressor.progress.connect(self.on_progress)
        self.compressor.completed.connect(self.on_completed)
        self.compressor.error.connect(self.on_error)

        self.thread.started.connect(self.compressor.compress)
        self.thread.start()

    def on_progress(self, value):
        self.progress_bar.setValue(value)

    def on_completed(self, output_path):
        self.compressed_path = output_path
        self.compressed = True
        self.is_compressing = False
        self.compress_btn.setText("已压缩")
        self.compress_btn.setEnabled(True)
        self.progress_bar.setValue(100)
        self.progress_bar.hide()
        self.download_btn.show()

        pixmap = QPixmap(output_path)
        self.compressed_preview.set_pixmap(pixmap)

        self.thread.quit()
        self.thread.wait()

    def on_error(self, error_msg):
        self.is_compressing = False
        self.compress_btn.setText("压缩")
        self.compress_btn.setEnabled(True)
        self.progress_bar.hide()
        print(f"压缩错误: {error_msg}")

        self.thread.quit()
        self.thread.wait()

    def download_compressed(self):
        if not self.compressed_path:
            return

        file_name = os.path.basename(self.compressed_path)
        save_path, _ = QFileDialog.getSaveFileName(
            self, "保存压缩后的图片", file_name,
            "图片文件 (*.jpg *.jpeg *.png)"
        )

        if save_path:
            try:
                import shutil
                shutil.copy2(self.compressed_path, save_path)
            except Exception as e:
                print(f"保存失败: {e}")

    def set_target_settings(self, size, unit):
        self.target_size = size
        self.target_unit = unit

        for widget in self.findChildren(QLineEdit):
            widget.setText(str(size))
        for widget in self.findChildren(UnitSelector):
            widget.set_value(unit)


class CompressPage(QWidget):
    def __init__(self):
        super().__init__()
        self.image_items = []

        self.setStyleSheet("""
            CompressPage {
                background-color: #f8fafc;
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(24)
        layout.setContentsMargins(24, 24, 24, 24)
        self.setLayout(layout)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        upload_btn = QPushButton("上传图片")
        upload_btn.setFixedSize(130, 44)
        upload_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 10px;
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
        upload_btn.clicked.connect(self.upload_images)

        select_all_checkbox = QCheckBox("全选")
        select_all_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 14px;
                color: #64748b;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #e2e8f0;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #3b82f6;
                border-color: #3b82f6;
            }
        """)
        select_all_checkbox.stateChanged.connect(self.on_select_all)

        batch_delete_btn = QPushButton("批量删除")
        batch_delete_btn.setFixedSize(90, 40)
        batch_delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #f8fafc;
                color: #94a3b8;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #fee2e2;
                color: #dc2626;
                border-color: #fecaca;
            }
        """)
        batch_delete_btn.clicked.connect(self.batch_delete)

        spacer = QWidget()
        spacer.setSizePolicy(
            spacer.sizePolicy().Policy.Expanding,
            spacer.sizePolicy().Policy.Preferred
        )

        header_layout.addWidget(upload_btn)
        header_layout.addWidget(select_all_checkbox)
        header_layout.addWidget(batch_delete_btn)
        header_layout.addWidget(spacer)

        global_settings_layout = QHBoxLayout()
        global_settings_layout.setSpacing(12)

        global_label = QLabel("统一设置:")
        global_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Medium))
        global_label.setStyleSheet("color: #1e293b;")

        global_size_input = QLineEdit("100")
        global_size_input.setFixedWidth(70)
        global_size_input.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 12px;
                font-size: 14px;
                font-weight: 500;
                color: #475569;
            }
            QLineEdit:focus {
                border-color: #3b82f6;
            }
        """)

        global_unit_combo = UnitSelector("KB")
        global_unit_combo.setStyleSheet("""
            QPushButton {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 8px;
                font-size: 14px;
                font-weight: 500;
                color: #475569;
                text-align: center;
            }
            QPushButton:hover {
                border-color: #cbd5e1;
                background-color: #f8fafc;
            }
            QPushButton:pressed {
                background-color: #e2e8f0;
            }
        """)

        apply_btn = QPushButton("应用到全部")
        apply_btn.setFixedSize(110, 40)
        apply_btn.setStyleSheet("""
            QPushButton {
                background-color: #eff6ff;
                color: #3b82f6;
                border: 1px solid #93c5fd;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #dbeafe;
                border-color: #60a5fa;
            }
        """)
        apply_btn.clicked.connect(lambda: self.apply_global_settings(
            int(global_size_input.text()) if global_size_input.text().isdigit() else 100,
            global_unit_combo.current_text()
        ))

        batch_compress_btn = QPushButton("批量压缩")
        batch_compress_btn.setFixedSize(110, 40)
        batch_compress_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
        """)
        batch_compress_btn.clicked.connect(self.batch_compress)

        global_settings_layout.addWidget(global_label)
        global_settings_layout.addWidget(global_size_input)
        global_settings_layout.addWidget(global_unit_combo)
        global_settings_layout.addWidget(apply_btn)
        global_settings_layout.addWidget(batch_compress_btn)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                width: 8px;
                background-color: transparent;
                margin-right: 4px;
            }
            QScrollBar::handle:vertical {
                background-color: #cbd5e1;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #94a3b8;
            }
        """)

        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout()
        self.scroll_layout.setSpacing(0)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_content.setLayout(self.scroll_layout)
        scroll_area.setWidget(self.scroll_content)

        empty_state = QWidget()
        empty_state.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border: 2px dashed #e2e8f0;
                border-radius: 16px;
                padding: 80px 20px;
            }
        """)
        empty_layout = QVBoxLayout()
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.setSpacing(20)

        icon_label = QLabel("🖼️")
        icon_label.setFont(QFont("Segoe UI", 56))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel("上传图片开始压缩")
        title_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Medium))
        title_label.setStyleSheet("color: #1e293b;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel("支持 JPG、PNG、WEBP 等多种格式，支持批量上传")
        desc_label.setFont(QFont("Segoe UI", 15))
        desc_label.setStyleSheet("color: #64748b;")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_layout.addWidget(icon_label)
        empty_layout.addWidget(title_label)
        empty_layout.addWidget(desc_label)
        empty_state.setLayout(empty_layout)

        self.empty_state = empty_state

        self.scroll_layout.addWidget(empty_state)

        layout.addLayout(header_layout)
        layout.addLayout(global_settings_layout)
        layout.addWidget(scroll_area)

    def upload_images(self):
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "选择图片", "",
            "图片文件 (*.jpg *.jpeg *.png *.gif *.bmp *.webp)"
        )

        if not file_paths:
            return

        if self.empty_state:
            self.scroll_layout.removeWidget(self.empty_state)
            self.empty_state.deleteLater()
            self.empty_state = None

        for file_path in file_paths:
            item = ImageItem(file_path)
            item.delete_requested.connect(self.remove_item)
            self.image_items.append(item)
            self.scroll_layout.addWidget(item)

    def remove_item(self, item):
        if item in self.image_items:
            self.image_items.remove(item)
            self.scroll_layout.removeWidget(item)
            item.deleteLater()

            if not self.image_items:
                self.show_empty_state()

    def show_empty_state(self):
        empty_state = QWidget()
        empty_state.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border: 2px dashed #e2e8f0;
                border-radius: 16px;
                padding: 80px 20px;
            }
        """)
        empty_layout = QVBoxLayout()
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.setSpacing(20)

        icon_label = QLabel("🖼️")
        icon_label.setFont(QFont("Segoe UI", 56))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel("上传图片开始压缩")
        title_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Medium))
        title_label.setStyleSheet("color: #1e293b;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel("支持 JPG、PNG、WEBP 等多种格式，支持批量上传")
        desc_label.setFont(QFont("Segoe UI", 15))
        desc_label.setStyleSheet("color: #64748b;")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        empty_layout.addWidget(icon_label)
        empty_layout.addWidget(title_label)
        empty_layout.addWidget(desc_label)
        empty_state.setLayout(empty_layout)

        self.empty_state = empty_state
        self.scroll_layout.addWidget(empty_state)

    def on_select_all(self, state):
        checked = state == Qt.CheckState.Checked.value
        for item in self.image_items:
            item.checkbox.setChecked(checked)

    def batch_delete(self):
        selected_items = [item for item in self.image_items if item.checkbox.isChecked()]
        for item in selected_items:
            self.remove_item(item)

    def apply_global_settings(self, size, unit):
        for item in self.image_items:
            item.set_target_settings(size, unit)

    def batch_compress(self):
        for item in self.image_items:
            if not item.is_compressing and not item.compressed:
                item.start_compress()
