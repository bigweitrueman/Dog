#! /usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
import ast
import os
from http import HTTPStatus
from dashscope import Application
import time

# 璁剧疆API Key鍜孉pp ID
api_key = "YOUR_DASHSCOPE_API_KEY"
app_id = '2e93a404e3624420b12f9ca54ca407b4'


def publish_cmd_vel(data):
    # 鍒濆鍖栬妭鐐?    rospy.init_node('turtle_controller', anonymous=True)
    
    # 鍒涘缓涓€涓狿ublisher锛屽彂甯冨埌/turtle1/cmd_vel璇濋锛屾秷鎭被鍨嬩负Twist
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    
    # 璁剧疆寰幆棰戠巼锛?0Hz锛?    rate = rospy.Rate(10)
    
    # 鍒涘缓涓€涓猅wist娑堟伅瀵硅薄
    cmd_vel_msg = Twist()
    for i in range(len(data)):
        # 璁剧疆绾块€熷害鍜岃閫熷害
        cmd_vel_msg.linear.x = data[i][0]  # 鍓嶈繘閫熷害锛坸鏂瑰悜锛?        cmd_vel_msg.linear.y = 0.0  # 妯悜閫熷害锛坹鏂瑰悜锛?        cmd_vel_msg.linear.z = 0.0  # 鍨傜洿閫熷害锛坺鏂瑰悜锛?    
        cmd_vel_msg.angular.x = 0.0  # 缁晉杞存棆杞€熷害
        cmd_vel_msg.angular.y = 0.0  # 缁晊杞存棆杞€熷害
        cmd_vel_msg.angular.z = data[i][1]  # 缁晍杞存棆杞€熷害锛堝亸鑸級

        count = 0
        publish_count = data[i][2]*2*10
        # 鎸佺画鍙戝竷娑堟伅
        while not rospy.is_shutdown() and count < publish_count:
            pub.publish(cmd_vel_msg)  # 鍙戝竷娑堟伅
            rospy.loginfo("Publishing cmd_vel: linear.x=%f, angular.z=%f锛?sleep=%f", 
                      cmd_vel_msg.linear.x, cmd_vel_msg.angular.z, data[i][2])
            count += 1
            print(count)
            rate.sleep()
            
  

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

if __name__ == '__main__':
    while True:
        data = get_answer()
        if data is not None:
            try:
                # 鍙戝竷閫熷害淇℃伅
                publish_cmd_vel(data)
            except rospy.ROSInterruptException:
                pass

