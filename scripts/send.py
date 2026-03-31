#! /usr/bin/env python3
import rospy
from std_msgs.msg import String

def main():
    rospy.init_node('command_publisher', anonymous=True)
    pub = rospy.Publisher('/large_models/vllm', String, queue_size=10)
    
    try:
        while not rospy.is_shutdown():
            try:
                question = input("请输入下一步指令（输入'exit'退出）：")
                if question.lower() in ['exit', 'quit', 'q']:
                    break
                    
                message = String()
                message.data = question
                pub.publish(message)
                rospy.loginfo("Published: %s", message.data)
                
            except EOFError:
                # 处理可能的输入错误
                print("\n输入结束，退出程序")
                break
                
    except KeyboardInterrupt:
        print("\n用户中断，退出程序")
    finally:
        rospy.loginfo("关闭节点...")
        rospy.signal_shutdown("程序结束")

if __name__ == '__main__':
    main()