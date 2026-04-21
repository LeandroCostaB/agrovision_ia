import os
from .config import config

class CaptureStore:
    def __init__(self):
        self.save_dir = config.SAVE_DIR
        os.makedirs(self.save_dir, exist_ok=True)

    def get_full_path(self, filename: str):
        return os.path.join(self.save_dir, filename)

    def get_static_path(self, filename: str):
        return f"/static/captures/{filename}"

capture_store = CaptureStore()
