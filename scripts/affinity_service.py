#! /usr/bin/env python3
#affinity_service.py
import threading
import time
import rospy
import json
from queue import Queue
from std_msgs.msg import String

from affinity_manager import AffinityManager
from affinity_db import AffinityDB


class AffinityService(threading.Thread):
    def __init__(self, db, owners, decay_interval=3600):
        super().__init__(daemon=True)
        self.db = db
        self.owners = owners
        self.managers = {oid: AffinityManager(db, owner_id=oid) for oid in owners}
        self.decay_interval = decay_interval
        self._stop_flag = False
        self.last_decay_time = time.time()

        # 发布到 agent_process/result，让机器狗执行动作
        self.result_pub = rospy.Publisher("agent_process/result", String, queue_size=1)

        # 队列改成进程内使用
        self.event_queue = Queue()

        self.last_trigger_time = 0
        self.cooldown = 30  # 秒

        # 订阅 ROS 话题接收事件
        rospy.Subscriber("affinity_event", String, self.event_callback)

    def event_callback(self, msg):
        """
        ROS话题回调，把事件放入队列
        """
        try:
            data = json.loads(msg.data)
            owner_id = data.get("owner_id")
            event = data.get("event")

            if owner_id in self.owners:
                self.event_queue.put((owner_id, event))
                rospy.loginfo(f"[AffinityService] 收到事件: {data}，已放入队列")
            else:
                rospy.logwarn(f"[AffinityService] 收到未知 owner_id: {owner_id}, 忽略事件")

        except Exception as e:
            rospy.logerr(f"[AffinityService] 事件解析失败: {e}, 原始数据: {msg.data}")

    def run(self):
        print("[AffinityService] ✅ 启动亲密度后台线程")
        while not self._stop_flag and not rospy.is_shutdown():
            now = time.time()

            # 1. 定期衰减
            if now - self.last_decay_time >= self.decay_interval:
                for m in self.managers.values():
                    m.decay_affinity()
                self.last_decay_time = now

            # 2. 异步处理互动事件
            try:
                oid, evt = self.event_queue.get_nowait()
                if oid in self.managers:
                    new_score = self.managers[oid].interact(evt)

                    # 阈值触发 + 冷却
                    if new_score >= 85 and (now - self.last_trigger_time > self.cooldown):
                        rospy.loginfo(f"[AffinityService] 🎉 亲密度({new_score}) ≥ 85，触发动作")

                        # 发布动作 + 回复
                        action_msg = String()
                        action_msg.data = json.dumps({
                            "type": "detect",
                            "object": "None",
                            "action": ["wave"],
                            "Play": ["detect"],
                            "response": "好开心啊！"
                        }, ensure_ascii=False)
                        self.result_pub.publish(action_msg)
                        rospy.loginfo("🐶 发布亲密度触发动作: %s" % action_msg.data)

                        self.last_trigger_time = now

            except Exception:
                pass

            time.sleep(0.2)

    def stop(self):
        self._stop_flag = True


# ====================== 独立运行入口 ======================
if __name__ == "__main__":
    rospy.init_node("affinity_system", anonymous=True)

    db = AffinityDB("affinity_state.json")
    owners = ["101"]  # 可配置多个主人

    service = AffinityService(db, owners)
    service.start()

    rospy.loginfo("✅ 亲密度系统已启动，等待 ROS 话题事件...")

    try:
        rospy.spin()
    except KeyboardInterrupt:
        service.stop()
        db.close()
        rospy.loginfo("❌ 亲密度系统已关闭")
