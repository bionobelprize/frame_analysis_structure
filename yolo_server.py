import socket
import cv2
import numpy as np
import torch
from models.experimental import attempt_load
from utils.utils import non_max_suppression, scale_coords, plot_one_box
import time
# UDP socket for sending results to result_handler
RESULT_HANDLER_IP = '127.0.0.1'
RESULT_HANDLER_PORT = 56788
result_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# YOLO模型参数
weights = 'weights/best_200.pt'
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = attempt_load(weights, map_location=device)
model.eval()
imgsz = 640
conf_thres = 0.4
iou_thres = 0.5

# 处理帧的业务逻辑

def preprocess(frame):
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, (imgsz, imgsz))
    img = img.transpose(2, 0, 1)
    img = np.ascontiguousarray(img)
    img = torch.from_numpy(img).to(device)
    img = img.float() / 255.0
    if img.ndimension() == 3:
        img = img.unsqueeze(0)
    return img

def handle_client(conn, addr):
    try:
        while True:
            # ...existing code...
            start_time = time.time()
            length_bytes = conn.recv(4)
            if not length_bytes:
                break
            size = int.from_bytes(length_bytes, 'big')
            data = b''
            while len(data) < size:
                packet = conn.recv(size - len(data))
                if not packet:
                    break
                data += packet
            if len(data) != size:
                break
            img_array = np.frombuffer(data, dtype=np.uint8)
            frame = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            if frame is None:
                continue
            img = preprocess(frame)
            detected = False
            box_list = []
            with torch.no_grad():
                pred = model(img)[0]
                pred = non_max_suppression(pred, conf_thres, iou_thres)
            for det in pred:
                if det is not None and len(det):
                    detected = True
                    det[:, :4] = scale_coords(img.shape[2:], det[:, :4], frame.shape).round()
                    for *xyxy, conf, cls in det:
                        label = f'{int(cls)} {conf:.2f}'
                        plot_one_box(xyxy, frame, label=label, color=(255,0,0), line_thickness=2)
                        box_list.append(','.join([str(int(x)) for x in xyxy]))
            # 计算处理时间
            end_time = time.time()
            process_time = end_time - start_time
            print(f"处理时间: {process_time:.3f}秒")
            # 发送识别结果到 result_handler
            try:
                # 格式: detected|box1;box2;box3
                result_str = f"{int(detected)}|" + ";".join(box_list)
                result_sock.sendto(result_str.encode(), (RESULT_HANDLER_IP, RESULT_HANDLER_PORT))
            except Exception as e:
                print(f"发送识别结果到result_handler失败: {e}")
            #print(f"收到帧，检测到目标: {detected}, box: {box_list}")
    except Exception as e:
        print(f"客户端处理异常: {e}")
    finally:
        conn.close()

def yolo_server(host='0.0.0.0', port=6000):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((host, port))
    server.listen(5)
    print(f"YOLO服务端已启动，监听 {host}:{port}")
    while True:
        conn, addr = server.accept()
        #print(f"新连接: {addr}")
        handle_client(conn, addr)

if __name__ == "__main__":
    yolo_server()
