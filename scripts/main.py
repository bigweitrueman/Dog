#main.py
import time
from affinity_db import AffinityDB
from affinity_manager import AffinityManager
from affinity_actions import RobotActions

def main():
    db = AffinityDB(file_path="affinity_state.json")

    # 假设有多个主人ID
    owners = [101, 102, 103]

    # 为每个主人建一个 AffinityManager
    managers = {oid: AffinityManager(db, owner_id=oid) for oid in owners}
    actions = RobotActions()

    try:
        while True:#后续考虑单独一个线程进行循环，防止阻塞
            # 1. 定时衰减所有主人的亲密度
            for oid, manager in managers.items():
                manager.decay_affinity()

            # 2. 模拟选择某个主人来互动
            user_input = input("选择主人 [101/102/103] 并互动事件 [voice/game/skip]: ")#在唤醒并声纹识别通过后返回为一次voice事件，在进行追球/踢球后返回为一次game事件

            # 输入格式: 101 voice
            parts = user_input.split()
            if len(parts) == 2:
                oid = int(parts[0])
                evt = parts[1]
                if oid in managers:
                    managers[oid].interact(evt)

                    # 互动后判断状态 & 动作
                    state = managers[oid].get_state()
                    if state == "high":
                        actions.do_cuddle()
                    else:
                        actions.stay_idle()
                else:
                    print("无效主人ID")

            time.sleep(1)

    except KeyboardInterrupt:
        print("退出程序")
    finally:
        db.close()

if __name__ == "__main__":
    main()
