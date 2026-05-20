# state.py
# 游戏状态管理模块：负责保存玩家当前的理智值(san)、感知值(per)、持有物品、剧情标志等

class GameState:
    """游戏状态类，所有可变数据集中管理"""

    def __init__(self):
        # 基础属性
        self.san = 80          # 理智值 (0-100)，影响看到的描述是否恐怖
        self.per = 50          # 感知值 (0-100)，随调查次数增加，影响能否发现隐藏线索
        self.inventory = []    # 持有的物品列表，如 ["铜卡I", "旧校报"]
        self.flags = {}        # 剧情标志字典，如 {"met_blackcoat": True, "talked_senior": False}

        # 可选：记录总检查次数（用于增加 per 值）
        self.investigation_count = 0

    # ----- san 值操作 -----
    def change_san(self, delta):
        """
        改变理智值，delta 可为正或负
        自动限制在 0-100 范围内
        """
        self.san += delta
        if self.san > 100:
            self.san = 100
        elif self.san < 0:
            self.san = 0
        # 这里可以预留一个钩子，未来成就系统可以监听 san 变化
        # 比如 self._on_san_changed(delta)

    def set_san(self, value):
        """直接设置 san 值（谨慎使用）"""
        self.san = max(0, min(100, value))

    # ----- per 值操作 -----
    def change_per(self, delta):
        """改变感知值，通常为正（调查增加感知）"""
        self.per += delta
        if self.per > 100:
            self.per = 100
        elif self.per < 0:
            self.per = 0

    def set_per(self, value):
        self.per = max(0, min(100, value))

    # ----- 调查计数（自动提升 per）-----
    def add_investigation(self, count=1):
        """
        增加调查次数，每次调查（检查物品/对话）都会增加次数，
        并自动按比例增加 per 值（例如每调查5次增加1点 per，可自定义规则）
        """
        self.investigation_count += count
        # 规则：每调查 2 次，per 增加 1 点（最多100）
        new_per = 50 + self.investigation_count //2
        if new_per > 100:
            new_per = 100
        self.per = new_per

    # ----- 物品管理 -----
    def add_item(self, item_name):
        """添加物品到背包，自动去重（可选）"""
        if item_name not in self.inventory:
            self.inventory.append(item_name)

    def remove_item(self, item_name):
        """从背包中移除物品"""
        if item_name in self.inventory:
            self.inventory.remove(item_name)

    def has_item(self, item_name):
        """检查是否持有某物品"""
        return item_name in self.inventory

    # ----- 剧情标志管理 -----
    def set_flag(self, flag_name, value=True):
        """设置剧情标志，例如 set_flag("door_unlocked", True)"""
        self.flags[flag_name] = value

    def get_flag(self, flag_name):
        """获取剧情标志的值，若不存在返回 False"""
        return self.flags.get(flag_name, False)

    def clear_flag(self, flag_name):
        """清除标志（设为 False 或删除）"""
        if flag_name in self.flags:
            self.flags[flag_name] = False

    # ----- 辅助方法：根据 san 值获取描述版本 -----
    def use_high_san_description(self):
        """
        判断当前是否应该使用高理智描述（san >= 60 为正常，否则为低理智恐怖描述）
        """
        return self.san >= 60

    def get_san_level(self):
        """返回理智等级描述，用于 UI 显示"""
        if self.san >= 80:
            return "稳定"
        elif self.san >= 60:
            return "稍有不妥"
        elif self.san >= 40:
            return "不安"
        elif self.san >= 20:
            return "恐惧"
        else:
            return "崩溃"

    # ----- 保存与加载（可选）-----
    def to_dict(self):
        """将状态转换为字典，便于保存游戏"""
        return {
            "san": self.san,
            "per": self.per,
            "inventory": self.inventory.copy(),
            "flags": self.flags.copy(),
            "investigation_count": self.investigation_count
        }

    def from_dict(self, data):
        """从字典恢复状态"""
        self.san = data.get("san", 80)
        self.per = data.get("per", 50)
        self.inventory = data.get("inventory", []).copy()
        self.flags = data.get("flags", {}).copy()
        self.investigation_count = data.get("investigation_count", 0)


# ----- 简单测试代码（当直接运行 state.py 时执行）-----
if __name__ == "__main__":
    state = GameState()
    print(f"初始状态: san={state.san}, per={state.per}, 物品={state.inventory}")

    state.change_san(-30)
    print(f"扣除30点san: san={state.san} (等级: {state.get_san_level()})")
    state.add_item("铜卡I")
    state.add_item("旧校报")
    print(f"持有物品: {state.inventory}")
    state.add_investigation(10)  # 调查10次
    print(f"调查后 per={state.per}")
    print(f"是否持有铜卡I? {state.has_item('铜卡I')}")
    print(f"是否持有金卡? {state.has_item('金卡')}")

    state.set_flag("found_copper", True)
    print(f"found_copper 标志: {state.get_flag('found_copper')}")
    print(f"不存在标志: {state.get_flag('fake_flag')}")

    # 测试保存与恢复
    saved = state.to_dict()
    new_state = GameState()
    new_state.from_dict(saved)
    print(f"恢复后状态: san={new_state.san}, per={new_state.per}, 物品={new_state.inventory}")