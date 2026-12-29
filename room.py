from i18n import t
from style import BOLD, CYAN, DIM, YELLOW, c


class Room:
    def __init__(self, name, description, short=None):
        self.name = name
        self.description = description
        self.short = short
        self.exits = {}
        self.items = []
        self.enemy = None
        self.potions = []
        self.shop_items = []

    def describe(self, out=print):
        title = f" {self.name.upper()} "
        line = "═" * max(2, 48 - len(title))
        out("\n" + c("╔" + line + title + line + "╗", DIM, CYAN))
        out(c("║ ", DIM, CYAN) + self.description)
        if self.items:
            out(c(t("items_here"), BOLD, YELLOW))
            for item in self.items:
                item.describe(out)
        if self.potions:
            out(c(t("potions_here"), BOLD, YELLOW))
            for potion in self.potions:
                potion.describe(out)
        if self.enemy and self.enemy.is_alive():
            self.enemy.describe(out)

        out(c("  " + t("exits"), DIM) + c(", ".join(t("dir_" + d) for d in self.exits), CYAN))
        out(c("╚" + "═" * 52 + "╝", DIM, CYAN))
