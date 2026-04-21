import os
import cv2
import time
import uuid
import threading
from datetime import datetime
from collections import defaultdict
from ultralytics import YOLO
from .config import config
from .event_repository import event_repo
from .capture_store import capture_store

class VideoMonitor:
    def __init__(self):
        self.model = YOLO(config.MODEL_PATH)
        self.last_frame = None
        self.last_frame_lock = threading.Lock()
        self.running = False
        self.online = False
        self.connected = False
        
        self.detection_state = defaultdict(int)
        self.last_alert_time = defaultdict(lambda: 0.0)

    def start(self):
        if not self.running:
            self.running = True
            thread = threading.Thread(target=self._process_stream, daemon=True)
            thread.start()

    def _should_alert(self, label: str):
        now = time.time()
        return (now - self.last_alert_time[label]) > config.ALERT_COOLDOWN_SECONDS

    def _draw_box(self, frame, x1, y1, x2, y2, label, conf):
        text = f"{label} {conf:.2f}"
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(
            frame,
            text,
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

    def _process_stream(self):
        while self.running:
            cap = cv2.VideoCapture(config.CAMERA_SOURCE)
            
            if not cap.isOpened():
                self.online = False
                self.connected = False
                print(f"Erro ao abrir câmera {config.CAMERA_SOURCE}. Tentando novamente em {config.CAMERA_RECONNECT_SECONDS}s...")
                time.sleep(config.CAMERA_RECONNECT_SECONDS)
                continue

            self.online = True
            self.connected = True
            print("Câmera iniciada com sucesso.")

            while self.running:
                ok, frame = cap.read()
                if not ok:
                    self.connected = False
                    print("Conexão com a câmera perdida.")
                    break

                self.connected = True
                
                # Predição
                results = self.model(frame, conf=config.CONFIDENCE_THRESHOLD, verbose=False)
                
                found_labels_in_frame = set()
                best_conf_by_label = {}

                for result in results:
                    boxes = result.boxes
                    if boxes is None:
                        continue

                    for box in boxes:
                        cls_id = int(box.cls[0].item())
                        conf = float(box.conf[0].item())
                        label = self.model.names[cls_id]

                        if label not in config.TARGET_CLASSES:
                            continue

                        found_labels_in_frame.add(label)
                        if label not in best_conf_by_label or conf > best_conf_by_label[label]:
                            best_conf_by_label[label] = conf

                        x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                        self._draw_box(frame, x1, y1, x2, y2, label, conf)

                # Gerenciamento de Alertas
                for label in config.TARGET_CLASSES:
                    if label in found_labels_in_frame:
                        self.detection_state[label] += 1
                    else:
                        self.detection_state[label] = 0

                for label in found_labels_in_frame:
                    if self.detection_state[label] >= config.MIN_CONSECUTIVE_FRAMES and self._should_alert(label):
                        event_id = str(uuid.uuid4())[:8]
                        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{label}_{event_id}.jpg"
                        filepath = capture_store.get_full_path(filename)

                        cv2.imwrite(filepath, frame)
                        image_path = capture_store.get_static_path(filename)

                        confidence = best_conf_by_label.get(label, 0.0)
                        event_repo.save_event(event_id, label, confidence, image_path)

                        self.last_alert_time[label] = time.time()
                        print(f"[ALERTA] {label} detectado. Evidência salva em {filepath}")

                with self.last_frame_lock:
                    self.last_frame = frame.copy()

                time.sleep(0.05)
            
            cap.release()

    def get_frame(self):
        with self.last_frame_lock:
            if self.last_frame is None:
                return None
            return self.last_frame.copy()

    def generate_mjpeg(self):
        while self.running:
            frame = self.get_frame()
            if frame is None:
                time.sleep(0.1)
                continue
            
            _, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(0.1)

video_monitor = VideoMonitor()
