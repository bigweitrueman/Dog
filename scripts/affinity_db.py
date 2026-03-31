#affinity_db.py
import json
import os
from datetime import datetime

class AffinityDB:
    def __init__(self, file_path="affinity_state.json"):
        self.file_path = file_path
        self.data = self._load_data()

    def _load_data(self):
        """从 JSON 文件加载数据"""
        if os.path.exists(self.file_path):
            with open(self.file_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
                # 把 last_update/last_interaction 还原成 datetime 对象
                for oid, info in raw.items():
                    if info.get("last_update"):
                        info["last_update"] = datetime.fromisoformat(info["last_update"])
                    if info.get("last_interaction"):
                        info["last_interaction"] = datetime.fromisoformat(info["last_interaction"])
                return raw
        return {}

    def _save_data(self):
        """保存数据到 JSON 文件"""
        dump_data = {}
        for oid, info in self.data.items():
            dump_data[oid] = {
                "affinity": info["affinity"],
                "last_update": info["last_update"].isoformat() if info.get("last_update") else None,
                "last_interaction": info["last_interaction"].isoformat() if info.get("last_interaction") else None
            }
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(dump_data, f, ensure_ascii=False, indent=2)

    def get_affinity(self, owner_id):
        """获取亲密度"""
        oid = str(owner_id)
        return self.data.get(oid, {}).get("affinity", None)

    def save_affinity(self, owner_id, affinity_value):
        """更新/插入亲密度"""
        oid = str(owner_id)
        now = datetime.now()
        if oid not in self.data:
            self.data[oid] = {}
        self.data[oid]["affinity"] = affinity_value
        self.data[oid]["last_update"] = now
        self.data[oid]["last_interaction"] = now
        self._save_data()

    def update_interaction_time(self, owner_id):
        """更新最后互动时间"""
        oid = str(owner_id)
        if oid in self.data:
            self.data[oid]["last_interaction"] = datetime.now()
            self._save_data()

    def get_last_interaction(self, owner_id):
        """获取上次互动时间"""
        oid = str(owner_id)
        return self.data.get(oid, {}).get("last_interaction", None)

    def ensure_owner_record(self, owner_id, default_affinity=50):
        """确保有初始记录"""
        if self.get_affinity(owner_id) is None:
            self.save_affinity(owner_id, default_affinity)

    def close(self):
        """JSON版不需要特殊关闭"""
        pass
