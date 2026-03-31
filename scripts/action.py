#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import rospy
from puppy_control.srv import SetRunActionName, SetRunActionNameRequest
from puppy_control.msg import Velocity, Pose, Gait
import time
import math
import subprocess
from std_msgs.msg import String
from navigation import NavigationController  # 导入导航控制器
from large_models.srv import SetVllmContent,SetVllmContentRequest,SetString,SetStringRequest
from observation import *
import json

class PuppyControlNode(object):
    def __init__(self):
        # 不再初始化节点
        # rospy.init_node('puppy_control_node', anonymous=False)

        # 发布者
        self.pose_publisher = rospy.Publisher('/puppy_control/pose', Pose, queue_size=10)
        self.gait_publisher = rospy.Publisher('/puppy_control/gait', Gait, queue_size=10)
        self.velocity_publisher = rospy.Publisher('/puppy_control/velocity', Velocity, queue_size=10)
        self.tts_text_pub = rospy.Publisher('tts_node/tts_text', String, queue_size=1)
        #self.navigation_publisher = rospy.Publisher('navigation/location', String, queue_size=1)
        self.navigator = NavigationController()
        # 服务客户端
        rospy.wait_for_service('/puppy_control/runActionGroup')
        try:
            self.run_action_group_srv = rospy.ServiceProxy('/puppy_control/runActionGroup', SetRunActionName)
        except rospy.ServiceException as e:
            rospy.logerr("Service initialization failed: %s", e)
    
    def navigation(self, destination,x,y,z,u,dx,dy,dz):
        """导航到指定地点"""
        try:
            if self.navigator.navigate_to(destination,x,y,z,u,dx,dy,dz):
                rospy.loginfo("导航成功！")
                return True
            else:
                rospy.logwarn("导航失败...")
                return False
        except Exception as e:
            rospy.logerr(f"导航异常: {e}")
            return False
    
    def observation(self,question):
        self.set_vllm_content_client = rospy.ServiceProxy('agent_process/set_vllm_content', SetVllmContent)
        vllmcontent = SetVllmContentRequest()
        vllmcontent.query = question
        vllmcontent.prompt = PROMPT
        vllmcontentresponse = self.set_vllm_content_client(vllmcontent)
        if vllmcontentresponse.success:
            # 提取 JSON 字符串并解析
            start = vllmcontentresponse.message.find('{')
            end = vllmcontentresponse.message.rfind('}') + 1
            if start == -1 or end <= start:
                raise ValueError("无效的 JSON 格式")
            result_json = vllmcontentresponse.message[start:end]
            result = json.loads(result_json)
            rospy.loginfo("解析后的 JSON: %s" % result_json)

            action_list = result.get('action', [])
            response = result.get('response', '')

            rospy.loginfo("动作列表: %s" % action_list)
            rospy.loginfo("响应: %s" % response)

            # 发布中文响应消息
            #time.sleep(6)
            response_msg = String()
            response_msg.data = response
            self.tts_text_pub.publish(response_msg)
            rospy.loginfo("发布 TTS 消息: %s" % response)

            # 执行动作
            # 执行动作
            for action in action_list:
                if action and action != "None":
                    try:
                        # 解析动作名称和参数（格式：动作名(参数1,参数2,...)）
                        if '(' in action and action.endswith(')'):
                            # 带参数的动作
                            action_name = action.split('(')[0]
                            params_str = action[action.find('(') + 1:-1]
                            params = []
                            
                            # 增强参数解析（处理字符串和数字）
                            for p in params_str.split(','):
                                p = p.strip()
                                if p:
                                    # 尝试转换为数值类型
                                    try:
                                        if '.' in p:
                                            params.append(float(p))
                                        else:
                                            params.append(int(p))
                                    except ValueError:
                                        # 去除引号后的字符串
                                        params.append(p.strip('"\''))
                            
                            rospy.loginfo(f"准备执行带参数动作: {action_name}({params})")

                            # 获取本类的动作方法
                            action_func = getattr(self, action_name, None)  # 修改为self
                            if callable(action_func):
                                try:
                                    # 动态调用并传入参数
                                    action_func(*params)
                                    rospy.loginfo(f"成功执行动作: {action_name}({params})")
                                except TypeError as e:
                                    rospy.logerr(f"参数不匹配: {str(e)}")
                                except Exception as e:
                                    rospy.logerr(f"执行异常: {str(e)}")
                            else:
                                rospy.logwarn(f"未知的动作函数: {action_name}")
                        else:
                            # 无参数的动作
                            action_name = action.strip()
                            rospy.loginfo(f"准备执行动作: {action_name}()")

                            action_func = getattr(self, action_name, None)  # 修改为self
                            if callable(action_func):
                                try:
                                    action_func()
                                    rospy.loginfo(f"成功执行动作: {action_name}()")
                                except Exception as e:
                                    rospy.logerr(f"执行异常: {str(e)}")
                            else:
                                rospy.logwarn(f"未知的动作函数: {action_name}")

                    except Exception as e:
                        rospy.logerr(f"解析动作 '{action}' 时出错: {str(e)}")

            print("boservation函数运行成功")
        else:
            rospy.loginfo("observation结果获取失败")
        
    def get_temperature(self,location):
        self.set_llm_content_client = rospy.ServiceProxy('/agent_process/set_llm_content', SetString)
        llmcontent = SetStringRequest()
        llmcontent.data = location +"最近的天气怎么样，并给出相应的出行建议"
        print(llmcontent.data)
        llmcontentresponse = self.set_llm_content_client(llmcontent)
        if llmcontentresponse.success:
            # 提取 JSON 字符串并解析
            start = llmcontentresponse.message.find('{')
            end = llmcontentresponse.message.rfind('}') + 1
            if start == -1 or end <= start:
                raise ValueError("无效的 JSON 格式")
            result_json = llmcontentresponse.message[start:end]
            result = json.loads(result_json)
            rospy.loginfo("解析后的 JSON: %s" % result_json)

            response = result.get('response', '')

            #rospy.loginfo("响应: %s" % response)

            # 发布中文响应消息
            #time.sleep(6)
            response_msg = String()
            response_msg.data = response
            self.tts_text_pub.publish(response_msg)
            #rospy.loginfo("发布 TTS 消息: %s" % response)
            
            print("get_temperature函数运行成功")
        else:
            print("get_temperature结果获取失败")

    def set_run_action(self, action_name):
        try:
            req = SetRunActionNameRequest()
            req.name = f'{action_name}.d6ac'
            req.wait = True
            self.run_action_group_srv.call(req)
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: %s", e)

    def set_move(self, x=0.00, y=0.0, yaw_rate=0.0):
        velocity_msg = Velocity()
        velocity_msg.x = x
        velocity_msg.y = y
        velocity_msg.yaw_rate = yaw_rate
        self.velocity_publisher.publish(velocity_msg)

    def forward(self):
        self.set_move(x=5.0)
        time.sleep(2)
        self.set_move(x=0.0)

    def back(self):
        self.set_move(x=-5.0)
        time.sleep(2)
        self.set_move(x=0.0)

    def turn_left(self):
        self.set_move(x=-5.0, yaw_rate=math.radians(-30))
        time.sleep(2)
        self.set_move(x=0.0, yaw_rate=math.radians(0))

    def turn_right(self):
        self.set_move(x=-5.0, yaw_rate=math.radians(30))
        time.sleep(2)
        self.set_move(x=0.0, yaw_rate=math.radians(0))
        
    def man(self):
        try:
            subprocess.run(
                ["python3", "/home/ubuntu/puppypi/src/large_models/scripts/mp3_moonwalk_demo.py"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
        except subprocess.CalledProcessError as e:
            rospy.logerr("播放 man.wav 失败: %s", e)

    def woman(self):
        try:
            subprocess.run(
                ["paplay", "--stream-name=woman_audio", "--device=default",
                "/home/ubuntu/puppypi/src/large_models/scripts/resources/audio/schoolgirl.wav"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True
            )
        except subprocess.CalledProcessError as e:
            rospy.logerr("播放 schoolgirl.wav 失败: %s", e)

    def init(self):
        self.set_run_action('stand')

    def boxing(self):
        self.set_run_action('boxing')

    def bow(self):
        self.set_run_action('bow')

    def push_up(self):
        self.set_run_action('push-up')

    def shake_hands(self):
        self.set_run_action('shake_hands')

    def shake_hand(self):
        self.set_run_action('shake_hand')

    def lie_down(self):
        self.set_run_action('lie_down')

    def moonwalk(self):
        self.set_run_action('moonwalk')

    def kick_ball_left(self):
        self.set_run_action('kick_ball_left')

    def kick_ball_right(self):
        self.set_run_action('kick_ball_right')

    def nod(self):
        self.set_run_action('nod')

    def wave(self):
        self.set_run_action('wave')

    def temp(self):
        self.set_run_action('temp')

    def stand(self):
        self.set_run_action('stand')

    def sit(self):
        self.set_run_action('sit')
        
    def kick_ball(self, color='red'):
        try:
            subprocess.run(['rosrun', 'example', 'kick_ball_demo', color],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        except subprocess.CalledProcessError as e:
            rospy.logerr("执行 kick_ball_demo 失败: %s", e)
            
    def visual_patrol(self, color='red'):
        try:
            subprocess.run(['rosrun', 'example', 'visual_patrol_demo', color],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        except subprocess.CalledProcessError as e:
            rospy.logerr("执行 visual_patrol_demo 失败: %s", e)
