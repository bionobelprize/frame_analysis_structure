# AimYolo
AI外挂——基于YOLOv5的射击类游戏瞄准辅助。An AI plug-in - targeting aid for shooting games based on YOLOv5.

---
## 详细内容见博客
https://e-cho.top/2023/01/30/2.aimyolo/  

https://wsblog.netlify.app/2023/01/30/2.aimyolo/

---
## 效果图
![image](https://e-cho.top/medias/BlogPictures/1.%20AimYolo/cover/cover.PNG)

---

## 新增：识别结果处理程序
2026.1.6：新增 result_handler.py，用于独立处理YOLO识别结果和FPS转发。

### 使用说明
1. 启动 yolo_server.py，作为YOLO识别服务端。
2. 启动 simple_polling_loop.py，采集屏幕并发送帧到 yolo_server。
3. 启动 result_handler.py，监听识别结果（可扩展为接收识别结果），并将FPS转发到 overlay_fps.py。
4. overlay_fps.py 负责在屏幕上显示FPS。

> simple_polling_loop.py 现在不再直接发送FPS到 overlay_fps，而是专注于采集和发送帧。

如需扩展 result_handler.py 以处理识别框等结果，可在其主循环内解析和处理收到的数据。

