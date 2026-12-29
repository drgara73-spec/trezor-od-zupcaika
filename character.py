from i18n import t
from style import BOLD, CYAN, DIM, GREEN, RED, YELLOW, c


class Player:
    def __init__(self, name, hp, attack_power):
        self.name = name
        self.hp = hp
        self.attack_power = attack_power

    def is_alive(self):
        return self.hp > 0


class Character(Player):
    def __init__(self, name):
        super().__init__(name, hp=100, attack_power=10)
        self.inventory = []
        self.potions = []
        self.gold = 20
        self.visited = set()

    def take_item(self, item, out=print):
        if item.item_type == "napitak":
            self.potions.append(item)
        else:
            self.inventory.append(item)
        out(t("picked_up", name=c(item.name, BOLD, GREEN)))


class Enemy(Player):
    def __init__(self, name, hp, attack_power, description, gold_reward=0):
        super().__init__(name, hp, attack_power)
        self.description = description
        self.gold_reward = gold_reward

    def describe(self, out=print):
        out(c(t("danger"), BOLD, RED) + f": {c(self.name, BOLD, RED)} "
            f"({c(t('hp'), DIM)}: {c(str(self.hp), RED)}) - {self.description}")
