import socket
import time

# 监听YOLO识别结果的端口（假设yolo_server未来会发送结果到这里，或由simple_polling_loop等客户端发送）
RESULT_PORT = 56788  # 监听YOLO识别结果
BOX_OVERLAY_PORT = 56790  # overlay_fps.py监听的方框端口
OVERLAY_IP = '127.0.0.1'

# 用于转发FPS和方框到overlay_fps
fps_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
box_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# 监听识别结果的socket
result_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
result_sock.bind((OVERLAY_IP, RESULT_PORT))
print(f"识别结果处理程序已启动，监听 {OVERLAY_IP}:{RESULT_PORT}")

frame_count = 0
start_time = time.time()

while True:
    try:
        # 每收到一条消息就代表一帧被处理
        data, addr = result_sock.recvfrom(4096)
        result_str = data.decode(errors='ignore')
        try:
            start_time = time.time()
            parts = result_str.split('|', 1)
            detected = int(parts[0]) if len(parts) > 0 else 0
            box_str = parts[1] if len(parts) > 1 else ''
            if detected and box_str:
                box_sock.sendto(box_str.encode(), (OVERLAY_IP, BOX_OVERLAY_PORT))
            end_time = time.time()
            print(f"处理识别结果耗时: {end_time - start_time:.3f}秒")
        except Exception as e:
            print(f"发送方框到overlay_fps失败: {e}")
    except Exception as e:
        print(f"处理识别结果异常: {e}")
