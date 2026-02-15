import pyautogui
import time

# 获取屏幕尺寸
screen_width, screen_height = pyautogui.size()
print(f"屏幕尺寸: {screen_width} x {screen_height}")

# 移动鼠标到指定位置（绝对坐标）
pyautogui.moveTo(100, 100, duration=1)  # 用1秒时间移动到(100,100)

# 相对移动
pyautogui.move(50, 50, duration=0.5)  # 从当前位置向右下移动50像素

# 获取当前鼠标位置
x, y = pyautogui.position()
print(f"当前鼠标位置: ({x}, {y})")

# 点击
pyautogui.click()  # 当前位置单击
pyautogui.click(x=200, y=200)  # 指定位置单击
pyautogui.doubleClick()  # 双击

# 拖动
pyautogui.dragTo(300, 300, duration=1)  # 拖拽到指定位置
pyautogui.drag(50, 0, duration=1)  # 向右拖拽50像素