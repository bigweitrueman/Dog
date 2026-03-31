#! /usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist
import ast
import os
from http import HTTPStatus
from dashscope import Application
import time
import json
from std_msgs.msg import String
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
#from action import PuppyControlNode


class navigation_goal_publish(object):
    def __init__(self,name):
        # 闃块噷鐧剧粌
        # 璁剧疆API Key鍜孉pp ID
        self.api_key = "YOUR_DASHSCOPE_API_KEY"
        self.app_id = '2e93a404e3624420b12f9ca54ca407b4'
        rospy.init_node(name,anonymous=False)
        rospy.Subscriber('navigation/location', String, self.asr_callback)
        self.ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
        self.ac.wait_for_server()
        #self.puppy_control_node = PuppyControlNode()
        
    def asr_callback(self,msg):
        question = msg.data
        #璋冪敤api寰楀埌鍥炲
        ret = self.get_answer(question)
        #灏哸pi鍥炲杞崲涓簀son鏍煎紡
        ret_json = json.loads(ret)
        names = ret_json['name']
        locations = ret_json['location']
        for location,name in zip(locations,names):
            if name == "None":
                print("鎸囦护涓瓨鍦ㄦ湭鐭ョ洰鏍囩偣锛屽凡璺宠繃璇ョ洰鏍囩偣")
                continue
            print("瀵艰埅:",name)
            print("location:",location)
            goal = MoveBaseGoal()
            goal.target_pose.header.frame_id = "map"
            goal.target_pose.pose.position.x = location[0]
            goal.target_pose.pose.position.y = location[1]
            goal.target_pose.pose.position.z = location[2]
            goal.target_pose.pose.orientation.x = location[3]
            goal.target_pose.pose.orientation.y = location[4]
            goal.target_pose.pose.orientation.z = location[5]
            goal.target_pose.pose.orientation.w = location[6]

            self.ac.send_goal(goal)
            rospy.loginfo("寮€濮嬪鑸€?)

            # 绛夊緟 move_base 瀹屾垚瀵艰埅
            self.ac.wait_for_result()
        
            # 鑾峰彇瀵艰埅缁撴灉
            if self.ac.get_state() == actionlib.GoalStatus.SUCCEEDED:
                rospy.loginfo("瀵艰埅鎴愬姛锛?)
                #self.puppy_control_node.man()
            else:
                rospy.loginfo("瀵艰埅澶辫触鈥?)


    def get_answer(self,question):
        # 鎻愮ず鐢ㄦ埛杈撳叆闂
        user_input = question
        # 璋冪敤API杩涜鍥炵瓟
        response = Application.call(
            api_key = self.api_key,
            app_id = self.app_id,
            prompt=user_input
        )
        # 妫€鏌ュ搷搴旂姸鎬?        if response.status_code != HTTPStatus.OK:
            print(f'request_id={response.request_id}')
        else:
            # 杈撳嚭API杩斿洖鐨勫洖绛?            #print("鍥炵瓟锛?, response.output.text)
            #print(type(response.output.text))
            #data = ast.literal_eval((response.output.text))
            return response.output.text

def main():
    try:
        node = navigation_goal_publish("navigation_goal_publish")
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo('鍏抽棴鑺傜偣')
    finally:
        if 'node' in locals() and node.running:
            node.running = False
        rospy.loginfo("绋嬪簭缁撴潫銆?)

if __name__ == '__main__':
    main()
    

    
        

