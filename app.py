from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from ultralytics import YOLO
import cv2

app = FastAPI()

# Carrega o modelo
model = YOLO("yolo11n.pt")

# Captura da câmera (0 = webcam)
camera = cv2.VideoCapture(0)


def gerar_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break

        # YOLO detectando
        results = model(frame)

        # Desenha as caixas
        annotated_frame = results[0].plot()

        # Converte para JPEG
        _, buffer = cv2.imencode(".jpg", annotated_frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h1>AgroVision com Câmera 🎥</h1>
    <img src="/video">
    """


@app.get("/video")
def video():
    return StreamingResponse(gerar_frames(),
                            media_type="multipart/x-mixed-replace; boundary=frame")