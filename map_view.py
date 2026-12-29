from i18n import TEXT, t
from style import RESET, seq

DIRECTIONS = {
    "sjever": (0, -1),
    "jug": (0, 1),
    "istok": (1, 0),
    "zapad": (-1, 0),
}

S_BORDER = 1
S_TITLE = 2
S_CURRENT = 3
S_ENEMY = 4
S_ITEM = 5
S_TEXT = 6
S_CYAN = 7
S_GOLD = 8
S_DIM = 9

_SHORT_KEYS = {
    value: key
    for key, value in TEXT["srpski"].items()
    if key.endswith("_short")
}
TOTAL_ROOMS = sum(
    1 for key in TEXT["srpski"] if key.startswith("r_") and key.endswith("_name")
)


def _room_label(room):
    if room.short in _SHORT_KEYS:
        return t(_SHORT_KEYS[room.short]).upper()
    return (room.short or room.name.split()[-1][:9]).upper()


def compute_layout(start):
    pos = {start: (0, 0)}
    queue = [start]
    while queue:
        room = queue.pop(0)
        cx, cy = pos[room]
        for direction, neighbor in room.exits.items():
            dx, dy = DIRECTIONS.get(direction, (0, 0))
            target = (cx + dx, cy + dy)
            if neighbor in pos:
                continue
            occupied = set(pos.values())
            if target in occupied:
                radius = 1
                while True:
                    candidates = [
                        (cx + a, cy + b)
                        for a in range(-radius, radius + 1)
                        for b in range(-radius, radius + 1)
                        if abs(a) + abs(b) == radius
                    ]
                    free = next((c for c in candidates if c not in occupied), None)
                    if free:
                        target = free
                        break
                    radius += 1
            pos[neighbor] = target
            queue.append(neighbor)
    return pos


def build_state(start_room, current_room, player):
    pos = compute_layout(start_room)
    rooms = [
        {
            "name": room.name,
            "label": _room_label(room),
            "x": gx,
            "y": gy,
            "items": bool(room.items),
            "enemy": bool(room.enemy and room.enemy.is_alive()),
            "exits": [other.name for other in room.exits.values()],
        }
        for room, (gx, gy) in pos.items()
    ]
    return {
        "current": current_room.name,
        "hp": player.hp,
        "attack_power": player.attack_power,
        "gold": player.gold,
        "visited": list(player.visited),
        "inventory": [
            {"name": i.name, "value": i.value, "item_type": i.item_type}
            for i in player.inventory
        ],
        "potions": [
            {"name": p.name, "kind": getattr(p, "potion_kind", "hp")}
            for p in player.potions
        ],
        "rooms": rooms,
    }


class Canvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.chars = [[" "] * width for _ in range(height)]
        self.styles = [[0] * width for _ in range(height)]

    def put(self, y, x, text, style=0):
        if y < 0 or y >= self.h:
            return
        for i, ch in enumerate(text):
            col = x + i
            if 0 <= col < self.w:
                self.chars[y][col] = ch
                self.styles[y][col] = style

    def lines(self):
        result = []
        for y in range(self.h):
            last = max((x for x in range(self.w) if self.chars[y][x] != " "), default=-1)
            if last < 0:
                result.append("")
                continue
            parts = []
            cur = self.styles[y][0]
            buf = []
            for x in range(last + 1):
                if self.styles[y][x] != cur:
                    parts.append((cur, "".join(buf)))
                    cur = self.styles[y][x]
                    buf = []
                buf.append(self.chars[y][x])
            parts.append((cur, "".join(buf)))
            result.append(
                "".join(f"{seq(st)}{text}{RESET}" if st else text for st, text in parts)
            )
        return result


def _box(canvas, y0, height, width, title, style=S_BORDER, title_style=S_TITLE):
    if height < 2 or width < 4:
        return
    canvas.put(y0, 0, "┌" + "─" * (width - 2) + "┐", style)
    t = f" {title} "
    canvas.put(y0, max(2, (width - len(t)) // 2), t, title_style)
    for row in range(y0 + 1, y0 + height - 1):
        canvas.put(row, 0, "│", style)
        canvas.put(row, width - 1, "│", style)
    canvas.put(y0 + height - 1, 0, "└" + "─" * (width - 2) + "┘", style)


def _hp_bar(hp, width=8):
    filled = max(0, min(width, int(round(hp / 100 * width))))
    return "█" * filled + "░" * (width - filled)


def render_map(state, width=56, height=18):
    canvas = Canvas(width, height)
    if not state:
        canvas.put(1, 2, t("waiting"), S_DIM)
        return canvas.lines()
    _box(canvas, 0, height, width, t("map_title"))
    canvas.put(0, max(2, width - 7), t("compass"), S_DIM)

    rooms = state["rooms"]
    visited = set(state.get("visited", []))
    min_gx = min(r["x"] for r in rooms)
    max_gx = max(r["x"] for r in rooms)
    min_gy = min(r["y"] for r in rooms)
    max_gy = max(r["y"] for r in rooms)
    cols_n = max_gx - min_gx + 1
    rows_n = max_gy - min_gy + 1

    inner_w, inner_h = max(10, width - 2), max(4, height - 2)
    legend_h = 4
    gap_x = 1 if cols_n >= 5 else 3
    gap_y = 1 if rows_n >= 5 else 2
    box_h = 3 if rows_n * 3 + (rows_n - 1) * gap_y + legend_h <= inner_h else 1
    box_w = max(7, (inner_w - 2 - (cols_n - 1) * gap_x) // cols_n)
    total_w = cols_n * box_w + (cols_n - 1) * gap_x
    if total_w > inner_w:
        gap_x = 0
        box_w = max(6, (inner_w - 2) // cols_n)
        total_w = cols_n * box_w
    total_h = rows_n * box_h + (rows_n - 1) * gap_y + legend_h
    origin_x = 1 + max(0, (inner_w - total_w) // 2)
    origin_y = 1 + max(0, (inner_h - total_h) // 2)

    rects = {
        r["name"]: (
            origin_x + (r["x"] - min_gx) * (box_w + gap_x),
            origin_y + (r["y"] - min_gy) * (box_h + gap_y),
        )
        for r in rooms
    }

    for room in rooms:
        x, y = rects[room["name"]]
        for other_name in room["exits"]:
            if other_name not in rects:
                continue
            ox, oy = rects[other_name]
            if y == oy and x != ox:
                a, b = sorted((x + (box_w if ox > x else 0), ox + (0 if ox > x else box_w)))
                for col in range(a, b):
                    canvas.put(y + box_h // 2, col, "─", S_BORDER)
            elif x == ox and y != oy:
                col = x + box_w // 2
                a, b = sorted((y + (box_h if oy > y else 0), oy + (0 if oy > y else box_h)))
                for row in range(a, b):
                    canvas.put(row, col, "│", S_BORDER)

    for room in rooms:
        x, y = rects[room["name"]]
        is_current = room["name"] == state["current"]
        known = is_current or room["name"] in visited
        style = S_CURRENT if is_current else (S_TEXT if known else S_DIM)
        marker = "@" if is_current else " "
        status = ("!" if room["enemy"] else ("*" if room["items"] else " ")) if known else "?"
        status_style = S_ENEMY if (known and room["enemy"]) else (S_ITEM if (known and room["items"]) else S_DIM)
        avail = box_w - 2
        label_w = max(2, avail - 3)
        label = (room["label"] if known else "???")[:label_w].ljust(label_w)
        if box_h >= 3:
            canvas.put(y, x, "┌" + "─" * (box_w - 2) + "┐", style)
            canvas.put(y + 1, x, "│", style)
            canvas.put(y + 1, x + box_w - 1, "│", style)
            canvas.put(y + 2, x, "└" + "─" * (box_w - 2) + "┘", style)
            canvas.put(y + 1, x + 1, f"{marker} {label}", style)
            canvas.put(y + 1, x + 1 + 2 + label_w, status, status_style)
        else:
            canvas.put(y, x, f"[{marker}{label}", style)
            canvas.put(y, x + 2 + label_w, f"{status}]", status_style)

    info_y = origin_y + rows_n * (box_h + gap_y) - gap_y + 1
    canvas.put(info_y, 2, "@", S_CURRENT)
    canvas.put(info_y, 3, t("legend_you"), S_DIM)
    x = 3 + len(t("legend_you"))
    canvas.put(info_y, x + 1, "*", S_ITEM)
    canvas.put(info_y, x + 2, t("legend_item"), S_DIM)
    x += 2 + len(t("legend_item"))
    canvas.put(info_y, x + 1, "!", S_ENEMY)
    canvas.put(info_y, x + 2, t("legend_enemy"), S_DIM)
    x += 2 + len(t("legend_enemy"))
    canvas.put(info_y, x + 1, "?", S_DIM)
    canvas.put(info_y, x + 2, t("legend_unknown"), S_DIM)

    hp = state["hp"]
    hp_style = S_CURRENT if hp > 50 else S_ENEMY
    line = info_y + 1
    canvas.put(line, 2, f" {t('hp')} ", S_TEXT)
    offset = 3 + len(t("hp"))
    canvas.put(line, offset + 1, "[" + _hp_bar(hp) + "]", hp_style)
    canvas.put(line, offset + 12, f" {hp:>3}/100", hp_style)
    canvas.put(line, offset + 22, " ⚔ ", S_DIM)
    canvas.put(line, offset + 25, str(state["attack_power"]), S_CYAN)
    canvas.put(line, offset + 30, " ◈ ", S_DIM)
    canvas.put(line, offset + 33, str(state["gold"]), S_GOLD)

    known_count = len(visited & {r["name"] for r in rooms})
    explored = t("explored", a=known_count, b=TOTAL_ROOMS)
    tu = state["current"]
    canvas.put(info_y + 2, 2, " " + t("here") + tu + " ", S_DIM)
    canvas.put(info_y + 2, 3, t("here"), S_DIM)
    canvas.put(info_y + 2, 3 + len(t("here")), tu, S_CURRENT)
    canvas.put(info_y + 2, max(2, width - len(explored) - 3), " " + explored + " ", S_DIM)
    return canvas.lines()


def render_inventory(state, width=56, height=18):
    canvas = Canvas(width, height)
    if not state:
        canvas.put(1, 2, t("waiting"), S_DIM)
        return canvas.lines()
    _box(canvas, 0, height, width, t("inventory_title"))
    mid = width // 2
    for row in range(1, height - 1):
        canvas.put(row, mid, "│", S_BORDER)

    canvas.put(1, 2, t("col_items"), S_TITLE)
    canvas.put(1, mid + 2, t("col_potions"), S_TITLE)
    canvas.put(2, 2, "─" * max(0, mid - 4), S_BORDER)
    canvas.put(2, mid + 2, "─" * max(0, width - mid - 4), S_BORDER)

    max_rows = max(1, height - 5)
    row = 3
    items = state["inventory"]
    if items:
        for item in items[:max_rows]:
            canvas.put(row, 2, "▸ ", S_CYAN)
            canvas.put(row, 4, item["name"][: max(1, mid - 12)], S_TEXT)
            if item["item_type"] == "weapon":
                canvas.put(row, max(5, mid - 8), f"+{item['value']}", S_CYAN)
            row += 1
    else:
        canvas.put(row, 2, t("empty"), S_DIM)
        row += 1

    row = 3
    potions = state["potions"]
    if potions:
        for potion in potions[:max_rows]:
            name = potion["name"] if isinstance(potion, dict) else potion
            kind = potion.get("kind", "hp") if isinstance(potion, dict) else "hp"
            tag = t("potion_atk") if kind == "atk" else t("potion_hp")
            canvas.put(row, mid + 2, "▸ ", S_GOLD)
            canvas.put(row, mid + 4, name[: max(1, width - mid - 10)], S_TEXT)
            canvas.put(row, width - 7, tag, S_GOLD)
            row += 1
    else:
        canvas.put(row, mid + 2, t("empty"), S_DIM)

    foot = height - 2
    canvas.put(foot, 2, "─" * max(0, width - 4), S_BORDER)
    gold_label = f" ◈ {t('gold')}: "
    hint = f" {t('buy_sell')} "
    gold_text = str(state["gold"]) + " "
    canvas.put(foot, 2, gold_label, S_DIM)
    canvas.put(foot, 2 + len(gold_label), gold_text, S_GOLD)
    canvas.put(foot, max(2 + len(gold_label) + len(gold_text) + 2, width - len(hint) - 3), hint, S_DIM)
    return canvas.lines()


def render_panel(state, width=56, height=36):
    top_h = height // 2
    bot_h = height - top_h
    return render_map(state, width, top_h) + render_inventory(state, width, bot_h)
