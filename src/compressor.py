import os
import io
from PyQt6.QtCore import QObject, pyqtSignal
from PIL import Image


class ImageCompressor(QObject):
    progress = pyqtSignal(int)
    completed = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, input_path, target_size_bytes):
        super().__init__()
        self.input_path = input_path
        self.target_size_bytes = target_size_bytes

    def compress(self):
        try:
            self.progress.emit(10)

            with Image.open(self.input_path) as img:
                self.progress.emit(20)

                original_format = img.format
                if original_format is None:
                    original_format = "JPEG"

                if original_format.upper() == "PNG" and img.mode in ("RGBA", "LA"):
                    save_format = "PNG"
                    quality_range = (10, 95)
                else:
                    save_format = "JPEG"
                    quality_range = (10, 95)

                self.progress.emit(30)

                original_width, original_height = img.size
                min_dimension = min(original_width, original_height)

                scale_factors = []
                for i in range(10, 0, -1):
                    scale_factors.append(i / 10)

                best_scale = 1.0
                best_quality = 95
                best_buffer = None
                best_size = float('inf')

                self.progress.emit(40)

                for scale in scale_factors:
                    if scale * min_dimension < 100:
                        continue

                    new_width = int(original_width * scale)
                    new_height = int(original_height * scale)

                    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                    for quality in range(95, 5, -5):
                        buffer = io.BytesIO()
                        
                        if save_format == "JPEG":
                            resized.save(buffer, format=save_format, quality=quality, optimize=True)
                        else:
                            resized.save(buffer, format=save_format, optimize=True)

                        buffer_size = buffer.tell()

                        if buffer_size <= self.target_size_bytes:
                            if buffer_size < best_size:
                                best_size = buffer_size
                                best_scale = scale
                                best_quality = quality
                                best_buffer = buffer.getvalue()
                            break

                        if quality <= 10:
                            if buffer_size < best_size:
                                best_size = buffer_size
                                best_scale = scale
                                best_quality = quality
                                best_buffer = buffer.getvalue()

                    progress = 40 + int((1 - scale) * 50)
                    self.progress.emit(min(progress, 85))

                self.progress.emit(90)

                if best_buffer is None:
                    new_width = max(100, int(original_width * 0.1))
                    new_height = max(100, int(original_height * 0.1))
                    resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                    buffer = io.BytesIO()
                    if save_format == "JPEG":
                        resized.save(buffer, format=save_format, quality=10, optimize=True)
                    else:
                        resized.save(buffer, format=save_format, optimize=True)
                    best_buffer = buffer.getvalue()
                    best_scale = new_width / original_width

                self.progress.emit(95)

                base_name = os.path.splitext(os.path.basename(self.input_path))[0]
                output_name = f"{base_name}_compressed.jpg" if save_format == "JPEG" else f"{base_name}_compressed.png"
                output_path = os.path.join(os.path.dirname(self.input_path), output_name)

                with open(output_path, 'wb') as f:
                    f.write(best_buffer)

                self.progress.emit(100)
                self.completed.emit(output_path)

        except Exception as e:
            self.error.emit(str(e))
