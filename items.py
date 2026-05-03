import random
from constants import (
    RARITY_COMMON, RARITY_UNCOMMON, RARITY_RARE, RARITY_EPIC,
    RARITY_NAMES
)

WEAPON_NAMES = {
    RARITY_COMMON: ["生锈短剑", "木质棍棒", "破铜刀"],
    RARITY_UNCOMMON: ["铁剑", "钢刀", "锋利匕首"],
    RARITY_RARE: ["精钢长剑", "附魔短剑", "毒刃"],
    RARITY_EPIC: ["传说之剑", "暗影之刃", "雷霆之怒"]
}

ARMOR_NAMES = {
    RARITY_COMMON: ["布甲", "兽皮甲", "破烂铠甲"],
    RARITY_UNCOMMON: ["铁铠甲", "硬皮甲", "鳞甲"],
    RARITY_RARE: ["精钢甲", "附魔护甲", "龙鳞甲碎片"],
    RARITY_EPIC: ["传说护甲", "暗影战甲", "神圣铠甲"]
}

ACCESSORY_NAMES = {
    RARITY_COMMON: ["铜戒指", "木质护符", "破布腰带"],
    RARITY_UNCOMMON: ["银戒指", "幸运护符", "皮质腰带"],
    RARITY_RARE: ["金戒指", "魔法护符", "力量腰带"],
    RARITY_EPIC: ["传说戒指", "生命护符", "战神腰带"]
}

RARITY_WEIGHTS = {
    RARITY_COMMON: 60,
    RARITY_UNCOMMON: 25,
    RARITY_RARE: 12,
    RARITY_EPIC: 3
}

WEAPON_SLOT = "weapon"
ARMOR_SLOT = "armor"
ACCESSORY_SLOT = "accessory"


class Item:
    def __init__(self, name, description, rarity=RARITY_COMMON):
        self.name = name
        self.description = description
        self.rarity = rarity

    def get_rarity_name(self):
        return RARITY_NAMES.get(self.rarity, "普通")

    def __str__(self):
        return f"[{self.get_rarity_name()}] {self.name}"


class Equipment(Item):
    def __init__(self, name, description, slot, rarity=RARITY_COMMON, 
                 hp_bonus=0, atk_bonus=0, def_bonus=0, speed_bonus=0):
        super().__init__(name, description, rarity)
        self.slot = slot
        self.hp_bonus = hp_bonus
        self.atk_bonus = atk_bonus
        self.def_bonus = def_bonus
        self.speed_bonus = speed_bonus

    def get_bonus_str(self):
        bonuses = []
        if self.hp_bonus > 0:
            bonuses.append(f"生命+{self.hp_bonus}")
        if self.atk_bonus > 0:
            bonuses.append(f"攻击+{self.atk_bonus}")
        if self.def_bonus > 0:
            bonuses.append(f"防御+{self.def_bonus}")
        if self.speed_bonus > 0:
            bonuses.append(f"速度+{self.speed_bonus}")
        return ", ".join(bonuses) if bonuses else "无属性加成"


class Gold(Item):
    def __init__(self, amount):
        super().__init__(f"{amount} 金币", "可用于购买物品", RARITY_COMMON)
        self.amount = amount


class HealthPotion(Item):
    def __init__(self, heal_amount=30):
        super().__init__(
            f"生命药水 (+{heal_amount}HP)", 
            "使用后恢复生命值", 
            RARITY_COMMON
        )
        self.heal_amount = heal_amount


class ExperienceOrb(Item):
    def __init__(self, exp_amount):
        super().__init__(
            f"经验结晶 (+{exp_amount}EXP)", 
            "使用后获得经验值", 
            RARITY_UNCOMMON
        )
        self.exp_amount = exp_amount


def get_random_rarity():
    total = sum(RARITY_WEIGHTS.values())
    rand = random.randint(1, total)
    current = 0
    for rarity, weight in RARITY_WEIGHTS.items():
        current += weight
        if rand <= current:
            return rarity
    return RARITY_COMMON


def generate_random_weapon():
    rarity = get_random_rarity()
    name = random.choice(WEAPON_NAMES[rarity])
    
    base_atk = {
        RARITY_COMMON: random.randint(2, 5),
        RARITY_UNCOMMON: random.randint(6, 10),
        RARITY_RARE: random.randint(11, 18),
        RARITY_EPIC: random.randint(19, 30)
    }[rarity]
    
    description = f"一把{name}，攻击力加成 {base_atk}"
    
    return Equipment(
        name=name,
        description=description,
        slot=WEAPON_SLOT,
        rarity=rarity,
        atk_bonus=base_atk
    )


def generate_random_armor():
    rarity = get_random_rarity()
    name = random.choice(ARMOR_NAMES[rarity])
    
    base_def = {
        RARITY_COMMON: random.randint(2, 4),
        RARITY_UNCOMMON: random.randint(5, 8),
        RARITY_RARE: random.randint(9, 15),
        RARITY_EPIC: random.randint(16, 25)
    }[rarity]
    
    base_hp = {
        RARITY_COMMON: random.randint(5, 10),
        RARITY_UNCOMMON: random.randint(11, 20),
        RARITY_RARE: random.randint(21, 35),
        RARITY_EPIC: random.randint(36, 60)
    }[rarity]
    
    description = f"一件{name}，防御加成 {base_def}，生命加成 {base_hp}"
    
    return Equipment(
        name=name,
        description=description,
        slot=ARMOR_SLOT,
        rarity=rarity,
        def_bonus=base_def,
        hp_bonus=base_hp
    )


def generate_random_accessory():
    rarity = get_random_rarity()
    name = random.choice(ACCESSORY_NAMES[rarity])
    
    hp_bonus = 0
    atk_bonus = 0
    def_bonus = 0
    speed_bonus = 0
    
    if rarity == RARITY_COMMON:
        bonus_type = random.choice(["hp", "atk", "def"])
        if bonus_type == "hp":
            hp_bonus = random.randint(3, 8)
        elif bonus_type == "atk":
            atk_bonus = random.randint(1, 3)
        else:
            def_bonus = random.randint(1, 3)
    elif rarity == RARITY_UNCOMMON:
        bonus_type = random.choice(["hp", "atk", "def", "speed"])
        if bonus_type == "hp":
            hp_bonus = random.randint(8, 15)
        elif bonus_type == "atk":
            atk_bonus = random.randint(3, 6)
        elif bonus_type == "def":
            def_bonus = random.randint(3, 6)
        else:
            speed_bonus = random.randint(1, 2)
    elif rarity == RARITY_RARE:
        hp_bonus = random.randint(15, 25)
        atk_bonus = random.randint(5, 10)
        def_bonus = random.randint(3, 7)
    else:
        hp_bonus = random.randint(25, 40)
        atk_bonus = random.randint(10, 18)
        def_bonus = random.randint(6, 12)
        speed_bonus = random.randint(2, 4)
    
    description = f"一件{name}，提供多种属性加成"
    
    return Equipment(
        name=name,
        description=description,
        slot=ACCESSORY_SLOT,
        rarity=rarity,
        hp_bonus=hp_bonus,
        atk_bonus=atk_bonus,
        def_bonus=def_bonus,
        speed_bonus=speed_bonus
    )


def generate_random_equipment():
    equipment_type = random.choice(["weapon", "armor", "accessory"])
    if equipment_type == "weapon":
        return generate_random_weapon()
    elif equipment_type == "armor":
        return generate_random_armor()
    else:
        return generate_random_accessory()
