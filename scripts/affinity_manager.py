#affinity_manager.py
import time

class AffinityManager:
    def __init__(self, db, owner_id, min_affinity=50, max_affinity=100):
        self.db = db
        self.owner_id = owner_id

        # 确保数据库有该主人记录（默认50）
        self.db.ensure_owner_record(owner_id, default_affinity=50)

        self.affinity = db.get_affinity(owner_id)
        self.min_affinity = min_affinity
        self.max_affinity = max_affinity

        self.last_decay_time = time.time()

        # 配置参数
        self.decay_interval = 3600        # 每1小时衰减
        self.decay_amount = 1
        self.long_absence_threshold = 12 * 3600
        self.long_absence_bonus = 15

    def decay_affinity(self):
        """定时衰减某个主人的亲密度"""
        now = time.time()
        if now - self.last_decay_time >= self.decay_interval:
            self.affinity = max(self.min_affinity, self.affinity - self.decay_amount)
            self.db.save_affinity(self.owner_id, self.affinity)
            self.last_decay_time = now
            print(f"[亲密度衰减] 主人{self.owner_id} 当前亲密度: {self.affinity}")

    def interact(self, interaction_type):
        """互动加成（针对某个主人）"""
        now = time.time()
        last_interaction_db = self.db.get_last_interaction(self.owner_id)
        bonus = 0

        # 久别重逢奖励
        if last_interaction_db:
            diff_seconds = (now - last_interaction_db.timestamp())
            if diff_seconds > self.long_absence_threshold:
                bonus += self.long_absence_bonus

        # 根据互动类型加成
        if interaction_type == 'voice':
            bonus += 5
        elif interaction_type == 'game':
            bonus += 10

        self.affinity = min(self.max_affinity, self.affinity + bonus)

        # 保存到数据库
        self.db.save_affinity(self.owner_id, self.affinity)
        self.db.update_interaction_time(self.owner_id)

        print(f"[互动加成] 主人{self.owner_id} 类型:{interaction_type} +{bonus} → 当前亲密度:{self.affinity}")
        return self.affinity   # ✅ 返回当前最新亲密度
    def get_state(self):
        """返回该主人当前亲密度状态"""
        return "high" if self.affinity >= 80 else "normal"
