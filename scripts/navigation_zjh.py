#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# navigation.py

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal


class NavigationController:
    def __init__(self):
        # 初始化导航动作客户端
        self.nav_ac = actionlib.SimpleActionClient("move_base", MoveBaseAction)
        if not self.nav_ac.wait_for_server(rospy.Duration(5.0)):
            rospy.logerr("无法连接到move_base动作服务器!")
            raise Exception("move_base动作服务器不可用")

    def navigate_to(self, destination_name,x,y,z,u,dx,dy,dz):
        """
        导航到指定位置

        参数:
        - destination_name: 目标点名称(用于日志记录)
        - pose_data: 包含7个元素的列表/元组，格式为:
          [position_x, position_y, position_z,
           orientation_x, orientation_y, orientation_z, orientation_w]
        """
        # 参数检查

        try:
            rospy.loginfo(f"开始导航到: {destination_name}")

            # 创建导航目标
            goal = MoveBaseGoal()
            goal.target_pose.header.frame_id = "map"
            goal.target_pose.header.stamp = rospy.Time.now()

            # 设置位置
            goal.target_pose.pose.position.x = float(x)
            goal.target_pose.pose.position.y = float(y)
            goal.target_pose.pose.position.z = float(z)

            # 设置方向
            goal.target_pose.pose.orientation.x = float(u)
            goal.target_pose.pose.orientation.y = float(dx)
            goal.target_pose.pose.orientation.z = float(dy)
            goal.target_pose.pose.orientation.w = float(dz)

            # 发送目标
            self.nav_ac.send_goal(goal)

            # 等待结果(超时设置为60秒)
            success = self.nav_ac.wait_for_result(rospy.Duration(60.0))

            if not success:
                rospy.logwarn(f"导航到{destination_name}超时")
                self.nav_ac.cancel_goal()
                return False

            state = self.nav_ac.get_state()
            if state == actionlib.GoalStatus.SUCCEEDED:
                rospy.loginfo(f"成功到达{destination_name}!")
                return True
            else:
                rospy.logwarn(f"导航到{destination_name}失败, 状态码: {state}")
                return False

        except Exception as e:
            rospy.logerr(f"导航到{destination_name}时发生错误: {str(e)}")
            return False