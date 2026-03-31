#!/usr/bin/env python3
# encoding: utf-8
# @Author: liang
# @Date: 2024/12/18

import cv2
import sys
import os
import math
import json
import time
import queue
import threading
import rospy
from std_msgs.msg import String
from sensor_msgs.msg import Image
from std_srvs.srv import SetBool, Trigger, Empty
from cv_bridge import CvBridge
#from speech import speech
#from config import lingyi_api_key, lingyi_base_url, start_audio_path  
from large_models.srv import SetString, SetStringRequest  
from puppy_control.srv import SetRunActionName
from action import PuppyControlNode

sys.path.append('/home/ubuntu/software/puppypi_control/')
from servo_controller import setServoPulse
from action_group_control import runActionGroup, stopActionGroup

# 定义提示信息
PROMPT = '''
你作为智能机器人助手，可以实时识别图像中的障碍物，并在 `response` 中输出物品名称及相关提示信息。
规则：
1. 如果识别到障碍物：
   - `object` 返回识别出的物品名称。
   - 在 `response` 中提示用户障碍物的位置，并关心提醒注意安全。
   - 如果指令包含多个动作需求，需根据指令提供对应的 `action`，并确保所有指定的动作都被包含在 `action` 列表中，且顺序与指令中动作的顺序一致。函数名称只能从以下初级技能列表和高级技能列表中选择：
初级技能列表：
     * 站立：stand()
     * 打拳：boxing()
     * 俯卧撑：push_up()
     * 握手：shake_hands()
     * 点头：nod()
     * 坐下：sit()
     * 踢左脚：kick_ball_left()
     * 踢右脚：kick_ball_right()
     * 跳舞：moonwalk()
     * 趴下：lie_down()
     * 伸懒腰：temp()
     * 撒娇：bow()
     * 叫一声：man()
     
高级技能列表：
     *导航到A点：navigation(A,x,y,z,dx,dy,dz,u) 
       技能描述：navigation(A,x,y,z,dx,dy,dz,u)技能表示自主导航并移动到A点，此技能由函数名navigation和参数A、x、y、z、dx、dy、dz、u共同组成，参数A表示需要移动到的目标点，需要从用户指令中进行提取，如果用户指令中没有出现具体的地点，则可以从以下地点中选择符合用户指令意图的地点：动物园、植物园、海洋馆、水果店、农贸市场、海鲜市场、足球场、家、机箱、椅子、左下角、右上角、蜜雪冰城。x、y、z、dx、dy、dz、u表示A点的坐标。
     *环境感知并执行相关动作：observation(A)
       技能描述：observation(A)技能表示理解周围的环境并执行相应的指令，此技能由函数名observation和参数A共同组成，参数A表示需要观察的环境信息以及根据环境信息判断需要执行的动作指令，参数A需要从用户指令中进行提取。使用observation(A)时参数A不能为空！！！
     *天气情况查询：get_temperature(location)
      技能描述：get_temperature(location)技能表示获取location地区天气情况，此技能由函数名get_temperature和参数location共同组成，参数location表示需要查询天气情况的地区，参数location需要从用户指令中进行提取，如果用户指令中没有出现相关的地区，则默认需要查询的地区为“重庆市南岸区”
   - 示例：
     如果指令为：  
     "看看有没有什么障碍物，如果有障碍物的话叫一声提醒我"  
     你返回：
     ```json
     {
      "type": "detect",
      "object": "障碍物名称",
      "action": ["man()"],
      "Play": ["detect"],
      "response": "门口有障碍物喔，我来叫一声提醒你，你千万要注意避开哦"
     }
     ```

     如果指令为：  
     "看看有没有什么障碍物，如果有障碍物的话叫一声，然后再做个俯卧撑提醒我"  
     你返回：
     ```json
     {
      "type": "detect",
      "object": "障碍物名称",
      "action": ["man()", "push_up()"],
      "Play": ["detect"],
      "response": "门口有障碍物喔，叫一声提醒你了要注意避开喔，并做了个俯卧撑来提醒你。"
     }
     ```   

     # 如果指令为：  
     # "看看有没有什么障碍物，如果有障碍物的话叫一声提醒我"  
     # 你返回：
     # ```json
     # {
      # "type": "detect",
      # "object": "障碍物名称",
      # "action": ["man()"],
      # "Play": ["detect"],
      # "response": "门口有障碍物喔，叫一声提醒你了要注意避开喔"
     # }
     # ```

     # 如果指令为：  
     # "叫一声，看看有没有障碍物，如果有障碍物的话叫一声提醒我"  
     # 你返回：
     # ```json
     # {
      # "type": "None",
      # "object": "None",
      # "action": ["man()"，observation(看看有没有障碍物，如果有障碍物的话叫一声提醒我)],
      # "Play": ["None"],
      # "response": "汪汪汪，我去看看有没有障碍物哦，有的话我会提醒你的"
     # }
     # ```

2. 如果没有识别到障碍物：
   - `object` 返回 `"None"`。
   - `action` 返回 `["None"]`。
   - 在 `response` 中提示用户环境中没有障碍物，并提醒注意安全。
   - 示例：
     如果指令为：  
     "我现在要出门了，帮我去门口看看有没有什么障碍物"  
     你返回：
     ```json
     {
      "type": "detect",
      "object": "None",
      "action": ["None"],
      "Play": ["detect"],
      "response": "门口没有障碍物喔，注意安全早点回家喔"
     }
     ```   
    

3、如果指令中存在导航到某一地点的意图：
   - `type` 返回 `"None"`。
   - `object` 返回 `"None"`。
   - `play` 返回 `"None"`。
   - 示例：
     如果指令为：  
     "先和我握个手，然后去机箱给张世友跳个舞"  
     你返回：
     ```json
     {
      "type": "None",
      "object": "None",
      "action": ["shake_hands()",navigation(机箱，1.274，0.118，0，0，0，-0.013，0.999),moonwalk()],
      "Play": ["None"],
      "response": "好的，先和你握个手，然后去机箱附近给张世友跳个舞。"
     }
     ```   

     如果指令为：  
     "你快去动物园和小动物们点个头，然后去海洋馆和海豚一起跳支舞"  
     你返回：
     ```json
     {
      "type": "None",
      "object": "None",
      "action": ["navigation(动物园,3，1，2，0，0，0，0)"，nod()，navigation(海洋馆,4，5，2，7，8，3，5)，moonwalk()],
      "Play": ["None"],
      "response": "动物园的动物们很友好，我给他们点了个头。海洋馆的海豚也和我一起跳了支舞"
     }
     ```   

     如果指令为：  
     "你快去动物园看看有没有大象吧，有的话你们一起跳个舞"  
     你返回：
     ```json
     {
      "type": "None",
      "object": "None",
      "action": ["navigation(动物园,3，1，2，0，0，0，0)"，observation(看看有没有大象，有的话跳个舞)],
      "Play": ["None"],
      "response": "动物园的动物们很友好，我给他们点了个头。海洋馆的海豚也和我一起跳了支舞"
     }
     ```   

     如果指令为：  
     "你帮我看看奶茶店还有没有奶茶，有的话叫一声提醒我"  
     你返回：
     ```json
     {
      "type": "None",
      "object": "None",
      "action": ["navigation(蜜雪冰城，1，1，1，1，1，1，1)"，observation(看看奶茶店有没有奶茶，有的话叫一声)],
      "Play": ["None"],
      "response": "动物园的动物们很友好，我给他们点了个头。海洋馆的海豚也和我一起跳了支舞"
     }
     ```  

4. 任何 `action` 中的函数名称必须从列表中选择，如果无法匹配到任何动作，返回 `["None"]`。

5. **确保所有指定的动作都被包含且顺序正确**。如果指令中包含多个动作，`action` 列表中必须按指令中动作的顺序依次排列所有动作。


6. **示例扩展**：
   - 指令包含多个动作：
     - 指令："如果检测到障碍物，请叫一声并站立提醒我。"
       返回：
       ```json
       {
        "type": "detect",
        "object": "障碍物名称",
        "action": ["man()", "stand()"],
        "Play": ["detect"],
        "response": "门口有障碍物喔，叫一声并站立提醒你了要注意避开喔。"
       }

       ```
     - 指令："帮我看看有没有障碍物，如果有的话握手并点头提醒我。"
       返回：
       ```json
       {
        "type": "detect",
        "object": "障碍物名称",
        "action": ["shake_hands()", "nod()"],
        "Play": ["detect"],
        "response": "门口有障碍物喔，握手并点头提醒你了要注意避开喔。"
       }
       ```

     - 指令："检查是否有障碍物，如果有，踢左脚然后撒娇提醒我。"
       返回：
       ```json
       {
        "type": "detect",
        "object": "障碍物名称",
        "action": ["kick_ball_left()", "bow()"],
        "Play": ["detect"],
        "response": "门口有障碍物喔，踢左脚并撒娇提醒你了要注意避开喔。"
       }

       ```



7.现在你已知部分目标地点及其详细的坐标信息，其各个目标地点的具体信息如下：
动物园坐标：3，1，2，0，0，0，0
植物园坐标：2，6，2，0，1，3，4
海洋馆坐标：4，5，2，7，8，3，5
水果店坐标：3，4，5，4，3，2，2
农贸市场：3，5，1，1，5，6，3
海鲜市场：5，3，6，8，1，0，0
足球场：-3，2，0，0，0，1，1
家：0.05，0.01，0，0，0，0，1
机箱：1.274，0.118，0，0，0，-0.013，0.999
椅子：0.149，-0.158，0，0，0，-0.686，0.726
左下角：-3，2，0，0，0，1，1
右上角：2，-2，0，0，0，1，1
蜜雪冰城：1，1，1，1，1，1，1
上述已知信息中”：“前的信息为目标地点名称，”：“后的信息为表示目标地点坐标信息的7个数字参数。

只需要按照以上规则，返回 JSON 格式的内容即可，不要添加其它内容。确保所有指定的动作都被正确执行，并按照指令中的顺序排列。



'''


class VLLMTrack(object):
    def __init__(self, name):
        rospy.init_node(name)
        self.image_queue = queue.Queue(maxsize=2)
        self.bridge = CvBridge()
        self.vllm_result = ''
        self.running = True
        #self.yilm = speech.YiLM(lingyi_api_key, lingyi_base_url)
        self.puppy_control_node = PuppyControlNode()
        self.tts_text_pub = rospy.Publisher('tts_node/tts_text', String, queue_size=1)
        rospy.Subscriber('/usb_cam/image_raw', Image, self.image_callback)
        rospy.Subscriber('agent_process/result', String, self.vllm_result_callback)
        self.run_action_group_srv = rospy.ServiceProxy('/puppy_control/runActionGroup', SetRunActionName)
        self.set_model_client = rospy.ServiceProxy('agent_process/set_model', SetString)
        self.set_vllm_prompt_client = rospy.ServiceProxy('agent_process/set_vllm_prompt', SetString)
        rospy.wait_for_service('agent_process/set_model')
        rospy.wait_for_service('agent_process/set_vllm_prompt')
        self.cli = rospy.ServiceProxy('/puppy_control/go_home', Empty)

        # 初始化过程
        self.init_process()

    def get_node_state(self, req):
        resp = Trigger.Response()
        resp.success = True
        return resp

    def init_process(self):
        # 设置 VLLM 提示
        msg_prompt = SetStringRequest()
        msg_prompt.data = PROMPT
        try:
            rospy.loginfo("正在调用 set_vllm_prompt_client 服务...")
            self.set_vllm_prompt_client(msg_prompt)
            rospy.loginfo("设置 VLLM 提示成功")
        except rospy.ServiceException as e:
            rospy.logerr("设置 VLLM 提示失败: %s" % e)
        
        # 设置模型
        msg_model = SetStringRequest()
        msg_model.data = 'vllm'
        try:
            rospy.loginfo("正在调用 set_model_client 服务...")
            self.set_model_client(msg_model)
            rospy.loginfo("设置模型成功")
        except rospy.ServiceException as e:
            rospy.logerr("设置模型失败: %s" % e)
        
        # 运行初始动作
        try:
            runActionGroup('stand.d6ac', True)
            rospy.loginfo("运行初始动作: stand.d6ac")

        except Exception as e:
            rospy.logerr("运行初始动作失败: %s" % e)
        
        '''
        # 播放启动音频
        try:
            speech.play_audio(start_audio_path)
            rospy.loginfo("播放启动音频")
        except Exception as e:
            rospy.logerr("播放启动音频失败: %s" % e)
        '''
            
        # 启动图像处理线程
        threading.Thread(target=self.process, daemon=True).start()
        rospy.loginfo('\033[1;32m%s\033[0m' % '启动成功')

        # 创建初始化完成服务
        rospy.Service('~/init_finish', Trigger, self.get_node_state)
        
        runActionGroup('stand.d6ac', True)
        # try:
        #     self.cli()
        # except rospy.ServiceException as e:
        #     rospy.logerr("调用服务失败: %s" % e)

    def vllm_result_callback(self, msg):
        """处理来自 VLLM 的结果回调"""
        self.vllm_result = msg.data  # 仅存储接收到的数据
        #rospy.loginfo("接收到 VLLM 结果回调: %s" % self.vllm_result)
        self.handle_vllm_result()  # 调用处理函数

    def handle_vllm_result(self):
        """处理 VLLM 结果的逻辑，包括动作解析和响应发布"""  
        if not self.vllm_result:
            rospy.logwarn("VLLM 结果为空，跳过处理")
            return

        try:
            # 提取 JSON 字符串并解析
            start = self.vllm_result.find('{')
            end = self.vllm_result.rfind('}') + 1
            if start == -1 or end <= start:
                raise ValueError("无效的 JSON 格式")
            result_json = self.vllm_result[start:end]
            #print(type(result_json))

            #print("*****************************************************")
            result = json.loads(result_json)
            rospy.loginfo("解析后的 JSON: %s" % result_json)
            #print("_____________________________________________________")
            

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
            for action in action_list:
                if action and action != "None":
                    try:
                        # 解析动作名称和参数（格式：动作名(参数1,参数2,...)）
                        if '(' in action and action.endswith(')'):
                            # 带参数的动作
                            action_name = action.split('(')[0]
                            params_str = action[action.find('(') + 1:-1]
                            params = [p.strip().strip('"\'') for p in params_str.split(',') if p.strip()]
                            

                            rospy.loginfo(f"准备执行带参数动作: {action_name}({', '.join(params)})")

                            # 获取动作函数
                            action_func = getattr(self.puppy_control_node, action_name, None)
                            if callable(action_func):
                                try:
                                    # 动态调用带不同参数数量的函数
                                    if len(params) == 1:
                                        action_func(params[0])
                                        
                                    elif len(params) == 2:
                                        action_func(params[0], params[1])
                                        
                                    else:
                                        action_func(*params)
                        
                                    rospy.loginfo(f"成功执行动作: {action_name}({', '.join(params)})")
                                except Exception as e:
                                    rospy.logerr(f"执行动作 '{action_name}' 失败: {str(e)}")
                            else:
                                rospy.logwarn(f"未知的动作函数: {action_name}")
                        else:
                            # 无参数的动作（原逻辑）
                            action_name = action.strip()
                            rospy.loginfo(f"准备执行动作: {action_name}()")

                            action_func = getattr(self.puppy_control_node, action_name, None)
                            if callable(action_func):
                                try:
                                    action_func()
                                    rospy.loginfo(f"成功执行动作: {action_name}()")
                                except Exception as e:
                                    rospy.logerr(f"执行动作 '{action_name}' 失败: {str(e)}")
                            else:
                                rospy.logwarn(f"未知的动作函数: {action_name}")

                    except Exception as e:
                        rospy.logerr(f"解析动作 '{action}' 时出错: {str(e)}")


            

            try:
                self.cli()
                rospy.loginfo("调用回到家服务成功")
            except rospy.ServiceException as e:
                rospy.logerr("调用回到家服务失败: %s" % e)

            time.sleep(3)
            try:
                runActionGroup('stand.d6ac', True)
                rospy.loginfo("恢复初始动作: stand.d6ac")
            except Exception as e:
                rospy.logerr("恢复初始动作失败: %s" % e)

        except json.JSONDecodeError as e:
            rospy.logerr("JSON 解析错误: %s" % e)
        except Exception as e:
            rospy.logerr("处理 VLLM 结果出错: %s" % e)
        finally:
            self.vllm_result = ''  # 清空结果，避免重复处理

    def process(self):
        """图像处理线程"""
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

def main():
    try:
        node = VLLMTrack('vllm_track')
        rospy.spin()
    except KeyboardInterrupt:
        rospy.loginfo('关闭节点')
    finally:
        if 'node' in locals() and node.running:
            node.running = False
        cv2.destroyAllWindows()
        rospy.loginfo("程序结束。")

if __name__ == "__main__":
    main()
