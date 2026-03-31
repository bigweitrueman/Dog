#! /usr/bin/env python3
import cv2
import rospy
import queue
import numpy as np
import threading
from cv_bridge import CvBridge
from std_msgs.msg import String
from std_srvs.srv import Trigger, TriggerResponse
from sensor_msgs.msg import Image
from vllm_api import *
from vllm_rag_api import *

class VLLMTrack(object):
    def __init__(self,name):
        rospy.init_node(name)
        self.running = True
        self.prompt = ''
        self.image_queue = queue.Queue(maxsize=2)
        self.bridge = CvBridge()
        rospy.Subscriber('/usb_cam/image_raw', Image, self.image_callback)
        rospy.Subscriber('vocal_detect/asr_result', String, self.vllm_callback)
        threading.Thread(target=self.process, daemon=True).start()
        

    def process(self):
        '''图像处理线程'''
        rospy.loginfo("图像处理线程已启动。")
        while not rospy.is_shutdown() and self.running:
            try:
                image = self.image_queue.get(block=True, timeout=1)
                
                # 显示图像
                cv2.imshow('image', image)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    self.running = False
                    rospy.loginfo("检测到 'q' 按键，关闭图像窗口。")
                    break
            except queue.Empty:
                continue
            except Exception as e:
                rospy.logerr("处理图像时出错: %s" % e)
        cv2.destroyAllWindows()
        rospy.loginfo("图像处理线程已结束。")

    def image_callback(self, ros_image):
        """图像回调函数，将 ROS Image 转换为 OpenCV 图像并放入队列"""
        try:
            # 使用 cv_bridge 将 ROS Image 转换为 OpenCV 图像
            rgb_image = self.bridge.imgmsg_to_cv2(ros_image, desired_encoding='bgr8')
            #rospy.loginfo("接收到图像帧")

            if self.image_queue.full():
                # 如果队列已满，丢弃最旧的图像
                discarded = self.image_queue.get()
                rospy.logwarn("图像队列已满，丢弃最旧的图像")

            # 将图像放入队列
            self.image_queue.put(rgb_image)
            
        except Exception as e:
            rospy.logerr("处理图像时出错: %s" % e)

    def vllm_callback(self,msg):
        print("vllm_callback have success")
        image = self.image_queue.get(block=True, timeout=5)
        ret = vllm_rag_api(msg.data,image)
        print(ret)

def main():
    node = VLLMTrack('vllm_track')
    rospy.spin()

if __name__ == "__main__":
    main()