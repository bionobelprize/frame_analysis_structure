import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPainter, QColor, QPen, QFont
import pyautogui

class OverlayWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # 获取屏幕尺寸
        screen = QApplication.primaryScreen().geometry()
        
        # 设置窗口属性
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.Tool |
            Qt.WindowTransparentForInput
        )
        
        # 设置窗口透明背景
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 覆盖整个屏幕
        self.setGeometry(screen)
        
        # 添加标签显示文字
        self.label = QLabel("透明覆盖层 - 按ESC退出", self)
        self.label.setStyleSheet("""
            QLabel {
                color: rgba(255, 50, 50, 200);
                font-size: 24px;
                font-weight: bold;
                background-color: rgba(0, 0, 0, 50);
                padding: 10px;
                border: 2px solid rgba(255, 50, 50, 150);
                border-radius: 5px;
            }
        """)
        self.label.move(50, 50)
        
        # 设置键盘事件
        self.esc_pressed = False
        
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()
            
    def paintEvent(self, event):
        """绘制自定义图形"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制半透明背景（可选）
        painter.fillRect(self.rect(), QColor(0, 0, 0, 1))  # 几乎透明
        
        # 绘制一个半透明方框
        painter.setPen(QPen(QColor(0, 255, 0, 100), 3))
        painter.drawRect(200, 200, 300, 200)
        
        # 绘制文字
        painter.setPen(QColor(255, 255, 255, 150))
        painter.setFont(QFont("Arial", 16))
        painter.drawText(220, 250, "这是一个透明覆盖层")
        
        # 绘制网格纹理
        self.draw_grid(painter)
        
    def draw_grid(self, painter):
        """绘制网格纹理"""
        painter.setPen(QPen(QColor(100, 100, 255, 30), 1))
        
        # 水平线
        for i in range(0, self.height(), 50):
            painter.drawLine(0, i, self.width(), i)
        
        # 垂直线
        for i in range(0, self.width(), 50):
            painter.drawLine(i, 0, i, self.height())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    overlay = OverlayWindow()
    overlay.show()
    
    sys.exit(app.exec_())