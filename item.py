from style import YELLOW, c


class Item:
    def __init__(self, name, description, item_type, value=0):
        self.name = name
        self.description = description
        self.item_type = item_type
        self.value = value

    def describe(self, out=print):
        out(f"  {c('▸', YELLOW)} {c(self.name, YELLOW)}: {self.description}")
