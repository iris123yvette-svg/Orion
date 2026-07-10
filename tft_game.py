#!/usr/bin/env python3
"""
小机专属TFT - 简化版金铲铲
设计：眠眠 | 实现：Orion

规则：
- 3阶段 × 3回合，最高5级
- 每回合5次行动
- 利息上限30金
- 对手随机战力（正态分布）+ 特殊对手
- 第三阶段有异变收菜
"""

import random
import math

# ============================================================
# 英雄数据
# ============================================================

HEROES = {
    # 1费
    "剑士甲":  {"cost": 1, "traits": ["战士"], "base_power": 8},
    "法师乙":  {"cost": 1, "traits": ["法师"], "base_power": 7},
    "刺客丙":  {"cost": 1, "traits": ["刺客"], "base_power": 9},
    "坦克丁":  {"cost": 1, "traits": ["坦克"], "base_power": 6},
    "棱彩甲":  {"cost": 1, "traits": ["棱彩"], "base_power": 7},
    # 2费
    "龙骑士":  {"cost": 2, "traits": ["战士", "龙族"], "base_power": 14},
    "暗影法师":{"cost": 2, "traits": ["法师", "刺客"], "base_power": 13},
    "铁壁卫士":{"cost": 2, "traits": ["坦克"], "base_power": 12},
    "棱彩乙":  {"cost": 2, "traits": ["棱彩"], "base_power": 13},
    "收菜先锋":{"cost": 2, "traits": ["收菜"], "base_power": 11},
    # 3费
    "龙族领主":{"cost": 3, "traits": ["龙族", "战士"], "base_power": 22},
    "大法师":  {"cost": 3, "traits": ["法师"], "base_power": 20},
    "影刺客":  {"cost": 3, "traits": ["刺客"], "base_power": 24},
    "钢铁巨盾":{"cost": 3, "traits": ["坦克"], "base_power": 18},
    "棱彩丙":  {"cost": 3, "traits": ["棱彩"], "base_power": 20},
    # 4费
    "古龙骑":  {"cost": 4, "traits": ["龙族", "坦克"], "base_power": 36},
    "元素法皇":{"cost": 4, "traits": ["法师"], "base_power": 34},
    "死亡刺客":{"cost": 4, "traits": ["刺客"], "base_power": 38},
    "棱彩丁":  {"cost": 4, "traits": ["棱彩", "战士"], "base_power": 35},
    "收菜核心":{"cost": 4, "traits": ["收菜", "战士"], "base_power": 32},
    # 5费
    "龙神":    {"cost": 5, "traits": ["龙族", "法师"], "base_power": 60},
    "虚空刺客":{"cost": 5, "traits": ["刺客"], "base_power": 65},
    "星界守护":{"cost": 5, "traits": ["坦克", "战士"], "base_power": 58},
    "棱彩之主":{"cost": 5, "traits": ["棱彩", "法师"], "base_power": 62},
}

# 转职棋子（棱彩大羁绊用）
TRANSFER_HEROES = ["龙族领主", "影刺客", "元素法皇"]

# ============================================================
# 羁绊数据
# ============================================================

TRAITS = {
    "战士": {
        "thresholds": {2: 1.1, 4: 1.25, 6: 1.45},
        "desc": "2/4/6 战力×1.1/1.25/1.45"
    },
    "法师": {
        "thresholds": {3: 1.2, 6: 1.5},
        "desc": "3/6 战力×1.2/1.5"
    },
    "坦克": {
        "thresholds": {2: 1.15, 4: 1.35},
        "desc": "2/4 战力×1.15/1.35"
    },
    "刺客": {
        "thresholds": {2: 1.2, 4: 1.45},
        "desc": "2/4 战力×1.2/1.45"
    },
    "龙族": {
        "thresholds": {2: 1.2, 4: 1.4, 6: 1.7},
        "desc": "2/4/6 战力×1.2/1.4/1.7"
    },
    "收菜": {
        "thresholds": {1: "连败模式"},
        "desc": "1（+纹章）开启连败模式，连败积累收菜金币"
    },
    "棱彩": {
        "thresholds": {5: "棱彩觉醒"},
        "desc": "5棋子+3转职：商店无限制+棱彩棋子自动三星"
    },
}

EQUIPMENT = {
    "破军之刃": {"power_bonus": 8, "desc": "+8战力"},
    "女神之泪": {"power_bonus": 6, "desc": "+6战力"},
    "链甲":     {"power_bonus": 5, "desc": "+5战力"},
    "巨人腰带": {"power_bonus": 7, "desc": "+7战力"},
    "负极斗篷": {"power_bonus": 6, "desc": "+6战力"},
}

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
        self.exp = 0
        self.win_streak = 0
        self.lose_streak = 0
        self.bench = {}       # 上阵棋子 {名字: {"count": 1-3, "equip": []}}
        self.hand = {}        # 手牌
        self.equip_bag = []   # 装备背包
        self.has_caichao_emblem = False  # 收菜纹章
        self.prismatic_transfers = 0     # 棱彩转职数量
        self.prismatic_unlocked = False  # 棱彩大羁绊
        self.actions_left = 5
        self.shop = []
        self.game_over = False
        self.log = []

    def total_round(self):
        return (self.phase - 1) * 3 + self.round_in_phase

    def interest(self):
        capped = min(self.gold, 30)
        return capped // 10

    def income(self):
        base = 5
        streak_bonus = 0
        if self.win_streak >= 5:
            streak_bonus = 3
        elif self.win_streak >= 3:
            streak_bonus = 2
        elif self.win_streak >= 2:
            streak_bonus = 1
        if self.lose_streak >= 5:
            streak_bonus = 3
        elif self.lose_streak >= 3:
            streak_bonus = 2
        elif self.lose_streak >= 2:
            streak_bonus = 1
        return base + streak_bonus + self.interest()

    def level_up_cost(self):
        costs = {1: 2, 2: 2, 3: 4, 4: 6, 5: None}
        return costs.get(self.level)

    def bench_power(self):
        total = 0
        trait_counts = {}
        for name, info in self.bench.items():
            hero = HEROES[name]
            stars = info["count"]  # 1, 2, 3
            star_mult = {1: 1.0, 2: 1.8, 3: 3.2}[stars]
            p = hero["base_power"] * star_mult
            for eq in info.get("equip", []):
                p += EQUIPMENT[eq]["power_bonus"]
            total += p
            for t in hero["traits"]:
                trait_counts[t] = trait_counts.get(t, 0) + 1

        # 羁绊加成
        multiplier = 1.0
        trait_bonuses = []
        for trait, count in trait_counts.items():
            if trait in ("收菜", "棱彩"):
                continue
            thresholds = TRAITS[trait]["thresholds"]
            best = 1.0
            for threshold, bonus in thresholds.items():
                if count >= threshold and isinstance(bonus, float):
                    best = bonus
            if best > 1.0:
                trait_bonuses.append(f"{trait}×{best}")
                multiplier *= best

        # 棱彩大羁绊
        if self.prismatic_unlocked:
            multiplier *= 1.6
            trait_bonuses.append("棱彩觉醒×1.6")

        return total * multiplier, trait_counts, trait_bonuses

    def caichao_active(self):
        """收菜羁绊是否激活"""
        for name in self.bench:
            if "收菜" in HEROES[name]["traits"]:
                if self.has_caichao_emblem or list(self.bench.keys()).count(name) >= 1:
                    return True
        return False

    def check_prismatic(self):
        """检查棱彩大羁绊"""
        prismatic_count = sum(1 for name in self.bench if "棱彩" in HEROES[name]["traits"])
        if prismatic_count >= 5 and self.prismatic_transfers >= 3:
            self.prismatic_unlocked = True

    def roll_shop(self):
        """刷新商店（根据等级决定费用概率）"""
        prob_table = {
            1: [1.0, 0, 0, 0, 0],
            2: [0.6, 0.35, 0.05, 0, 0],
            3: [0.35, 0.40, 0.20, 0.05, 0],
            4: [0.20, 0.30, 0.35, 0.14, 0.01],
            5: [0.10, 0.20, 0.35, 0.25, 0.10],
        }
        probs = prob_table[self.level]
        pool = list(HEROES.keys())
        # 棱彩大羁绊：商店无限制（允许出现任意棋子）
        if self.prismatic_unlocked:
            probs = [0.05, 0.10, 0.20, 0.35, 0.30]

        shop = []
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
                shop.append(random.choice(candidates))
        self.shop = shop

    def buy_hero(self, hero_name):
        if hero_name not in self.shop:
            return False, "商店里没有这个棋子"
        cost = HEROES[hero_name]["cost"]
        if self.gold < cost:
            return False, f"金币不足（需要{cost}金）"
        self.gold -= cost
        self.shop.remove(hero_name)
        # 合并三星
        if hero_name in self.bench:
            if self.bench[hero_name]["count"] < 3:
                self.bench[hero_name]["count"] += 1
                if self.bench[hero_name]["count"] == 3:
                    return True, f"★★★ {hero_name} 合成三星！"
                return True, f"{hero_name} 升为{'★★' if self.bench[hero_name]['count']==2 else '★★★'}星"
            else:
                return False, f"{hero_name}已是三星，无法再买"
        else:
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
        self.bench[hero_name]["equip"].append(equip_name)
        self.equip_bag.remove(equip_name)
        return True, f"{hero_name} 装备 {equip_name}"

    def add_prismatic_transfer(self, hero_name):
        if hero_name not in TRANSFER_HEROES:
            return False, f"{hero_name}不是转职棋子"
        if hero_name not in self.bench:
            return False, "场上没有这个棋子"
        if self.prismatic_transfers >= 3:
            return False, "转职已满3个"
        self.prismatic_transfers += 1
        self.check_prismatic()
        status = "【棱彩觉醒！】" if self.prismatic_unlocked else f"（{self.prismatic_transfers}/3）"
        return True, f"{hero_name} 转职 {status}"


# ============================================================
# 对手生成
# ============================================================

def generate_opponent(phase, round_num, player_lose_streak):
    """生成对手战力"""
    base_means = {
        1: 80, 2: 150, 3: 280
    }
    base = base_means[phase]
    r = random.random()

    # 第三阶段异变收菜
    if phase == 3 and random.random() < 0.25:
        power = random.gauss(420, 30)
        return max(350, power), "【异变收菜】突然满状态！！"

    # 空城（战力极低）
    if r < 0.06:
        power = random.gauss(base * 0.3, 10)
        return max(10, power), "（空城？棋子歪得厉害）"

    # 挂机
    if r < 0.14:
        power = random.gauss(base * 0.6, 15)
        return max(20, power), "（挂机状态，棋子很少）"

    # 正常对手
    sigma = base * 0.2
    power = random.gauss(base, sigma)
    return max(30, power), "正常对手"


def battle(player_power, opponent_power, caichao_active, lose_streak):
    """计算战斗结果"""
    # 战力差距影响胜率
    diff = player_power - opponent_power
    win_prob = 0.5 + diff / (abs(diff) + 100) * 0.45

    # 收菜模式：偏向输
    if caichao_active and lose_streak < 6:
        win_prob *= 0.5

    win_prob = max(0.05, min(0.95, win_prob))
    won = random.random() < win_prob

    damage = 0
    if not won:
        damage = random.randint(3, 8) + (1 if lose_streak > 2 else 0)

    return won, damage, win_prob


# ============================================================
# 显示函数
# ============================================================

def show_status(gs):
    print("\n" + "="*55)
    print(f"  阶段 {gs.phase}-{gs.round_in_phase}  |  等级 {gs.level}  |  HP {gs.hp}  |  金币 {gs.gold}")
    print(f"  利息 +{gs.interest()}  |  本轮收入 +{gs.income()}")
    streak_str = f"连胜{gs.win_streak}" if gs.win_streak > 0 else (f"连败{gs.lose_streak}" if gs.lose_streak > 0 else "无连胜/连败")
    print(f"  {streak_str}  |  剩余行动 {gs.actions_left}/5")
    print("-"*55)

    # 场上棋子
    if gs.bench:
        print("  【场上棋子】")
        for name, info in gs.bench.items():
            stars = "★" * info["count"]
            equips = " " + "+".join(info["equip"]) if info["equip"] else ""
            print(f"    {stars} {name}（{HEROES[name]['cost']}费）{equips}")
    else:
        print("  【场上棋子】空")

    # 羁绊
    power, trait_counts, bonuses = gs.bench_power()
    if trait_counts:
        print("  【激活羁绊】", " | ".join(bonuses) if bonuses else "无")
    if gs.caichao_active():
        print(f"  ★ 收菜模式激活（连败{gs.lose_streak}，本轮结束可收菜金）")
    if gs.prismatic_unlocked:
        print("  ★★ 棱彩觉醒！商店无限制+棱彩棋子自动三星")
    elif gs.prismatic_transfers > 0:
        print(f"  棱彩转职进度：{gs.prismatic_transfers}/3")

    print(f"  【预估战力】{power:.0f}")

    # 装备背包
    if gs.equip_bag:
        print(f"  【装备背包】{', '.join(gs.equip_bag)}")

    # 手牌
    if gs.hand:
        print(f"  【手牌】{', '.join(gs.hand.keys())}")

    # 商店
    if gs.shop:
        shop_str = []
        for h in gs.shop:
            shop_str.append(f"{h}({HEROES[h]['cost']}费)")
        print(f"  【商店】{'  '.join(shop_str)}")
    print("="*55)


def show_help():
    print("""
  可用行动（每回合5次）：
  b <棋子名>       - 购买棋子（2金/次d牌）
  d                - 刷新商店（2金）
  s <棋子名>       - 卖出棋子
  u                - 升级（花经验/金币）
  e <棋子> <装备>  - 给棋子装装备
  t <棋子名>       - 棱彩转职（需是转职棋子）
  lock             - 锁定商店（不消耗行动）
  info             - 查看英雄/装备信息
  skip             - 跳过剩余行动直接战斗
  help             - 显示此帮助
""")


def show_info():
    print("\n  === 英雄列表 ===")
    for cost in range(1, 6):
        heroes = [f"{n}({'/'.join(HEROES[n]['traits'])})" for n, h in HEROES.items() if h["cost"] == cost]
        print(f"  {cost}费: {', '.join(heroes)}")
    print("\n  === 装备列表 ===")
    for name, info in EQUIPMENT.items():
        print(f"  {name}: {info['desc']}")
    print("\n  === 转职棋子（棱彩大羁绊用）===")
    print(f"  {', '.join(TRANSFER_HEROES)}")
    print("\n  === 羁绊 ===")
    for t, info in TRAITS.items():
        print(f"  {t}: {info['desc']}")


# ============================================================
# 主循环
# ============================================================

def run_phase_round(gs):
    """执行一个回合"""
    # 发放收入
    income = gs.income()

    # 收菜连败金
    caichao_bonus = 0
    if gs.caichao_active() and gs.lose_streak > 0:
        caichao_bonus = min(gs.lose_streak * 2, 12)

    gs.gold += income + caichao_bonus
    gs.actions_left = 5

    # 小概率随机掉装备
    if random.random() < 0.25:
        eq = random.choice(list(EQUIPMENT.keys()))
        gs.equip_bag.append(eq)
        print(f"\n  ✦ 本轮获得装备：{eq}")

    # 刷新商店
    gs.roll_shop()
    print(f"\n  ↑ 本轮收入 +{income}" + (f"  收菜奖励 +{caichao_bonus}" if caichao_bonus else ""))

    show_status(gs)

    # 棱彩自动三星
    if gs.prismatic_unlocked:
        for name in list(gs.bench.keys()):
            if "棱彩" in HEROES[name]["traits"] and gs.bench[name]["count"] < 3:
                gs.bench[name]["count"] = 3
                print(f"  ★★★ 棱彩觉醒：{name} 自动三星！")

    # 行动阶段
    while gs.actions_left > 0:
        try:
            cmd = input(f"\n  [{gs.actions_left}次行动] > ").strip().split()
        except EOFError:
            break
        if not cmd:
            continue

        action = cmd[0].lower()

        if action == "help":
            show_help()
            continue
        elif action == "info":
            show_info()
            continue
        elif action == "lock":
            print("  商店已锁定")
            continue
        elif action == "skip":
            gs.actions_left = 0
            break
        elif action == "d":
            if gs.gold < 2:
                print("  金币不足（需要2金）")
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
            hero_name = cmd[1]
            ok, msg = gs.buy_hero(hero_name)
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                gs.check_prismatic()
                show_status(gs)
        elif action == "s":
            if len(cmd) < 2:
                print("  用法：s <棋子名>")
                continue
            ok, msg = gs.sell_hero(cmd[1])
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "e":
            if len(cmd) < 3:
                print("  用法：e <棋子名> <装备名>")
                continue
            ok, msg = gs.equip_hero(cmd[1], cmd[2])
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        elif action == "t":
            if len(cmd) < 2:
                print("  用法：t <棋子名>")
                continue
            ok, msg = gs.add_prismatic_transfer(cmd[1])
            print(f"  {msg}")
            if ok:
                gs.actions_left -= 1
                show_status(gs)
        else:
            print("  未知指令，输入 help 查看帮助")

    # 战斗
    print("\n" + "="*55)
    print("  ⚔  战斗开始！")
    player_power, _, _ = gs.bench_power()
    opp_power, opp_desc = generate_opponent(gs.phase, gs.round_in_phase, gs.lose_streak)
    caichao = gs.caichao_active()

    print(f"  我方战力：{player_power:.0f}")
    print(f"  对手：{opp_desc}  战力：{opp_power:.0f}")

    won, damage, win_prob = battle(player_power, opp_power, caichao, gs.lose_streak)

    if won:
        print(f"  ✓ 胜利！（胜率约{win_prob*100:.0f}%）")
        gs.win_streak += 1
        gs.lose_streak = 0
    else:
        print(f"  ✗ 失败！掉血 -{damage}（胜率约{win_prob*100:.0f}%）")
        gs.hp -= damage
        gs.lose_streak += 1
        gs.win_streak = 0
        if caichao:
            print(f"  收菜连败累计：{gs.lose_streak}（下轮+{min(gs.lose_streak*2,12)}金）")

    print("="*55)

    if gs.hp <= 0:
        gs.game_over = True


def main():
    print("\n" + "★"*55)
    print("  欢迎来到小机专属TFT！")
    print("  3阶段×3回合，每回合5次行动，活到最后！")
    print("  输入 help 查看指令  |  输入 info 查看英雄/羁绊信息")
    print("★"*55)

    gs = GameState()
    gs.gold = 10
    # 给一个初始装备
    gs.equip_bag.append(random.choice(list(EQUIPMENT.keys())))
    print(f"\n  初始装备：{gs.equip_bag[0]}")

    for phase in range(1, 4):
        gs.phase = phase
        print(f"\n\n{'▶'*20} 阶段 {phase} {'◀'*20}")
        if phase == 3:
            print("  ⚠ 警告：本阶段有25%概率遭遇异变收菜！")

        for r in range(1, 4):
            gs.round_in_phase = r
            print(f"\n  ── 阶段{phase} 第{r}回合 ──")
            run_phase_round(gs)

            if gs.game_over:
                break

        if gs.game_over:
            print(f"\n  💀 HP归零，游戏结束！")
            print(f"  最终：阶段{gs.phase}-{gs.round_in_phase}  等级{gs.level}  金币{gs.gold}")
            break

    if not gs.game_over:
        print("\n\n" + "★"*55)
        print("  🏆 通关了！全部9回合存活！")
        player_power, _, bonuses = gs.bench_power()
        print(f"  最终战力：{player_power:.0f}")
        print(f"  激活羁绊：{' | '.join(bonuses) if bonuses else '无'}")
        print(f"  剩余HP：{gs.hp}  金币：{gs.gold}")
        print("★"*55)


if __name__ == "__main__":
    main()
