#! /usr/bin/env python3
import rospy
from std_msgs.msg import String
import json
OWNER_ID = "101"  # 指定主人

def main():
    rospy.init_node('command_publisher', anonymous=True)
    pub_asr = rospy.Publisher('vocal_detect/asr_result', String, queue_size=10)
    pub_affinity = rospy.Publisher('affinity_event', String, queue_size=10)  # ROS 话题发布亲密度事件

    try:
        while not rospy.is_shutdown():
            try:
                question = input("请输入下一步指令（输入'exit'退出）：")
                if question.lower() in ['exit', 'quit', 'q']:
                    break
                    
                # 发布语音指令
                msg_asr = String()
                msg_asr.data = question
                pub_asr.publish(msg_asr)
                rospy.loginfo("Published ASR: %s", msg_asr.data)

                # ✅ 发布互动事件到亲密度系统
                msg_aff = String()
                msg_aff.data = json.dumps({
                    "owner_id": OWNER_ID,
                    "event": "voice"
                }, ensure_ascii=False)
                pub_affinity.publish(msg_aff)
                rospy.loginfo("✅ 已推送亲密度互动事件: %s", msg_aff.data)

            except EOFError:
                print("\n输入结束，退出程序")
                break
                
    except KeyboardInterrupt:
        print("\n用户中断，退出程序")
    finally:
        rospy.loginfo("关闭节点...")
        rospy.signal_shutdown("程序结束")

if __name__ == '__main__':
    main()
