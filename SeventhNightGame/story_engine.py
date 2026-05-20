# story_engine.py
# 剧情引擎：加载 JSON，管理节点跳转，应用效果

import json

class StoryEngine:
    def __init__(self, json_path, game_state):
        """
        :param json_path: story.json 的文件路径
        :param game_state: GameState 实例（用于修改 san/per/物品/标志）
        """
        with open(json_path, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        self.current_node_id = self.data["start_node"]
        self.state = game_state   # 引用游戏状态

    def get_current_node(self):
        """返回当前节点的字典（包含 type, content, options 等）"""
        return self.data["nodes"][self.current_node_id]

    def advance_paragraph(self):
        """
        用于段落节点：根据当前节点的 next_node 跳转
        :return: 新的当前节点字典
        """
        node = self.get_current_node()
        if node["type"] != "paragraph":
            raise ValueError(f"当前节点不是段落，不能调用 advance_paragraph()")

        # 如果有即时效果（例如进入该段落自动触发），在这里应用
        if "effect" in node:
            self._apply_effect(node["effect"])

        # 跳转到下一个节点
        next_id = node.get("next_node")
        if next_id is None:
            # 游戏结束，可以返回 None 或者一个特殊节点
            return None
        self.current_node_id = next_id
        return self.get_current_node()

    def choose_option(self, option_index):
        """
        用于选项节点：根据玩家选择的选项进行跳转，并应用该选项的 effect
        :param option_index: 玩家选择的选项索引（从0开始）
        :return: 新的当前节点字典
        """
        node = self.get_current_node()
        if node["type"] != "choice":
            raise ValueError(f"当前节点不是选项，不能调用 choose_option()")

        options = node["options"]
        if option_index < 0 or option_index >= len(options):
            raise IndexError("选项索引超出范围")

        chosen = options[option_index]
        # 应用选项的效果（修改状态）
        if "effect" in chosen:
            self._apply_effect(chosen["effect"])

        # 跳转到选项指定的下一节点
        next_id = chosen["next_node"]
        if next_id is None:
            return None
        self.current_node_id = next_id
        return self.get_current_node()

    def _apply_effect(self, effect):
        """
        解析 effect 字典，并调用 state 的对应方法
        effect 的格式示例：
        {
            "san_delta": -5,
            "per_delta": 2,
            "add_item": "copper_card_I",
            "remove_item": "old_key",
            "flag": "met_stranger",
            "flag_value": true      # 可选，默认为 true
        }
        """
        if "san_delta" in effect:
            self.state.change_san(effect["san_delta"])
        if "per_delta" in effect:
            self.state.change_per(effect["per_delta"])
        if "add_item" in effect:
            self.state.add_item(effect["add_item"])
        if "remove_item" in effect:
            self.state.remove_item(effect["remove_item"])
        if "flag" in effect:
            value = effect.get("flag_value", True)
            self.state.set_flag(effect["flag"], value)