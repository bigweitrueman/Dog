#! /usr/bin/env python3
from vlm_detect import *
from opencv_test import *
from task_breakdown import *
from llm_move import *

if __name__ == "__main__":
    question = input("请输入指令:")
    #subtask为跟踪的目标
    subtask = task_breakdown(question)
    while True:
        get_picture()
        #dierction为跟踪的目标位于小狗的方向
        direction = vlm_detect(subtask)
        llm_move(direction)