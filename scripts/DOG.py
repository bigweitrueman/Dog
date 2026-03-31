#! /usr/bin/env python3
import sys
import cv2
import time
import math
import threading
import numpy as np
from enum import Enum
from common import Misc
import rospy
from std_srvs.srv import *
from sensor_msgs.msg import Image
from ros_robot_controller.msg import RGBState, RGBsState
from object_tracking.srv import *
from puppy_control.msg import Velocity, Pose, Gait
from puppy_control.srv import SetRunActionName
from geometry_msgs.msg import Twist
import ast
import os
from http import HTTPStatus
from dashscope import Application
import time

# 璁剧疆API Key鍜孉pp ID
api_key = "YOUR_DASHSCOPE_API_KEY"
app_id = '2e93a404e3624420b12f9ca54ca407b4'

def get_answer():
    # 鎻愮ず鐢ㄦ埛杈撳叆闂
    user_input = input("璇疯緭鍏ヤ綘鐨勯棶棰橈細")
    # 璋冪敤API杩涜鍥炵瓟
    response = Application.call(
        api_key=api_key,
        app_id=app_id,
        prompt=user_input
    )
    # 妫€鏌ュ搷搴旂姸鎬?    if response.status_code != HTTPStatus.OK:
        print(f'request_id={response.request_id}')
    else:
        # 杈撳嚭API杩斿洖鐨勫洖绛?        #print("鍥炵瓟锛?, response.output.text)
        #print(type(response.output.text))
        data = ast.literal_eval((response.output.text))
        return data

def cleanup():
    PuppyVelocityPub.publish(x=0, y=0, yaw_rate=0)
    print("stop")




if __name__ == "__main__":
    rospy.init_node('m')
    rospy.on_shutdown(cleanup)

    PuppyVelocityPub = rospy.Publisher('/puppy_control/velocity', Velocity, queue_size=10)
    rospy.sleep(0.2)
    #璁剧疆寰幆棰戠巼
    rate = rospy.Rate(10)
   
    #鑾峰緱妯″瀷鎸囦护浜岀淮鏁扮粍
    while True:
        data = get_answer()
        for i in range(len(data)):
            PuppyMove = {'x': data[i][0], 'y': 0, 'yaw_rate': data[i][1]}
            count = 0
            publish_count = data[i][2]*4*10
            while not rospy.is_shutdown() and count < publish_count:
                PuppyVelocityPub.publish(x=PuppyMove['x'], y=PuppyMove['y'], yaw_rate=PuppyMove['yaw_rate'])
                rospy.loginfo("Publishing cmd_vel: linear.x=%f, angular.z=%f锛?sleep=%f", 
                        PuppyMove['x'], PuppyMove['y'], data[i][2])
                count += 1
                print(count)
                rate.sleep()
