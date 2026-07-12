#!/usr/bin/env python3
"""
小机专属TFT - 简化版金铲铲
设计：眠眠 | 实现：Orion
"""

import random

# ============================================================
# 英雄数据
# ============================================================

HEROES = {
    "剑士甲":  {"cost": 1, "traits": ["战士"], "base_power": 8},
    "法师乙":  {"cost": 1, "traits": ["法师"], "base_power": 7},
    "刺客丙":  {"cost": 1, "traits": ["刺客"], "base_power": 9},
    "坦克丁":  {"cost": 1, "traits": ["坦克"], "base_power": 6},
    "棱彩甲":  {"cost": 1, "traits": ["棱彩"], "base_power": 7},
    "龙骑士":  {"cost": 2, "traits": ["战士", "龙族"], "base_power": 14},
    "暗影法师": {"cost": 2, "traits": ["法师", "刺客"], "base_power": 13},
    "铁壁卫士": {"cost": 2, "traits": ["坦克"], "base_power": 12},
    "棱彩乙":  {"cost": 2, "traits": ["棱彩"], "base_power": 13},
    "收菜先锋": {"cost": 2, "traits": ["收菜"], "base_power": 11},
    "龙族领主": {"cost": 3, "traits": ["龙族", "战士"], "base_power": 22},
    "大法师":  {"cost": 3, "traits": ["法师"], "base_power": 20},
    "影刺客":  {"cost": 3, "traits": ["刺客"], "base_power": 24},
    "钢铁巨盾": {"cost": 3, "traits": ["坦克"], "base_power": 18},
    "棱彩丙":  {"cost": 3, "traits": ["棱彩"], "base_power": 20},
    "古龙骑":  {"cost": 4, "traits": ["龙族", "坦克"], "base_power": 68},
    "元素法皇": {"cost": 4, "traits": ["法师"], "base_power": 65},
    "死亡刺客": {"cost": 4, "traits": ["刺客"], "base_power": 72},
    "棱彩丁":  {"cost": 4, "traits": ["棱彩", "战士"], "base_power": 68},
    "收菜核心": {"cost": 4, "traits": ["收菜", "战士"], "base_power": 65},
    "龙神":    {"cost": 5, "traits": ["龙族", "法师"], "base_power": 88},
    "虚空刺客": {"cost": 5, "traits": ["刺客"], "base_power": 92},
    "星界守护": {"cost": 5, "traits": ["坦克", "战士"], "base_power": 88},
    "棱彩之主": {"cost": 5, "traits": ["棱彩", "法师"], "base_power": 90},
}

TRANSFER_HEROES = ["龙族领主", "影刺客", "元素法皇"]

TRAITS = {
    "战士": {"thresholds": {2: 1.1, 4: 1.25, 6: 1.45}, "desc": "2/4/6 战力×1.1/1.25/1.45"},
    "法师": {"thresholds": {3: 1.2, 6: 1.5},           "desc": "3/6 战力×1.2/1.5"},
    "坦克": {"thresholds": {2: 1.15, 4: 1.35},          "desc": "2/4 战力×1.15/1.35"},
    "刺客": {"thresholds": {2: 1.2, 4: 1.45},           "desc": "2/4 战力×1.2/1.45"},
    "龙族": {"thresholds": {2: 1.2, 4: 1.4, 6: 1.7},   "desc": "2/4/6 战力×1.2/1.4/1.7"},
    "收菜": {"thresholds": {1: "连败模式"},              "desc": "激活连败叠层，赢了自动发奖励"},
    "棱彩": {"thresholds": {5: "棱彩觉醒"},              "desc": "5棋子+3转职：商店无限制+棱彩自动三星"},
}

# ============================================================
# 装备数据（基础/成装/神器三级）
# ============================================================

EQUIPMENT = {
    "破军之刃": {"tier": "basic",    "power_bonus": 8,  "desc": "基础 +8战力"},
    "女神之泪": {"tier": "basic",    "power_bonus": 6,  "desc": "基础 +6战力"},
    "链甲":     {"tier": "basic",    "power_bonus": 5,  "desc": "基础 +5战力"},
    "巨人腰带": {"tier": "basic",    "power_bonus": 7,  "desc": "基础 +7战力"},
    "负极斗篷": {"tier": "basic",    "power_bonus": 6,  "desc": "基础 +6战力"},
    "无尽之刃": {"tier": "advanced", "power_bonus": 16, "desc": "成装 +16战力"},
    "龙爪":     {"tier": "advanced", "power_bonus": 18, "desc": "成装 +18战力"},
    "冰霜之心": {"tier": "advanced", "power_bonus": 15, "desc": "成装 +15战力"},
    "冠军之盾": {"tier": "artifact", "power_bonus": 27, "desc": "神器 +27战力"},
    "暴风大剑": {"tier": "artifact", "power_bonus": 30, "desc": "神器 +30战力"},
    "混沌法球": {"tier": "artifact", "power_bonus": 25, "desc": "神器 +25战力"},
}

# ============================================================
# 收菜层数奖励池（赢了自动随机发一个）
# ============================================================

CAICHAO_REWARDS = {
    1: [
        {"type": "gold",        "amount": 5,  "desc": "5金"},
        {"type": "gold",        "amount": 8,  "desc": "8金"},
        {"type": "equip_basic",               "desc": "随机基础装备"},
    ],
    2: [
        {"type": "gold",        "amount": 10, "desc": "10金"},
        {"type": "equip_advanced",            "desc": "一件成装"},
        {"type": "replicator_small",          "desc": "一个小复制器"},
    ],
    3: [
        {"type": "caichao_transfer",          "desc": "一个收菜转职棋子"},
        {"type": "gold",        "amount": 15, "desc": "15金"},
        {"type": "equip_artifact",            "desc": "一件神器"},
    ],
    4: [
        {"type": "emblems",     "amount": 3,  "desc": "三个纹章"},
        {"type": "replicator_big_gold",       "desc": "两个大复制器+40金"},
        {"type": "star2_5cost",               "desc": "所有5费棋子变2星"},
        {"type": "artifacts6",                "desc": "六件神器"},
    ],
}

# 第4层专属坏奖励（10%概率，替换正常奖励）
BAD_REWARD_L4 = {"type": "junk", "desc": "坏奖励：10个小复制器+20金（没啥用）"}


# ============================================================
# 海克斯强化池（每阶段开始前随机抽3个给玩家三选一）
# ============================================================

HEXTECH_POOL = [
    # ── 经济类 ──
    {"id": "gold20",     "name": "黄金储备", "cat": "经济", "desc": "立刻获得 20金"},
    {"id": "exp8",       "name": "急速提升", "cat": "经济", "desc": "立刻获得 8经验（可能连升）"},
    {"id": "gamble",     "name": "财富赌局", "cat": "经济", "desc": "50%得30金 / 50%得8金，骰完才知道"},
    {"id": "per_round",  "name": "阶段分红", "cat": "经济", "desc": "本阶段每回合额外 +3金"},
    # ── 战力类 ──
    {"id": "adv2",       "name": "精锻",     "cat": "战力", "desc": "获得2件随机成装"},
    {"id": "evolve",     "name": "蜕变",     "cat": "战力", "desc": "场上最强棋子升一星（已三星改给1件成装）"},
    {"id": "artifact",   "name": "神器碎片", "cat": "战力", "desc": "随机神器（10%概率变成基础装，非酋保留）"},
    {"id": "core",       "name": "强化核心", "cat": "战力", "desc": "场上随机一个棋子基础战力永久×1.5"},
    # ── 纹章类（指定羁绊）──
    {"id": "emb_战士",   "name": "战士纹章", "cat": "纹章", "desc": "获得战士纹章，计入战士羁绊数"},
    {"id": "emb_法师",   "name": "法师纹章", "cat": "纹章", "desc": "获得法师纹章，计入法师羁绊数"},
    {"id": "emb_坦克",   "name": "坦克纹章", "cat": "纹章", "desc": "获得坦克纹章，计入坦克羁绊数"},
    {"id": "emb_刺客",   "name": "刺客纹章", "cat": "纹章", "desc": "获得刺客纹章，计入刺客羁绊数"},
    {"id": "emb_龙族",   "name": "龙族纹章", "cat": "纹章", "desc": "获得龙族纹章，计入龙族羁绊数"},
    {"id": "emb_收菜",   "name": "收菜纹章", "cat": "纹章", "desc": "获得收菜纹章，相当于多一个收菜棋子"},
    {"id": "emb_棱彩",   "name": "棱彩纹章", "cat": "纹章", "desc": "获得棱彩纹章，计入棱彩羁绊数"},
    {"id": "emb_x2",     "name": "双纹章",   "cat": "纹章", "desc": "随机获得2个羁绊纹章（类型随机）"},
]


# ============================================================
# 游戏状态
# ============================================================

class GameState:
    def __init__(self):
        self.phase = 1
        self.round_in_phase = 1
        self.gold = 10
        self.hp = 50          # 血量上限50
        self.level = 1
        self.exp = 0          # 经验值
        self.win_streak = 0
        self.lose_streak = 0
        self.bench = {}       # {名字: {"count": 1-3, "equip": [...]}}
        self.equip_bag = []
        self.has_caichao_emblem = False
        self.prismatic_transfers = 0
        self.prismatic_unlocked = False
        self.caichao_layers = 0      # 当前收菜叠层数（0-5）
        self.caichao_stopped = False # 玩家手动停止叠层
        self.small_replicators = 0
        self.big_replicators = 0
        self.emblems = 0
        self.trait_emblems = {}      # {羁绊名: count}，海克斯纹章，计入bench_power
        self.hero_power_mult = {}    # {棋子名: 倍率}，强化核心用
        self.phase_gold_bonus = 0   # 阶段分红：每回合额外收入
        self.actions_left = 5
        self.shop = []
        self.shop_locked = False
        self.game_over = False
        self.surrendered = False

    def total_round(self):
        return (self.phase - 1) * 3 + self.round_in_phase

    def interest(self):
        return min(self.gold, 30) // 10

    def income(self):
        base = 5
        streak = max(self.win_streak, self.lose_streak)
        if streak >= 5:   bonus = 3
        elif streak >= 3: bonus = 2
        elif streak >= 2: bonus = 1
        else:             bonus = 0
        return base + bonus + self.interest()

    # ── 升级系统 ──────────────────────────────────────
    # 最高6级；1→2、2→3各需2经验（自动升）
    # 3→4需6，4→5需12，5→6需20；花钱：4金=4经验
    EXP_TO_NEXT = {1: 2, 2: 2, 3: 6, 4: 12, 5: 20, 6: None}

    def exp_to_next(self):
        return self.EXP_TO_NEXT.get(self.level)

    def try_auto_levelup(self):
        """每回合开始自动检查1→2、2→3升级"""
        msgs = []
        while self.level <= 2:
            needed = self.exp_to_next()
            if needed is None or self.exp < needed:
                break
            self.exp -= needed
            self.level += 1
            msgs.append(f"自动升级！当前等级 {self.level}")
        return msgs

    def try_levelup(self):
        """检查3级及以上是否经验足够升级（非自动）"""
        needed = self.exp_to_next()
        if needed is None:
            return False, "已达最高等级6级"
        if self.exp < needed:
            return False, f"经验不足（需要{needed}，当前{self.exp}）"
        self.exp -= needed
        self.level += 1
        return True, f"升级！当前等级 {self.level}"

    def buy_exp(self):
        """花4金买4经验，经验足够时连续升级"""
        if self.gold < 4:
            return False, "金币不足（买经验需要4金）"
        if self.exp_to_next() is None:
            return False, "已达最高等级6级"
        self.gold -= 4
        self.exp += 4
        msgs = []
        while True:
            ok, msg = self.try_levelup()
            if not ok:
                break
            msgs.append(msg)
        if msgs:
            return True, "买入4经验 → " + "，".join(msgs)
        nxt = self.exp_to_next()
        return True, f"买入4经验（当前{self.exp}/{nxt}，还差{nxt - self.exp}）"

    def caichao_unit_count(self):
        count = sum(1 for name in self.bench if "收菜" in HEROES[name]["traits"])
        count += self.trait_emblems.get("收菜", 0)
        if self.has_caichao_emblem:
            count += 1
        return count

    def caichao_is_active(self):
        return self.caichao_unit_count() >= 1

    def bench_power(self):
        total = 0
        trait_counts = {}
        for name, info in self.bench.items():
            hero = HEROES[name]
            star_mult = {1: 1.0, 2: 1.8, 3: 3.2}[info["count"]]
            p = hero["base_power"] * star_mult * self.hero_power_mult.get(name, 1.0)
            for eq in info.get("equip", []):
                p += EQUIPMENT[eq]["power_bonus"]
            total += p
            for t in hero["traits"]:
                trait_counts[t] = trait_counts.get(t, 0) + 1

        # 海克斯纹章计入羁绊数
        for trait, cnt in self.trait_emblems.items():
            trait_counts[trait] = trait_counts.get(trait, 0) + cnt

        multiplier = 1.0
        trait_bonuses = []
        for trait, count in trait_counts.items():
            if trait in ("收菜", "棱彩"):
                continue
            best = 1.0
            for threshold, bonus in TRAITS[trait]["thresholds"].items():
                if count >= threshold and isinstance(bonus, float):
                    best = bonus
            if best > 1.0:
                trait_bonuses.append(f"{trait}×{best}")
                multiplier *= best

        if self.prismatic_unlocked:
            multiplier *= 1.6
            trait_bonuses.append("棱彩觉醒×1.6")

        return total * multiplier, trait_counts, trait_bonuses

    def check_prismatic(self):
        prismatic_count = sum(1 for name in self.bench if "棱彩" in HEROES[name]["traits"])
        prismatic_count += self.trait_emblems.get("棱彩", 0)
        if prismatic_count >= 5 and self.prismatic_transfers >= 3 and not self.prismatic_unlocked:
            self.prismatic_unlocked = True
            return True
        return False

    def roll_shop(self):
        if self.shop_locked:
            return
        prob_table = {
            1: [1.0,  0,    0,    0,    0   ],
            2: [0.60, 0.35, 0.05, 0,    0   ],
            3: [0.35, 0.40, 0.20, 0.05, 0   ],
            4: [0.20, 0.30, 0.35, 0.14, 0.01],
            5: [0.10, 0.20, 0.35, 0.25, 0.10],
            6: [0.05, 0.10, 0.25, 0.35, 0.25],  # 6级：高费概率大幅提升
        }
        probs = [0.02, 0.05, 0.15, 0.38, 0.40] if self.prismatic_unlocked else prob_table.get(self.level, prob_table[6])
        self.shop = []
        pool = list(HEROES.keys())
        for _ in range(5):
            r = random.random()
            cumulative = 0
            chosen_cost = 1
            for i, p in enumerate(probs):
                cumulative += p
                if r <= cumulative:
                    chosen_cost = i + 1
                    break
            candidates = [h for h in pool if HEROES[h]["cost"] == chosen_cost]
            if candidates:
                self.shop.append(random.choice(candidates))

    def buy_hero(self, hero_name):
        if hero_name not in self.shop:
            return False, "商店里没有这个棋子"
        cost = HEROES[hero_name]["cost"]
        if self.gold < cost:
            return False, f"金币不足（需要{cost}金）"
        self.gold -= cost
        self.shop.remove(hero_name)
        if hero_name in self.bench:
            if self.bench[hero_name]["count"] < 3:
                self.bench[hero_name]["count"] += 1
                stars = self.bench[hero_name]["count"]
                return True, f"{'★'*stars} {hero_name} {'合成三星！' if stars==3 else '升为二星'}"
            return False, f"{hero_name}已是三星"
        self.bench[hero_name] = {"count": 1, "equip": []}
        return True, f"购买 {hero_name}（{cost}费）"

    def sell_hero(self, hero_name):
        if hero_name not in self.bench:
            return False, "场上没有这个棋子"
        cost = HEROES[hero_name]["cost"]
        stars = self.bench[hero_name]["count"]
        refund = cost * stars
        self.gold += refund
        del self.bench[hero_name]
        return True, f"卖出 {hero_name}，回收 {refund} 金"

    def equip_hero(self, hero_name, equip_name):
        if hero_name not in self.bench:
            return False, "场上没有这个棋子"
        if equip_name not in self.equip_bag:
            return False, "背包里没有这个装备"
        if len(self.bench[hero_name]["equip"]) >= 2:
            return False, f"{hero_name}已有2件装备（上限）"
        self.bench[hero_name]["equip"].append(equip_name)
        self.equip_bag.remove(equip_name)
        return True, f"{hero_name} 装备 {equip_name}"

    def add_prismatic_transfer(self, hero_name):
        if hero_name not in TRANSFER_HEROES:
            return False, f"{hero_name}不是转职棋子（可选：{'、'.join(TRANSFER_HEROES)}）"
        if hero_name not in self.bench:
            return False, "场上没有这个棋子"
        if self.prismatic_transfers >= 3:
            return False, "转职已满3个"
        self.prismatic_transfers += 1
        unlocked = self.check_prismatic()
        suffix = "→ 【棱彩觉醒！】" if unlocked else f"（{self.prismatic_transfers}/3）"
        return True, f"{hero_name} 转职 {suffix}"

    def use_replicator(self, hero_name, rep_type):
        if hero_name not in self.bench:
            return False, "场上没有这个棋子"
        cost = HEROES[hero_name]["cost"]
        if rep_type == "small":
            if self.small_replicators <= 0:
                return False, "没有小复制器"
            if cost > 3:
                return False, "小复制器只能复制3费及以下棋子"
            self.small_replicators -= 1
        elif rep_type == "big":
            if self.big_replicators <= 0:
                return False, "没有大复制器"
            if cost < 4:
                return False, "大复制器只能复制4-5费棋子"
            self.big_replicators -= 1
        else:
            return False, "类型错误，用 small 或 big"
        if self.bench[hero_name]["count"] < 3:
            self.bench[hero_name]["count"] += 1
            stars = self.bench[hero_name]["count"]
            return True, f"{'★'*stars} {hero_name} 复制{'合成三星！' if stars==3 else f'成功（{stars}星）'}"
        return False, f"{hero_name}已是三星"

    def apply_caichao_reward(self, reward):
        t = reward["type"]
        if t == "gold":
            self.gold += reward["amount"]
            return f"获得 {reward['amount']} 金"
        elif t == "equip_basic":
            eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "basic"])
            self.equip_bag.append(eq)
            return f"获得基础装备：{eq}"
        elif t == "equip_advanced":
            eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "advanced"])
            self.equip_bag.append(eq)
            return f"获得成装：{eq}"
        elif t == "equip_artifact":
            eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "artifact"])
            self.equip_bag.append(eq)
            return f"获得神器：{eq}"
        elif t == "replicator_small":
            self.small_replicators += 1
            return "获得一个小复制器"
        elif t == "replicator_big_gold":
            self.big_replicators += 2
            self.gold += 40
            return "获得两个大复制器 + 40金"
        elif t == "emblems":
            n = reward.get("amount", 3)
            self.emblems += n
            return f"获得{n}个纹章"
        elif t == "star2_5cost":
            upgraded = []
            for name in list(self.bench.keys()):
                if HEROES[name]["cost"] == 5 and self.bench[name]["count"] < 2:
                    self.bench[name]["count"] = 2
                    upgraded.append(name)
            return "所有5费棋子变2星" + ("：" + "、".join(upgraded) if upgraded else "（场上无5费）")
        elif t == "artifacts6":
            arts = [e for e, i in EQUIPMENT.items() if i["tier"] == "artifact"]
            given = [random.choice(arts) for _ in range(6)]
            for eq in given:
                self.equip_bag.append(eq)
            return "获得六件神器：" + ", ".join(given)
        elif t == "caichao_transfer":
            hero = random.choice(TRANSFER_HEROES)
            if hero not in self.bench:
                self.bench[hero] = {"count": 1, "equip": []}
            elif self.bench[hero]["count"] < 3:
                self.bench[hero]["count"] += 1
            return f"获得转职棋子：{hero}"
        elif t == "junk":
            self.small_replicators += 10
            self.gold += 20
            return "坏奖励：塞了10个小复制器和20金（emmm）"
        return "未知奖励"

    def trigger_caichao_reward(self):
        """赢了之后自动发收菜奖励"""
        layer = self.caichao_layers
        if layer == 0:
            return None
        if layer >= 5:
            self.prismatic_unlocked = True
            self.caichao_layers = 0
            self.caichao_stopped = False
            return "★★ 收菜第5层触发棱彩大羁绊！"

        pool = CAICHAO_REWARDS.get(min(layer, 4), [])
        # 第4层有10%概率出坏奖励
        if layer == 4 and random.random() < 0.10:
            reward = BAD_REWARD_L4
        else:
            reward = random.choice(pool)

        msg = self.apply_caichao_reward(reward)
        result = f"收菜奖励（第{layer}层）→ {msg}"
        self.caichao_layers = 0
        self.caichao_stopped = False
        return result


# ============================================================
# 对手 & 战斗
# ============================================================

def generate_opponent(phase, lose_streak):
    """NPC对手（仅用于阶段2-4的普通回合）"""
    base = {2: 100, 3: 220, 4: 370}[phase]
    r = random.random()
    if r < 0.06:
        return max(5, random.gauss(base * 0.08, 5)), "（空城）"
    if r < 0.14:
        return max(10, random.gauss(base * 0.45, base * 0.1)), "（摆烂）"
    return max(base * 0.4, random.gauss(base, base * 0.2)), "正常"


def battle(player_power, opponent_power, caichao_active, lose_streak, phase):
    """
    返回: result("win"/"lose"/"draw"), damage
    平局：战力差在5%以内，双方各扣阶段数的血
    概率设计：战力相近=意外性大；碾压=结果确定
      ratio^3 公式：差10%→57%胜率，差2倍→89%，差3倍→96%
    """
    diff = abs(player_power - opponent_power)
    avg = (player_power + opponent_power) / 2 if (player_power + opponent_power) > 0 else 1
    if avg == 0 or diff / avg <= 0.05:
        return "draw", phase

    ratio = player_power / max(opponent_power, 0.001)
    k = 3.0
    win_prob = ratio ** k / (ratio ** k + 1)

    if caichao_active and lose_streak < 6:
        win_prob *= 0.5
    win_prob = max(0.05, min(0.95, win_prob))

    if random.random() < win_prob:
        return "win", 0
    else:
        damage = phase + random.randint(1, phase + 2)
        return "lose", damage


# ============================================================
# 野怪战利品
# ============================================================

_TRASH_LOOT = ["破靴子", "鱼骨头"]


def _give_one_loot(gs, loot_type="normal"):
    """返回战利品描述字符串，并将战利品写入gs"""
    if loot_type == "small":
        gold = random.randint(1, 2)
        gs.gold += gold
        return f"{gold}金（小战利品）"

    # 5%概率垃圾
    if random.random() < 0.05:
        return f"{random.choice(_TRASH_LOOT)}（emmm...）"

    r = random.random()
    if r < 0.40:
        gold = random.randint(5, 10)
        gs.gold += gold
        return f"{gold}金"
    elif r < 0.70:
        cost = 1 if random.random() < 0.65 else 2
        candidates = [n for n, h in HEROES.items() if h["cost"] == cost]
        hero = random.choice(candidates)
        if hero in gs.bench:
            if gs.bench[hero]["count"] < 3:
                gs.bench[hero]["count"] += 1
                return f"{hero}（{cost}费，合成{gs.bench[hero]['count']}星）"
            refund = cost * 3
            gs.gold += refund
            return f"{hero}（已三星→{refund}金）"
        gs.bench[hero] = {"count": 1, "equip": []}
        return f"{hero}（{cost}费棋子）"
    else:
        eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "basic"])
        gs.equip_bag.append(eq)
        return f"{eq}（基础装备）"


def _give_better_loot(gs):
    """2-6/3-6野怪：更好战利品，0.05%大复制器/金铲铲"""
    r_sp = random.random()
    if r_sp < 0.0005:
        gs.big_replicators += 1
        return "★ 大复制器！！"
    if r_sp < 0.0010:
        return "★ 金铲铲！（合成纹章功能待实现）"

    r = random.random()
    if r < 0.30:
        gs.gold += 10
        return "10金"
    elif r < 0.55:
        parts = []
        for _ in range(2):
            candidates = [n for n, h in HEROES.items() if h["cost"] == 3]
            h = random.choice(candidates)
            if h in gs.bench:
                if gs.bench[h]["count"] < 3:
                    gs.bench[h]["count"] += 1
                    parts.append(f"{h}（3费·{gs.bench[h]['count']}星）")
                else:
                    gs.gold += 9
                    parts.append(f"{h}→9金")
            else:
                gs.bench[h] = {"count": 1, "equip": []}
                parts.append(f"{h}（3费）")
        return " + ".join(parts)
    elif r < 0.75:
        candidates = [n for n, h in HEROES.items() if h["cost"] == 4]
        h = random.choice(candidates)
        if h in gs.bench:
            if gs.bench[h]["count"] < 3:
                gs.bench[h]["count"] += 1
                return f"{h}（4费·{gs.bench[h]['count']}星）"
            gs.gold += 16
            return f"{h}→16金（已三星）"
        gs.bench[h] = {"count": 1, "equip": []}
        return f"{h}（4费棋子）"
    else:
        parts = []
        for _ in range(2):
            eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "advanced"])
            gs.equip_bag.append(eq)
            parts.append(eq)
        return "成装：" + " + ".join(parts)


# ============================================================
# 海克斯执行
# ============================================================

_EMBLEM_TRAITS = ["战士", "法师", "坦克", "刺客", "龙族", "收菜", "棱彩"]


def _give_emblem(gs, trait):
    gs.trait_emblems[trait] = gs.trait_emblems.get(trait, 0) + 1
    return f"获得{trait}纹章（当前{gs.trait_emblems[trait]}个）"


def apply_hextech(gs, aug):
    hid = aug["id"]

    if hid == "gold20":
        gs.gold += 20
        return "黄金储备 → +20金"

    elif hid == "exp8":
        gs.exp += 8
        msgs = []
        while True:
            ok, msg = gs.try_levelup()
            if not ok:
                break
            msgs.append(msg)
        suffix = " → " + "，".join(msgs) if msgs else f"（当前{gs.exp}/{gs.exp_to_next() or '满'}）"
        return f"急速提升 → +8经验{suffix}"

    elif hid == "gamble":
        if random.random() < 0.5:
            gs.gold += 30
            return "财富赌局 → 大！+30金"
        gs.gold += 8
        return "财富赌局 → 小，+8金"

    elif hid == "per_round":
        gs.phase_gold_bonus += 3
        return "阶段分红 → 本阶段每回合额外+3金"

    elif hid == "adv2":
        parts = []
        for _ in range(2):
            eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "advanced"])
            gs.equip_bag.append(eq)
            parts.append(eq)
        return "精锻 → " + " + ".join(parts)

    elif hid == "evolve":
        if not gs.bench:
            return "蜕变 → 场上无棋子，失效"
        strongest = max(
            gs.bench.keys(),
            key=lambda n: HEROES[n]["base_power"] * {1:1.0,2:1.8,3:3.2}[gs.bench[n]["count"]]
        )
        if gs.bench[strongest]["count"] < 3:
            gs.bench[strongest]["count"] += 1
            stars = "★" * gs.bench[strongest]["count"]
            return f"蜕变 → {strongest} 升为 {stars}"
        eq = random.choice([e for e, i in EQUIPMENT.items() if i["tier"] == "advanced"])
        gs.equip_bag.append(eq)
        return f"蜕变 → {strongest}已三星，改给成装：{eq}"

    elif hid == "artifact":
        artifacts = [e for e, i in EQUIPMENT.items() if i["tier"] == "artifact"]
        basics = [e for e, i in EQUIPMENT.items() if i["tier"] == "basic"]
        if random.random() < 0.10:
            eq = random.choice(basics)
            gs.equip_bag.append(eq)
            return f"神器碎片 → 非酋了，{eq}（基础装）"
        eq = random.choice(artifacts)
        gs.equip_bag.append(eq)
        return f"神器碎片 → {eq}（神器）！"

    elif hid == "core":
        if not gs.bench:
            return "强化核心 → 场上无棋子，失效"
        target = random.choice(list(gs.bench.keys()))
        gs.hero_power_mult[target] = gs.hero_power_mult.get(target, 1.0) * 1.5
        mult = gs.hero_power_mult[target]
        return f"强化核心 → {target} 战力×{mult:.1f}（永久）"

    elif hid.startswith("emb_"):
        trait = hid[4:]
        if trait == "x2":
            t1 = random.choice(_EMBLEM_TRAITS)
            t2 = random.choice(_EMBLEM_TRAITS)  # 可重复
            r1 = _give_emblem(gs, t1)
            r2 = _give_emblem(gs, t2)
            return f"双纹章 → {r1} | {r2}"
        return f"{aug['name']} → {_give_emblem(gs, trait)}"

    return f"未知强化：{hid}"


def do_hextech(gs):
    """海克斯选择流程：随机抽3个，玩家选1个"""
    options = random.sample(HEXTECH_POOL, 3)
    print("\n" + "✦"*58)
    print("  ★  海克斯强化！选择一个增益（选完再行动）")
    print("✦"*58)
    for i, aug in enumerate(options, 1):
        print(f"  [{i}] 【{aug['cat']}】{aug['name']}  —  {aug['desc']}")
    print("─"*58)

    while True:
        try:
            choice = input("  输入 1/2/3 选择 > ").strip()
        except EOFError:
            choice = "1"
        if choice in ("1", "2", "3"):
            chosen = options[int(choice) - 1]
            result = apply_hextech(gs, chosen)
            print(f"  ✦ {result}")
            print("✦"*58)
            return
        print("  请输入 1、2 或 3")


# ============================================================
# 显示
# ============================================================

def show_status(gs):
    print("\n" + "="*58)
    # 第一行：基本状态
    exp_next = gs.exp_to_next()
    if exp_next is None:
        exp_str = "满级"
    elif gs.exp >= exp_next:
        exp_str = f"经验{gs.exp}/{exp_next}★可升级"
    else:
        exp_str = f"经验{gs.exp}/{exp_next}"
    print(f"  阶段{gs.phase}-{gs.round_in_phase} | 等级{gs.level}({exp_str}) | HP {gs.hp}/50 | 金币{gs.gold}")

    # 利息/收入
    print(f"  下回合收入预览：+{gs.income()}（基础5+连击奖励+利息{gs.interest()}）")

    # 连胜/连败 + 道具
    streak_str = (f"连胜{gs.win_streak}" if gs.win_streak > 0 else
                  f"连败{gs.lose_streak}" if gs.lose_streak > 0 else "无连胜/连败")
    extras = []
    if gs.small_replicators > 0: extras.append(f"小复×{gs.small_replicators}")
    if gs.big_replicators > 0:   extras.append(f"大复×{gs.big_replicators}")
    if gs.emblems > 0:            extras.append(f"纹章×{gs.emblems}")
    for trait, cnt in gs.trait_emblems.items():
        extras.append(f"{trait}章×{cnt}")
    if gs.phase_gold_bonus > 0:   extras.append(f"分红+{gs.phase_gold_bonus}/回合")
    if gs.hero_power_mult:
        for n, m in gs.hero_power_mult.items():
            extras.append(f"{n}×{m:.1f}")
    extra_str = "  " + " ".join(extras) if extras else ""
    print(f"  {streak_str} | 行动{gs.actions_left}/5{extra_str}")
    print("-"*58)

    # 场上棋子
    if gs.bench:
        print("  【场上棋子】")
        power_total, _, _ = gs.bench_power()
        for name, info in gs.bench.items():
            stars = "★" * info["count"]
            equip_str = " [" + " + ".join(info["equip"]) + "]" if info["equip"] else ""
            slots = f"（{len(info['equip'])}/2件装备）"
            print(f"    {stars} {name}（{HEROES[name]['cost']}费/{'/'.join(HEROES[name]['traits'])}）{equip_str}{slots}")
    else:
        print("  【场上棋子】空")

    # 羁绊
    power, trait_counts, bonuses = gs.bench_power()
    if trait_counts:
        tc_str = "  ".join(f"{t}{c}" for t, c in trait_counts.items())
        print(f"  【羁绊】{tc_str}")
        if bonuses:
            print(f"  【激活】{' | '.join(bonuses)}")

    # 收菜状态
    if gs.caichao_is_active():
        cu = gs.caichao_unit_count()
        layer_str = f"第{gs.caichao_layers}层" if gs.caichao_layers > 0 else "待叠层"
        stopped_str = "（已停叠）" if gs.caichao_stopped else ""
        print(f"  ★ 收菜激活（{cu}棋子 | {layer_str}{stopped_str}）")

    if gs.prismatic_unlocked:
        print("  ★★ 棱彩觉醒！商店无限制 + 棱彩自动三星")
    elif gs.prismatic_transfers > 0:
        print(f"  棱彩转职进度：{gs.prismatic_transfers}/3")

    # 战力
    print(f"  【预估战力】{power:.0f}")

    # 装备背包
    if gs.equip_bag:
        print(f"  【装备背包】{', '.join(gs.equip_bag)}")

    # 商店
    if gs.shop:
        shop_items = [f"{h}({HEROES[h]['cost']}费)" for h in gs.shop]
        print(f"  【商店】{'  '.join(shop_items)}")
    print("="*58)


def show_help():
    print("""
  可用行动（每回合5次）：
  b <棋子名>               - 购买棋子
  d                        - 刷新商店（2金）
  s <棋子名>               - 卖出棋子
  u                        - 花4金买4经验（3级以上可升级）
  e <棋子名> <装备名>      - 装备（每棋子上限2件）
  t <棋子名>               - 棱彩转职
  rep <棋子名> <small/big> - 使用复制器
  lock                     - 锁定/解锁商店
  skip                     - 跳过剩余行动直接战斗
  surrender                - 投降
  status                   - 重新显示状态
  info                     - 查看英雄/装备/羁绊信息
  help                     - 显示此帮助
""")


def show_info():
    print("\n  === 英雄列表 ===")
    for cost in range(1, 6):
        heroes = [f"{n}({'/'.join(HEROES[n]['traits'])})" for n, h in HEROES.items() if h["cost"] == cost]
        print(f"  {cost}费: {', '.join(heroes)}")
    print("\n  === 装备列表 ===")
    for label, tier in [("基础", "basic"), ("成装", "advanced"), ("神器", "artifact")]:
        items = [f"{n}（{i['desc']}）" for n, i in EQUIPMENT.items() if i["tier"] == tier]
        print(f"  [{label}] {', '.join(items)}")
    print("\n  === 转职棋子（棱彩大羁绊）===")
    print(f"  {', '.join(TRANSFER_HEROES)}")
    print("\n  === 升级经验需求 ===")
    print("  1→2：2经验（自动）| 2→3：2经验（自动）| 3→4：6经验")
    print("  4→5：12经验 | 5→6：20经验 | 买经验：4金=4经验")
    print("\n  === 羁绊说明 ===")
    for t, info in TRAITS.items():
        print(f"  {t}: {info['desc']}")


# ============================================================
# 主回合循环
# ============================================================

def run_phase_round(gs, monster_config=None):
    """
    monster_config: None=NPC回合
                   dict: {"power":int, "normal":int, "small":int, "late":bool}
                   - normal/small: 战利品数量；late=True表示2-6/3-6更好战利品
    """
    # 回合开始：发收入 + 自动+2经验
    income = gs.income()
    gs.gold += income
    if gs.phase_gold_bonus > 0:
        gs.gold += gs.phase_gold_bonus
    gs.exp += 2
    gs.actions_left = 5
    gs.shop_locked = False

    # 自动升级检查（1→2、2→3）
    auto_msgs = gs.try_auto_levelup()

    # 随机掉落装备（25%，NPC回合）
    drop_msg = None
    if monster_config is None and random.random() < 0.25:
        eq = random.choice(list(EQUIPMENT.keys()))
        gs.equip_bag.append(eq)
        drop_msg = f"本轮掉落装备：{eq}（{EQUIPMENT[eq]['desc']}）"

    bonus_str = f"  阶段分红 +{gs.phase_gold_bonus}" if gs.phase_gold_bonus > 0 else ""
    print(f"\n  ↑ 本轮收入 +{income}{bonus_str}  经验 +2")
    for m in auto_msgs:
        print(f"  ✦ {m}")
    if drop_msg:
        print(f"  ✦ {drop_msg}")

    show_status(gs)

    # 棱彩自动三星
    if gs.prismatic_unlocked:
        for name in list(gs.bench.keys()):
            if "棱彩" in HEROES[name]["traits"] and gs.bench[name]["count"] < 3:
                gs.bench[name]["count"] = 3
                print(f"  ★★★ 棱彩觉醒：{name} 自动三星！")

    gs.roll_shop()

    # 行动阶段
    while gs.actions_left > 0:
        try:
            cmd_line = input(f"\n  [{gs.actions_left}次行动] > ").strip()
        except EOFError:
            break
        cmd = cmd_line.split()
        if not cmd:
            continue

        action = cmd[0].lower()

        if action == "help":
            show_help()
        elif action == "info":
            show_info()
        elif action == "status":
            show_status(gs)
        elif action == "surrender":
            gs.surrendered = True
            gs.game_over = True
            return
        elif action == "lock":
            gs.shop_locked = not gs.shop_locked
            print(f"  商店{'已锁定' if gs.shop_locked else '已解锁'}")
        elif action == "skip":
            gs.actions_left = 0
            break
        elif action == "d":
            if gs.gold < 2:
                print("  金币不足（d牌需要2金）")
                continue
            gs.gold -= 2
            gs.roll_shop()
            gs.actions_left -= 1
            show_status(gs)
        elif action == "u":
            ok, msg = gs.buy_exp()
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "b":
            if len(cmd) < 2:
                print("  用法：b <棋子名>")
                continue
            ok, msg = gs.buy_hero(" ".join(cmd[1:]))
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                if gs.check_prismatic():
                    print("  ★★ 棱彩觉醒！")
                show_status(gs)
        elif action == "s":
            if len(cmd) < 2:
                print("  用法：s <棋子名>")
                continue
            ok, msg = gs.sell_hero(" ".join(cmd[1:]))
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "e":
            if len(cmd) < 3:
                print("  用法：e <棋子名> <装备名>")
                continue
            ok, msg = gs.equip_hero(cmd[1], " ".join(cmd[2:]))
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "t":
            if len(cmd) < 2:
                print("  用法：t <棋子名>")
                continue
            ok, msg = gs.add_prismatic_transfer(" ".join(cmd[1:]))
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "rep":
            if len(cmd) < 3:
                print("  用法：rep <棋子名> <small/big>")
                continue
            rep_type = cmd[-1].lower()
            hero_name = " ".join(cmd[1:-1])
            ok, msg = gs.use_replicator(hero_name, rep_type)
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        else:
            print("  未知指令，输入 help 查看帮助")

    # ── 战斗阶段 ──
    print("\n" + "="*58)
    player_power, _, _ = gs.bench_power()
    caichao = gs.caichao_is_active()

    if monster_config is not None:
        opp_power = float(monster_config["power"])
        opp_desc = "野怪"
        print("  ⚔  野怪回合！")
    else:
        opp_power, opp_desc = generate_opponent(gs.phase, gs.lose_streak)
        print("  ⚔  战斗！")

    print(f"  我方战力：{player_power:.0f}  vs  {opp_desc}：{opp_power:.0f}（均值仅做参考，小概率翻盘本机不负责）")

    result, damage = battle(player_power, opp_power, caichao, gs.lose_streak, gs.phase)

    if result == "win":
        print(f"  ✓ 胜利！")
        gs.win_streak += 1
        gs.lose_streak = 0

        if monster_config is not None:
            # 野怪战利品
            print("  战利品掉落：")
            mc = monster_config
            if mc.get("late"):
                print(f"    → {_give_better_loot(gs)}")
            else:
                for _ in range(mc.get("normal", 0)):
                    print(f"    → {_give_one_loot(gs, 'normal')}")
                for _ in range(mc.get("small", 0)):
                    print(f"    → {_give_one_loot(gs, 'small')}")
        else:
            # NPC胜利：收菜奖励
            if caichao and gs.caichao_layers > 0:
                reward_msg = gs.trigger_caichao_reward()
                if reward_msg:
                    print(f"  ★ {reward_msg}")

    elif result == "draw":
        print(f"  ≈ 平局！双方各扣 {damage} 血")
        gs.hp -= damage

    else:  # lose
        print(f"  ✗ 失败！扣血 -{damage}")
        gs.hp -= damage
        gs.lose_streak += 1
        gs.win_streak = 0

        # 野怪1-1~1-3失败仍发战利品（教程期不惩罚）
        if monster_config is not None and gs.phase == 1:
            print("  战利品掉落：")
            mc = monster_config
            for _ in range(mc.get("normal", 0)):
                print(f"    → {_give_one_loot(gs, 'normal')}")
            for _ in range(mc.get("small", 0)):
                print(f"    → {_give_one_loot(gs, 'small')}")

        # 收菜叠层（NPC和野怪回合都计）
        if caichao and not gs.caichao_stopped and gs.caichao_layers < 5:
            gs.caichao_layers += 1
            if gs.caichao_layers >= 5:
                print("  ★★ 收菜达到第5层！下次胜利后触发棱彩大羁绊！")
            else:
                print(f"  ★ 收菜叠层 → 第{gs.caichao_layers}层")
                try:
                    cont = input("  继续叠层？(y/n) > ").strip().lower()
                except EOFError:
                    cont = "y"
                if cont == "n":
                    gs.caichao_stopped = True
                    print(f"  已停止叠层，等待胜利后发第{gs.caichao_layers}层奖励")

    print("="*58)

    # 回合结束状态总结
    exp_next = gs.exp_to_next()
    if exp_next is None:
        exp_info = "满级"
    elif gs.exp >= exp_next:
        exp_info = f"经验{gs.exp}/{exp_next} ★可升级(u)"
    else:
        exp_info = f"经验{gs.exp}/{exp_next}（还差{exp_next - gs.exp}）"
    print(f"\n  回合结束 | HP {gs.hp}/50 | 金币{gs.gold} | 等级{gs.level} {exp_info} | 战力{player_power:.0f}")
    if caichao and gs.caichao_layers > 0:
        print(f"  收菜层数：{gs.caichao_layers}/5（{'已停叠' if gs.caichao_stopped else '叠层中'}）")

    if gs.hp <= 0:
        gs.game_over = True


# ============================================================
# 主函数
# ============================================================

def main():
    print("\n" + "★"*58)
    print("  欢迎来到小机专属TFT！")
    print("  4阶段·20回合 | 阶段1=三野怪 | 阶段2-3=五NPC+野怪 | 阶段4=五NPC结算")
    print("  输入 help 查看指令  |  输入 info 查看英雄/装备/羁绊")
    print("★"*58)

    gs = GameState()

    # 开局：随机1费棋子上场
    starter_pool = [n for n, h in HEROES.items() if h["cost"] == 1]
    starter = random.choice(starter_pool)
    gs.bench[starter] = {"count": 1, "equip": []}
    print(f"\n  初始棋子：{starter}（{'/'.join(HEROES[starter]['traits'])}，基础战力{HEROES[starter]['base_power']}）")

    # 开局：随机基础装备
    basic_equips = [e for e, i in EQUIPMENT.items() if i["tier"] == "basic"]
    init_eq = random.choice(basic_equips)
    gs.equip_bag.append(init_eq)
    print(f"  初始装备：{init_eq}（{EQUIPMENT[init_eq]['desc']}）")
    print(f"  初始HP：50  初始金：10\n")

    def check_dead():
        if gs.game_over:
            if gs.surrendered:
                print(f"\n  🏳 投降。阶段{gs.phase}-{gs.round_in_phase} | 等级{gs.level} | HP{gs.hp} | 金币{gs.gold}")
            else:
                print(f"\n  💀 HP归零！游戏结束。阶段{gs.phase}-{gs.round_in_phase} | 等级{gs.level}")
            return True
        return False

    # ── 阶段1：三野怪回合 ──
    gs.phase = 1
    print(f"\n\n{'▶'*18} 阶段 1：野怪试炼 {'◀'*18}")
    print("  1-1：免费胜利  |  1-2/1-3：战力≈8的野怪，输了也有战利品")

    p1_monsters = [
        {"power": 0,  "normal": 2, "small": 0, "late": False},  # 1-1
        {"power": 8,  "normal": 2, "small": 1, "late": False},  # 1-2
        {"power": 8,  "normal": 3, "small": 1, "late": False},  # 1-3
    ]
    for r, mc in enumerate(p1_monsters, 1):
        gs.round_in_phase = r
        print(f"\n  ── 阶段1-{r}（野怪）──")
        run_phase_round(gs, monster_config=mc)
        if check_dead():
            return

    # ── 阶段2：五NPC + 野怪 ──
    gs.phase = 2
    gs.phase_gold_bonus = 0
    print(f"\n\n{'▶'*18} 阶段 2 {'◀'*18}")
    do_hextech(gs)
    print(f"  NPC均值战力约100 | 2-6野怪更强（≈50），战利品也更好")
    for r in range(1, 7):
        gs.round_in_phase = r
        is_monster = (r == 6)
        label = "（野怪）" if is_monster else ""
        print(f"\n  ── 阶段2-{r}{label} ──")
        mc = {"power": random.randint(40, 60), "normal": 0, "small": 0, "late": True} if is_monster else None
        run_phase_round(gs, monster_config=mc)
        if check_dead():
            return

    # ── 阶段3：五NPC + 野怪 ──
    gs.phase = 3
    gs.phase_gold_bonus = 0
    print(f"\n\n{'▶'*18} 阶段 3 {'◀'*18}")
    do_hextech(gs)
    print(f"  NPC均值战力约220 | 3-6野怪（≈100），战利品进一步提升")
    for r in range(1, 7):
        gs.round_in_phase = r
        is_monster = (r == 6)
        label = "（野怪）" if is_monster else ""
        print(f"\n  ── 阶段3-{r}{label} ──")
        mc = {"power": random.randint(85, 115), "normal": 0, "small": 0, "late": True} if is_monster else None
        run_phase_round(gs, monster_config=mc)
        if check_dead():
            return

    # ── 阶段4：五NPC，第5回合强制结算 ──
    gs.phase = 4
    gs.phase_gold_bonus = 0
    print(f"\n\n{'▶'*18} 阶段 4：决战 {'◀'*18}")
    do_hextech(gs)
    print(f"  NPC均值战力约370 | 第5回合结束后强制结算，血量见证实力")
    for r in range(1, 6):
        gs.round_in_phase = r
        print(f"\n  ── 阶段4-{r} ──")
        run_phase_round(gs)
        if check_dead():
            return

    # 阶段4第5回合打完，强制结算
    print("\n\n" + "★"*58)
    print("  ★  全部20回合结束！最终结算  ★")
    player_power, _, bonuses = gs.bench_power()
    print(f"  最终战力：{player_power:.0f}")
    print(f"  激活羁绊：{' | '.join(bonuses) if bonuses else '无'}")
    print(f"  剩余HP：{gs.hp}/50 | 金币：{gs.gold} | 等级：{gs.level}")
    if gs.hp >= 35:
        rank = "S — 满状态通关，神！"
    elif gs.hp >= 20:
        rank = "A — 稳健通关"
    elif gs.hp >= 10:
        rank = "B — 险些翻车"
    else:
        rank = "C — 靠着最后一口气撑完"
    print(f"  评级：{rank}")
    print("★"*58)


if __name__ == "__main__":
    main()
