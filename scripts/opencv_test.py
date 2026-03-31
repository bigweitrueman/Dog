#! /usr/bin/env python3
import cv2
import time
import os


def get_picture():
    # 设置保存路径
    save_dir = "./picture"  # 保存图像的目录

    # 如果目录不存在，则创建目录
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # 打开摄像头
    cap = cv2.VideoCapture(0)  # 0 表示默认摄像头，如果有多个摄像头可以尝试 1, 2, 等

    # 检查摄像头是否成功打开
    if not cap.isOpened():
        print("无法打开摄像头")
        exit()
   
    # 从摄像头捕获一帧图像
    ret, frame = cap.read()

    # 如果捕获失败，退出
    if not ret:
        print("无法捕获图像")
        cap.release()
        exit()

    # 显示图像
    cv2.imshow('Camera', frame)
    
    
    # 生成文件名
    file_name = f"captured_image.jpg"
    # 拼接保存路径
    save_path = os.path.join(save_dir, file_name)
    # 保存图像
    cv2.imwrite(save_path, frame)
    print(f"已保存图像: {save_path}")

    # 释放摄像头并关闭窗口
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    get_picture()