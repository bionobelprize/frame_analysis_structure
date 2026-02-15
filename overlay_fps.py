import sys
import socket
import threading
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QPen, QFont

class OverlayWindow(QMainWindow):
    def __init__(self, host='127.0.0.1', port=56789, box_port=56790):
        super().__init__()
        screen = QApplication.primaryScreen().geometry()
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool |
            Qt.WindowTransparentForInput
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(screen)
        # FPS标签
        self.fps_label = QLabel("FPS: --", self)
        self.fps_label.setStyleSheet("""
            QLabel {
                color: rgba(50, 255, 50, 220);
                font-size: 28px;
                font-weight: bold;
                background-color: rgba(0, 0, 0, 60);
                padding: 8px;
                border: 2px solid rgba(50, 255, 50, 120);
                border-radius: 5px;
            }
        """)
        # 右上角
        self.fps_label.move(screen.width() - 220, 30)
        self.fps_label.resize(200, 40)
        self.esc_pressed = False
        self.fps = '--'
        self.boxes = []  # 存储方框坐标
        # 启动socket监听线程
        self.sock_thread = threading.Thread(target=self.listen_fps, args=(host, port), daemon=True)
        self.sock_thread.start()
        self.box_thread = threading.Thread(target=self.listen_boxes, args=(host, box_port), daemon=True)
        self.box_thread.start()
        # 定时刷新label和重绘
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_overlay)
        self.timer.start(100)

    def update_overlay(self):
        self.fps_label.setText(f"FPS: {self.fps}")
        self.update()  # 触发重绘
    def listen_boxes(self, host, port):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind((host, port))
        while True:
            try:
                data, _ = s.recvfrom(4096)
                box_str = data.decode(errors='ignore')
                boxes = []
                for item in box_str.split(';'):
                    vals = item.split(',')
                    if len(vals) == 4:
                        x1, y1, x2, y2 = [int(v) for v in vals]
                        boxes.append((x1, y1, x2, y2))
                self.boxes = boxes
            except Exception:
                pass

    def listen_fps(self, host, port):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.bind((host, port))
        while True:
            try:
                data, _ = s.recvfrom(1024)
                fps_val = data.decode(errors='ignore')
                self.fps = fps_val
            except Exception:
                pass

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 1))
        # 绘制检测到的方框
        painter.setPen(QPen(QColor(255, 0, 0, 180), 3))
        for x1, y1, x2, y2 in self.boxes:
            painter.drawRect(x1, y1, x2-x1, y2-y1)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    overlay = OverlayWindow()
    overlay.show()
    sys.exit(app.exec_())