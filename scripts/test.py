#! /usr/bin/env python3
import rospy
import queue
import numpy as np
from cv_bridge import CvBridge
from std_msgs.msg import String
from std_srvs.srv import Trigger, TriggerResponse
from sensor_msgs.msg import Image
from CAT_TEST.srv import cat,catRequest


class AgentProcess(object):
    def __init__(self,name):
        rospy.init_node(name,anonymous=False)
        self.result_pub = rospy.Publisher('~result', String, queue_size=1)
        setstring = catRequest()
        setstring.data = "myname is btb"
        print(setstring.data)
        print(name)
def main():
    node = AgentProcess("agent_process")
    rospy.spin()

if __name__ == "__main__":
    main()