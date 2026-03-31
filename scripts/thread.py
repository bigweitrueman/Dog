#! /usr/bin/env python3
import rospy
import threading
from std_msgs.msg import String

class VoiceCommandNode:
    def __init__(self):
        # 初始化ROS节点
        rospy.init_node('voice_command_publisher')
        
        # 创建发布者
        self.pub = rospy.Publisher('vocal_detect/asr_result', 
                                 String, 
                                 queue_size=10)
        
        # 线程同步事件
        self.shutdown_event = threading.Event()
        
        # 启动输入线程
        self.input_thread = threading.Thread(target=self._input_handler)
        self.input_thread.daemon = True
        self.input_thread.start()
        
        rospy.loginfo("语音指令节点已启动，等待输入...")

    def _input_handler(self):
        """独立线程处理用户输入"""
        while not self.shutdown_event.is_set():
            try:
                # 获取用户输入（阻塞直到回车）
                command = input("").strip()
                
                if command:  # 非空输入
                    # 创建并发布消息
                    msg = String()
                    msg.data = command
                    self.pub.publish(msg)
                    
                    # ROS日志记录（线程安全方式）
                    rospy.loginfo(f"发布指令: {command}")
                
            except (EOFError, KeyboardInterrupt):
                self.shutdown_event.set()
                rospy.signal_shutdown("输入终止")
                break

    def run(self):
        """主线程保持ROS运行"""
        try:
            while not rospy.is_shutdown() and not self.shutdown_event.is_set():
                rospy.sleep(0.1)  # 降低CPU占用
        finally:
            self.shutdown_event.set()
            self.input_thread.join()

if __name__ == '__main__':
    node = VoiceCommandNode()
    node.run()
    rospy.loginfo("节点已正常退出")