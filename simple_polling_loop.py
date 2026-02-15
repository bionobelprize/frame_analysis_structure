import dxcam
import time
import cv2
import numpy as np
import socket

camera = dxcam.create(output_idx=0, output_color="BGR")

def send_frame_to_yolo_server(frame, server_ip='127.0.0.1', server_port=6000):
    
    # 将frame编码为JPEG并通过socket发送给YOLO服务端
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 90]
    result, img_encoded = cv2.imencode('.jpg', frame, encode_param)
    if not result:
        return False
    data = img_encoded.tobytes()
    size = len(data)
    # 发送长度+数据
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((server_ip, server_port))
        sock.sendall(size.to_bytes(4, 'big') + data)
        sock.close()
        
        return True
    except Exception as e:
        print(f"发送帧失败: {e}")
        return False
    


def polling_loop():
    frame_count = 0
    loop_start_time = time.time()
    while True:
        frame = camera.grab()
        if frame is not None:
            frame_count += 1
            start_time = time.time()
            send_frame_to_yolo_server(frame)
            end_time = time.time()
            fps = frame_count / (end_time - loop_start_time)
            print(f"发送一帧耗时: {end_time - start_time:.3f}秒")
            print('采样帧率：', fps)

if __name__ == "__main__":
    polling_loop()
