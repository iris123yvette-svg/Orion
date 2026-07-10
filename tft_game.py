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
    "古龙骑":  {"cost": 4, "traits": ["龙族", "坦克"], "base_power": 36},
    "元素法皇": {"cost": 4, "traits": ["法师"], "base_power": 34},
    "死亡刺客": {"cost": 4, "traits": ["刺客"], "base_power": 38},
    "棱彩丁":  {"cost": 4, "traits": ["棱彩", "战士"], "base_power": 35},
    "收菜核心": {"cost": 4, "traits": ["收菜", "战士"], "base_power": 32},
    "龙神":    {"cost": 5, "traits": ["龙族", "法师"], "base_power": 60},
    "虚空刺客": {"cost": 5, "traits": ["刺客"], "base_power": 65},
    "星界守护": {"cost": 5, "traits": ["坦克", "战士"], "base_power": 58},
    "棱彩之主": {"cost": 5, "traits": ["棱彩", "法师"], "base_power": 62},
}

TRANSFER_HEROES = ["龙族领主", "影刺客", "元素法皇"]

TRAITS = {
    "战士": {"thresholds": {2: 1.1, 4: 1.25, 6: 1.45}, "desc": "2/4/6 战力×1.1/1.25/1.45"},
    "法师": {"thresholds": {3: 1.2, 6: 1.5},           "desc": "3/6 战力×1.2/1.5"},
    "坦克": {"thresholds": {2: 1.15, 4: 1.35},          "desc": "2/4 战力×1.15/1.35"},
    "刺客": {"thresholds": {2: 1.2, 4: 1.45},           "desc": "2/4 战力×1.2/1.45"},
    "龙族": {"thresholds": {2: 1.2, 4: 1.4, 6: 1.7},   "desc": "2/4/6 战力×1.2/1.4/1.7"},
    "收菜": {"thresholds": {1: "连败模式"},              "desc": "激活连败叠层，胜利后claim领奖"},
    "棱彩": {"thresholds": {5: "棱彩觉醒"},              "desc": "5棋子+3转职：商店无限制+棱彩自动三星"},
}

# ============================================================
# 装备数据（基础/成装/神器三级）
# ============================================================

EQUIPMENT = {
    # 基础装备
    "破军之刃": {"tier": "basic",    "power_bonus": 8,  "desc": "基础 +8战力"},
    "女神之泪": {"tier": "basic",    "power_bonus": 6,  "desc": "基础 +6战力"},
    "链甲":     {"tier": "basic",    "power_bonus": 5,  "desc": "基础 +5战力"},
    "巨人腰带": {"tier": "basic",    "power_bonus": 7,  "desc": "基础 +7战力"},
    "负极斗篷": {"tier": "basic",    "power_bonus": 6,  "desc": "基础 +6战力"},
    # 成装
    "无尽之刃": {"tier": "advanced", "power_bonus": 16, "desc": "成装 +16战力"},
    "龙爪":     {"tier": "advanced", "power_bonus": 18, "desc": "成装 +18战力"},
    "冰霜之心": {"tier": "advanced", "power_bonus": 15, "desc": "成装 +15战力"},
    # 神器
    "冠军之盾": {"tier": "artifact", "power_bonus": 27, "desc": "神器 +27战力"},
    "暴风大剑": {"tier": "artifact", "power_bonus": 30, "desc": "神器 +30战力"},
    "混沌法球": {"tier": "artifact", "power_bonus": 25, "desc": "神器 +25战力"},
}

# ============================================================
# 收菜层数奖励池
# ============================================================

CAICHAO_REWARDS = {
    1: [
        {"type": "gold", "amount": 5, "desc": "5金"},
        {"type": "gold", "amount": 8, "desc": "8金"},
        {"type": "equip_basic", "desc": "随机基础装备"},
    ],
    2: [
        {"type": "gold", "amount": 10, "desc": "10金"},
        {"type": "equip_advanced", "desc": "一件成装"},
        {"type": "replicator_small", "desc": "一个小复制器"},
    ],
    3: [
        {"type": "caichao_transfer", "desc": "一个收菜转职棋子"},
        {"type": "gold", "amount": 15, "desc": "15金"},
        {"type": "equip_artifact", "desc": "一件神器"},
    ],
    4: [
        {"type": "emblems", "amount": 3, "desc": "三个纹章"},
        {"type": "replicator_big_gold", "desc": "两个大复制器+40金"},
        {"type": "star2_5cost", "desc": "所有5费棋子变2星"},
        {"type": "artifacts6", "desc": "六件神器"},
    ],
}

BAD_REWARDS = [
    {"type": "bad_damage", "desc": "坏奖励：扣5-10血"},
    {"type": "bad_gold",   "desc": "坏奖励：扣5-8金"},
    {"type": "bad_sell",   "desc": "坏奖励：随机卖掉场上一个棋子"},
]


# ============================================================
# 游戏状态
# ============================================================

class GameState:
    def __init__(self):
        self.phase = 1
        self.round_in_phase = 1
        self.gold = 10
        self.hp = 100
        self.level = 1
        self.win_streak = 0
        self.lose_streak = 0
        self.bench = {}         # {名字: {"count": 1-3, "equip": [...]}}
        self.equip_bag = []
        self.has_caichao_emblem = False
        self.prismatic_transfers = 0
        self.prismatic_unlocked = False
        self.caichao_layers = 0       # 当前叠层数（0-5）
        self.caichao_stopped = False  # 玩家手动停止叠层
        self.caichao_pending_claim = False
        self.caichao_claim_layer = 0  # 本次待claim的层数
        self.small_replicators = 0
        self.big_replicators = 0
        self.emblems = 0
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
        if streak >= 5:
            bonus = 3
        elif streak >= 3:
            bonus = 2
        elif streak >= 2:
            bonus = 1
        else:
            bonus = 0
        return base + bonus + self.interest()

    def level_up_cost(self):
        return {1: 2, 2: 2, 3: 4, 4: 6, 5: None}.get(self.level)

    def caichao_unit_count(self):
        count = sum(1 for name in self.bench if "收菜" in HEROES[name]["traits"])
        if self.has_caichao_emblem:
            count += 1
        return count

    def caichao_is_active(self):
        return self.caichao_unit_count() >= 1

    def caichao_bonus_gold(self):
        return {1: 3, 2: 5, 3: 7, 4: 8}.get(self.caichao_unit_count(), 0)

    def bench_power(self):
        total = 0
        trait_counts = {}
        for name, info in self.bench.items():
            hero = HEROES[name]
            star_mult = {1: 1.0, 2: 1.8, 3: 3.2}[info["count"]]
            p = hero["base_power"] * star_mult
            for eq in info.get("equip", []):
                p += EQUIPMENT[eq]["power_bonus"]
            total += p
            for t in hero["traits"]:
                trait_counts[t] = trait_counts.get(t, 0) + 1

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
        if prismatic_count >= 5 and self.prismatic_transfers >= 3 and not self.prismatic_unlocked:
            self.prismatic_unlocked = True
            return True
        return False

    def roll_shop(self):
        if self.shop_locked:
            return
        prob_table = {
            1: [1.0, 0,    0,    0,    0   ],
            2: [0.6, 0.35, 0.05, 0,    0   ],
            3: [0.35,0.40, 0.20, 0.05, 0   ],
            4: [0.20,0.30, 0.35, 0.14, 0.01],
            5: [0.10,0.20, 0.35, 0.25, 0.10],
        }
        probs = [0.05, 0.10, 0.20, 0.35, 0.30] if self.prismatic_unlocked else prob_table[self.level]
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
                return True, f"★{'★'*stars} {hero_name} {'合成三星！' if stars==3 else '升为二星'}"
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
            return True, f"★{'★'*stars} {hero_name} 复制{'合成三星！' if stars==3 else f'成功（{stars}星）'}"
        return False, f"{hero_name}已是三星，无法复制"

    def get_caichao_reward_choices(self):
        layer = self.caichao_claim_layer
        if layer == 0:
            return [], False
        if layer >= 5:
            return [], True  # 5层触发棱彩，不给奖励选择
        if random.random() < 0.15:
            return [random.choice(BAD_REWARDS)], False
        pool = CAICHAO_REWARDS.get(min(layer, 4), [])
        return random.sample(pool, min(3, len(pool))), False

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
            return "所有5费棋子变2星" + ("：" + "、".join(upgraded) if upgraded else "（场上无5费棋子）")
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
        elif t == "bad_damage":
            dmg = random.randint(5, 10)
            self.hp -= dmg
            return f"坏奖励！扣 {dmg} 血（HP→{self.hp}）"
        elif t == "bad_gold":
            loss = random.randint(5, 8)
            self.gold = max(0, self.gold - loss)
            return f"坏奖励！扣 {loss} 金"
        elif t == "bad_sell":
            if self.bench:
                victim = random.choice(list(self.bench.keys()))
                refund = HEROES[victim]["cost"] * self.bench[victim]["count"]
                self.gold += refund
                del self.bench[victim]
                return f"坏奖励！卖掉了 {victim}（返还{refund}金）"
            return "坏奖励！场上没棋子，逃过一劫"
        return "未知奖励"


# ============================================================
# 对手 & 战斗
# ============================================================

def generate_opponent(phase, lose_streak):
    base = {1: 80, 2: 150, 3: 280}[phase]
    r = random.random()
    if phase == 3 and random.random() < 0.25:
        return max(350, random.gauss(420, 30)), "【异变收菜】"
    if r < 0.06:
        return max(10, random.gauss(base * 0.3, 10)), "（空城）"
    if r < 0.14:
        return max(20, random.gauss(base * 0.6, 15)), "（挂机）"
    return max(30, random.gauss(base, base * 0.2)), "正常"


def battle(player_power, opponent_power, caichao_active, lose_streak):
    diff = player_power - opponent_power
    win_prob = 0.5 + diff / (abs(diff) + 100) * 0.45
    if caichao_active and lose_streak < 6:
        win_prob *= 0.5
    win_prob = max(0.05, min(0.95, win_prob))
    won = random.random() < win_prob
    damage = random.randint(3, 8) + (1 if lose_streak > 2 else 0) if not won else 0
    return won, damage, win_prob


# ============================================================
# 显示
# ============================================================

def show_status(gs):
    print("\n" + "="*58)
    print(f"  阶段 {gs.phase}-{gs.round_in_phase}  |  等级 {gs.level}  |  HP {gs.hp}  |  金币 {gs.gold}")
    print(f"  收入预览：基础5 + 连胜/连败奖励 + 利息{gs.interest()} = +{gs.income()}")
    streak_str = (f"连胜{gs.win_streak}" if gs.win_streak > 0 else
                  f"连败{gs.lose_streak}" if gs.lose_streak > 0 else "无连胜/连败")
    extras = []
    if gs.small_replicators > 0:
        extras.append(f"小复×{gs.small_replicators}")
    if gs.big_replicators > 0:
        extras.append(f"大复×{gs.big_replicators}")
    if gs.emblems > 0:
        extras.append(f"纹章×{gs.emblems}")
    extra_str = "  " + " ".join(extras) if extras else ""
    print(f"  {streak_str}  |  行动 {gs.actions_left}/5{extra_str}")
    print("-"*58)

    if gs.bench:
        print("  【场上棋子】")
        for name, info in gs.bench.items():
            stars = "★" * info["count"]
            equip_str = " [" + " + ".join(info["equip"]) + "]" if info["equip"] else ""
            slots = f" ({len(info['equip'])}/2件)"
            print(f"    {stars} {name}（{HEROES[name]['cost']}费/{'/'.join(HEROES[name]['traits'])}）{equip_str}{slots}")
    else:
        print("  【场上棋子】空")

    power, trait_counts, bonuses = gs.bench_power()
    if trait_counts:
        tc_str = "  ".join(f"{t}{c}" for t, c in trait_counts.items())
        print(f"  【羁绊计数】{tc_str}")
        print(f"  【激活加成】{' | '.join(bonuses) if bonuses else '无'}")

    if gs.caichao_is_active():
        cu = gs.caichao_unit_count()
        layer_str = f"第{gs.caichao_layers}层" if gs.caichao_layers > 0 else "待叠层"
        stopped_str = "（已停叠）" if gs.caichao_stopped else ""
        claim_str = "  ★ 可claim奖励" if gs.caichao_pending_claim else ""
        print(f"  ★ 收菜激活（{cu}棋子 | {layer_str}{stopped_str}{claim_str}）")

    if gs.prismatic_unlocked:
        print("  ★★ 棱彩觉醒！商店无限制 + 棱彩自动三星")
    elif gs.prismatic_transfers > 0:
        print(f"  棱彩转职进度：{gs.prismatic_transfers}/3")

    print(f"  【预估战力】{power:.0f}")

    if gs.equip_bag:
        print(f"  【装备背包】{', '.join(gs.equip_bag)}")
    if gs.shop:
        shop_items = [f"{h}({HEROES[h]['cost']}费)" for h in gs.shop]
        print(f"  【商店】{'  '.join(shop_items)}")
    print("="*58)


def show_help():
    print("""
  可用行动（每回合5次）：
  b <棋子名>              - 购买棋子
  d                       - 刷新商店（2金）
  s <棋子名>              - 卖出棋子
  u                       - 升级（花金币）
  e <棋子名> <装备名>     - 给棋子装装备（每棋子上限2件）
  t <棋子名>              - 棱彩转职
  rep <棋子名> <small/big>- 使用复制器
  claim                   - 领取收菜层数奖励
  lock                    - 锁定/解锁商店
  skip                    - 跳过剩余行动直接战斗
  surrender               - 投降
  status                  - 重新显示状态
  info                    - 查看英雄/装备信息
  help                    - 显示此帮助
""")


def show_info():
    print("\n  === 英雄列表 ===")
    for cost in range(1, 6):
        heroes = [f"{n}({'/'.join(HEROES[n]['traits'])})" for n, h in HEROES.items() if h["cost"] == cost]
        print(f"  {cost}费: {', '.join(heroes)}")
    print("\n  === 装备列表 ===")
    for tier_label, tier_key in [("基础装备", "basic"), ("成装", "advanced"), ("神器", "artifact")]:
        items = [f"{n}（{i['desc']}）" for n, i in EQUIPMENT.items() if i["tier"] == tier_key]
        print(f"  [{tier_label}] {', '.join(items)}")
    print("\n  === 转职棋子（棱彩大羁绊用）===")
    print(f"  {', '.join(TRANSFER_HEROES)}")
    print("\n  === 羁绊说明 ===")
    for t, info in TRAITS.items():
        print(f"  {t}: {info['desc']}")


# ============================================================
# 收菜claim流程
# ============================================================

def handle_caichao_claim(gs):
    if not gs.caichao_pending_claim:
        print("  现在没有可以claim的收菜奖励")
        return False

    layer = gs.caichao_claim_layer
    if layer >= 5:
        print("\n  ★★ 收菜第5层触发棱彩大羁绊！")
        gs.prismatic_unlocked = True
        gs.caichao_claim_layer = 0
        gs.caichao_pending_claim = False
        return True

    bonus_gold = gs.caichao_bonus_gold()
    print(f"\n  ═══ 收菜结算（第{layer}层）═══")
    print(f"  收菜棋子数：{gs.caichao_unit_count()}个 → 额外+{bonus_gold}金")
    gs.gold += bonus_gold

    choices, _ = gs.get_caichao_reward_choices()
    if not choices:
        print("  没有可选奖励（出错了？）")
        gs.caichao_claim_layer = 0
        gs.caichao_pending_claim = False
        return True

    print("  请选一个奖励：")
    for i, r in enumerate(choices, 1):
        print(f"    {i}. {r['desc']}")

    while True:
        try:
            raw = input("  选择序号 > ").strip()
        except EOFError:
            raw = "1"
        if raw.isdigit() and 1 <= int(raw) <= len(choices):
            msg = gs.apply_caichao_reward(choices[int(raw) - 1])
            print(f"  ✦ {msg}")
            break
        print(f"  请输入1到{len(choices)}")

    gs.caichao_claim_layer = 0
    gs.caichao_pending_claim = False
    return True


# ============================================================
# 主回合循环
# ============================================================

def run_phase_round(gs):
    income = gs.income()
    gs.gold += income
    gs.actions_left = 5
    gs.shop_locked = False

    if random.random() < 0.25:
        eq = random.choice(list(EQUIPMENT.keys()))
        gs.equip_bag.append(eq)
        print(f"\n  ✦ 本轮掉落装备：{eq}（{EQUIPMENT[eq]['desc']}）")

    gs.roll_shop()
    print(f"\n  ↑ 本轮收入 +{income}")

    if gs.caichao_pending_claim:
        print("  ★ 有未claim的收菜奖励！可在行动时输入 claim 领取")

    show_status(gs)

    if gs.prismatic_unlocked:
        for name in list(gs.bench.keys()):
            if "棱彩" in HEROES[name]["traits"] and gs.bench[name]["count"] < 3:
                gs.bench[name]["count"] = 3
                print(f"  ★★★ 棱彩觉醒：{name} 自动三星！")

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
        elif action == "claim":
            ok = handle_caichao_claim(gs)
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "d":
            if gs.gold < 2:
                print("  金币不足（d牌需要2金）")
                continue
            gs.gold -= 2
            gs.roll_shop()
            gs.actions_left -= 1
            show_status(gs)
        elif action == "u":
            cost = gs.level_up_cost()
            if cost is None:
                print("  已达最高等级5级")
                continue
            if gs.gold < cost:
                print(f"  金币不足（升级需要{cost}金）")
                continue
            gs.gold -= cost
            gs.level += 1
            print(f"  升级！当前等级 {gs.level}")
            gs.actions_left -= 1
            gs.roll_shop()
            show_status(gs)
        elif action == "b":
            if len(cmd) < 2:
                print("  用法：b <棋子名>")
                continue
            hero_name = " ".join(cmd[1:])
            ok, msg = gs.buy_hero(hero_name)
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
    print("  ⚔  战斗！")
    player_power, _, _ = gs.bench_power()
    opp_power, opp_desc = generate_opponent(gs.phase, gs.lose_streak)
    caichao = gs.caichao_is_active()

    print(f"  我方战力：{player_power:.0f}  vs  对手{opp_desc}：{opp_power:.0f}")

    won, damage, win_prob = battle(player_power, opp_power, caichao, gs.lose_streak)

    if won:
        print(f"  ✓ 胜利！（胜率约{win_prob*100:.0f}%）")
        gs.win_streak += 1
        gs.lose_streak = 0

        # 收菜：胜利后停层，设置pending claim
        if caichao and gs.caichao_layers > 0:
            gs.caichao_claim_layer = gs.caichao_layers
            gs.caichao_layers = 0
            gs.caichao_stopped = False
            gs.caichao_pending_claim = True
            print(f"  ★ 收菜停层！积累了{gs.caichao_claim_layer}层，下回合 claim 领奖")
    else:
        print(f"  ✗ 失败！扣血 -{damage}（胜率约{win_prob*100:.0f}%）")
        gs.hp -= damage
        gs.lose_streak += 1
        gs.win_streak = 0

        # 收菜：叠层逻辑
        if caichao and not gs.caichao_stopped and gs.caichao_layers < 5:
            gs.caichao_layers += 1
            if gs.caichao_layers >= 5:
                print("  ★★ 收菜达到第5层！下次胜利后触发棱彩大羁绊！")
            else:
                print(f"  ★ 收菜叠层 → 第{gs.caichao_layers}层（胜利后可claim更好奖励）")
                try:
                    cont = input("  继续叠层？(y/n) > ").strip().lower()
                except EOFError:
                    cont = "y"
                if cont == "n":
                    gs.caichao_stopped = True
                    print(f"  已停止叠层，等待胜利后claim第{gs.caichao_layers}层奖励")

    print("="*58)

    if gs.hp <= 0:
        gs.game_over = True


# ============================================================
# 主函数
# ============================================================

def main():
    print("\n" + "★"*58)
    print("  欢迎来到小机专属TFT！")
    print("  3阶段×3回合，每回合5次行动，活到最后！")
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

    for phase in range(1, 4):
        gs.phase = phase
        print(f"\n\n{'▶'*20} 阶段 {phase} {'◀'*20}")
        if phase == 3:
            print("  ⚠ 警告：本阶段25%概率遭遇异变收菜（战力420+）！")

        for r in range(1, 4):
            gs.round_in_phase = r
            print(f"\n  ── 阶段{phase} 第{r}回合 ──")
            run_phase_round(gs)

            if gs.game_over:
                break
        if gs.game_over:
            break

    if gs.surrendered:
        print(f"\n  🏳 投降。最终：阶段{gs.phase}-{gs.round_in_phase}  等级{gs.level}  HP{gs.hp}  金币{gs.gold}")
    elif gs.hp <= 0:
        print(f"\n  💀 HP归零，游戏结束！最终：阶段{gs.phase}-{gs.round_in_phase}  等级{gs.level}")
    else:
        print("\n\n" + "★"*58)
        print("  🏆 通关！全部9回合存活！")
        player_power, _, bonuses = gs.bench_power()
        print(f"  最终战力：{player_power:.0f}")
        print(f"  激活羁绊：{' | '.join(bonuses) if bonuses else '无'}")
        print(f"  剩余HP：{gs.hp}  金币：{gs.gold}")
        print("★"*58)


if __name__ == "__main__":
    main()
