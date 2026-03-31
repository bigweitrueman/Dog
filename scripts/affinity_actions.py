# robot_actions.py
# class RobotActions:
#     def do_cuddle(self):#取悦主人
#         print("[行为] 撒娇，蹭主人的裤腿等行为")
#         # TODO: 调用 PuppyPi 的运动控制接口
#
#     def stay_idle(self):
#         print("[行为] 正常待机，等待指令")
# affinity_actions.py
import sys
import os
import time

# 引入 PuppyPi 控制相关的接口
sys.path.append('/home/ubuntu/software/puppypi_control/')
from action_group_control import runActionGroup, stopActionGroup

class RobotActions:
    def __init__(self):
        # 初始化时可加上状态记录
        self.current_state = "idle"

    def do_cuddle(self):  # 取悦主人
        print("[行为] 撒娇，蹭主人的裤腿等行为")
        # 例如运行一个撒娇动作组，动作组文件需要在 puppypi_control/action_groups 下
        try:
            runActionGroup("cuddle")  # 假设有 cuddle.act 文件
            self.current_state = "cuddling"
        except Exception as e:
            print(f"[错误] 撒娇动作执行失败: {e}")

    def stay_idle(self):
        print("[行为] 正常待机，等待指令")
        # 停止所有动作组，回到待机状态
        try:
            stopActionGroup()
            runActionGroup("stand")  # 假设有一个基本的站立待机动作
            self.current_state = "idle"
        except Exception as e:
            print(f"[错误] 待机动作执行失败: {e}")

