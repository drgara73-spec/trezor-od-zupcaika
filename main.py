import os

from i18n import set_language, t
from style import BOLD, CYAN, DIM, GREEN, RED, YELLOW, bar, c, enable_windows_vt

enable_windows_vt()

from item import Item
from character import Character, Enemy
from room import Room
from map_launcher import MapWindow

CMD_ALIASES = {
    "idi": "go", "go": "go", "move": "go",
    "uzmi": "take", "take": "take", "pick": "take",
    "napadni": "attack", "attack": "attack", "hit": "attack",
    "popij": "drink", "drink": "drink", "use": "drink",
    "kupi": "buy", "buy": "buy",
    "prodaj": "sell", "sell": "sell",
    "ponuda": "offer", "offer": "offer", "shop": "offer",
    "inventar": "inventory", "inventory": "inventory", "inv": "inventory",
    "izlaz": "quit", "quit": "quit", "exit": "quit",
}

DIR_ALIASES = {
    "sjever": "sjever", "north": "sjever", "n": "sjever",
    "jug": "jug", "south": "jug", "s": "jug",
    "istok": "istok", "east": "istok", "e": "istok",
    "zapad": "zapad", "west": "zapad", "w": "zapad",
}


def _room(key, short_key):
    return Room(t(key + "_name"), t(key + "_desc"), t(short_key))


def _make_shop_items():
    return [
        (Item(t("i_ostri_noz"), t("i_ostri_noz_d"), "weapon", value=12), 40),
        (Item(t("i_celicna_ploca"), t("i_celicna_ploca_d"), "weapon", value=18), 60),
        (Item(t("i_energija"), t("i_energija_d"), "napitak"), 15),
        (Item(t("i_snaga"), t("i_snaga_d"), "napitak"), 25),
    ]


def build_world():
    rooms = {
        "radionica": _room("r_radionica", "r_radionica_short"),
        "ulica": _room("r_ulica", "r_ulica_short"),
        "brdo": _room("r_brdo", "r_brdo_short"),
        "dvorac": _room("r_dvorac", "r_dvorac_short"),
        "tajna_komora": _room("r_komora", "r_komora_short"),
        "podzemlje": _room("r_podzemlje", "r_podzemlje_short"),
        "pijaca": _room("r_pijaca", "r_pijaca_short"),
        "kanal": _room("r_kanal", "r_kanal_short"),
        "most": _room("r_most", "r_most_short"),
        "napustena_kuca": _room("r_kuca", "r_kuca_short"),
        "podrum_kuce": _room("r_podrum", "r_podrum_short"),
        "polje": _room("r_polje", "r_polje_short"),
        "stara_cesta": _room("r_cesta", "r_cesta_short"),
        "ruine": _room("r_ruine", "r_ruine_short"),
        "pecina": _room("r_pecina", "r_pecina_short"),
        "hram": _room("r_hram", "r_hram_short"),
        "podzemno_jezero": _room("r_jezero", "r_jezero_short"),
    }

    rooms["radionica"].exits.update({"sjever": rooms["ulica"], "jug": rooms["polje"], "istok": rooms["ruine"]})
    rooms["ulica"].exits.update({"jug": rooms["radionica"], "istok": rooms["brdo"], "zapad": rooms["pijaca"]})
    rooms["brdo"].exits.update({"zapad": rooms["ulica"], "sjever": rooms["dvorac"], "jug": rooms["ruine"]})
    rooms["dvorac"].exits["jug"] = rooms["brdo"]
    rooms["pijaca"].exits.update({"istok": rooms["ulica"], "zapad": rooms["kanal"], "sjever": rooms["napustena_kuca"]})
    rooms["kanal"].exits.update({"istok": rooms["pijaca"], "sjever": rooms["most"]})
    rooms["most"].exits.update({"jug": rooms["kanal"], "istok": rooms["napustena_kuca"]})
    rooms["napustena_kuca"].exits.update({"zapad": rooms["most"], "jug": rooms["pijaca"]})
    rooms["polje"].exits.update({"sjever": rooms["radionica"], "istok": rooms["stara_cesta"]})
    rooms["stara_cesta"].exits.update({"zapad": rooms["polje"], "sjever": rooms["ruine"]})
    rooms["ruine"].exits.update({"jug": rooms["stara_cesta"], "sjever": rooms["brdo"], "zapad": rooms["radionica"]})
    rooms["podzemlje"].exits.update({"istok": rooms["pecina"], "sjever": rooms["hram"]})
    rooms["pecina"].exits.update({"zapad": rooms["podzemlje"], "sjever": rooms["podzemno_jezero"]})
    rooms["hram"].exits.update({"jug": rooms["podzemlje"], "istok": rooms["podzemno_jezero"]})
    rooms["podzemno_jezero"].exits.update({"jug": rooms["pecina"], "zapad": rooms["hram"]})

    def it(key, item_type="weapon", value=0):
        item = Item(t(key), t(key + "_d"), item_type, value=value)
        item.key = key
        item.potion_kind = "hp" if key == "i_energija" else ("atk" if key == "i_snaga" else None)
        return item

    def en(key, hp, attack_power, gold_reward):
        enemy = Enemy(t(key), hp=hp, attack_power=attack_power,
                      description=t(key + "_d"), gold_reward=gold_reward)
        enemy.key = key
        return enemy

    items = {
        "radionica": [it("i_teski_kljuc", value=8), it("i_snaga", "napitak")],
        "brdo": [it("i_bakarna_sipka", value=16)],
        "dvorac": [it("i_energija", "napitak")],
        "pijaca": [it("i_celicna_motka", value=12), it("i_energija", "napitak")],
        "kanal": [it("i_rdzavi_kljuc", "kljuc")],
        "napustena_kuca": [it("i_stara_sablja", value=20)],
        "podrum_kuce": [it("i_kristalni_noz", value=25), it("i_snaga", "napitak")],
        "stara_cesta": [it("i_energija", "napitak")],
        "ruine": [it("i_gvozdeni_malj", value=30)],
        "tajna_komora": [it("i_energija", "napitak")],
        "podzemlje": [it("i_snaga", "napitak")],
        "pecina": [it("i_energija", "napitak")],
        "hram": [it("i_sveti_amulet", value=35), it("i_snaga", "napitak")],
        "podzemno_jezero": [it("i_energija", "napitak")],
    }
    for room_name, room_items in items.items():
        rooms[room_name].items.extend(room_items)

    enemies = {
        "ulica": en("e_cistac", 30, 6, 15),
        "brdo": en("e_vudodlak", 150, 20, 40),
        "pijaca": en("e_pijani", 45, 9, 20),
        "kanal": en("e_vodeni", 80, 14, 25),
        "most": en("e_kostur", 100, 16, 30),
        "napustena_kuca": en("e_kucni", 120, 18, 35),
        "podrum_kuce": en("e_podrumski", 140, 19, 45),
        "polje": en("e_vuk", 50, 10, 15),
        "stara_cesta": en("e_razbojnik", 90, 15, 30),
        "ruine": en("e_golem", 130, 17, 50),
        "tajna_komora": en("e_straza", 60, 12, 35),
        "podzemlje": en("e_rak", 120, 16, 40),
        "pecina": en("e_nemest", 110, 15, 40),
        "hram": en("e_cuvar", 180, 22, 70),
        "podzemno_jezero": en("e_gospodar", 260, 26, 200),
    }
    for room_name, enemy in enemies.items():
        rooms[room_name].enemy = enemy

    rooms["pijaca"].shop_items = _make_shop_items()
    rooms["dvorac"].shop_items = _make_shop_items()
    return rooms


def check_events(enemy, rooms, flags):
    key = getattr(enemy, "key", None)
    if key == "e_vudodlak" and "tajna_komora" not in flags:
        flags.add("tajna_komora")
        rooms["dvorac"].exits["sjever"] = rooms["tajna_komora"]
        rooms["tajna_komora"].exits["jug"] = rooms["dvorac"]
        print("\n" + c(t("new_passage"), BOLD, CYAN) + t("passage_vudodlak"))
    elif key == "e_straza" and "podzemlje" not in flags:
        flags.add("podzemlje")
        rooms["tajna_komora"].exits["istok"] = rooms["podzemlje"]
        rooms["podzemlje"].exits["zapad"] = rooms["tajna_komora"]
        print("\n" + c(t("new_passage"), BOLD, CYAN) + t("passage_straza"))
    elif key == "e_gospodar":
        flags.add("pobeda")
        print("\n" + c(t("victory"), BOLD, YELLOW))
        return True
    return False


def check_item_events(item, rooms, flags):
    if getattr(item, "key", None) == "i_rdzavi_kljuc" and "podrum_kuce" not in flags:
        flags.add("podrum_kuce")
        rooms["napustena_kuca"].exits["sjever"] = rooms["podrum_kuce"]
        rooms["podrum_kuce"].exits["jug"] = rooms["napustena_kuca"]
        print("\n" + c(t("key_word"), BOLD, YELLOW) + t("key_rusty"))


def show_shop(room):
    if not room.shop_items:
        print(c(t("no_shop"), RED))
        return
    print(c(t("shop_offer"), BOLD, CYAN))
    for item, price in room.shop_items:
        print(f"  {c('▸', YELLOW)} {c(item.name, YELLOW)}: "
              f"{c(t('gold_price', price=price), BOLD, YELLOW)} ({item.description})")


def show_inventory(player):
    print(c("◈ " + t("gold") + ": ", DIM) + c(str(player.gold), BOLD, YELLOW))
    print(c(t("inventory"), BOLD, CYAN))
    for item in player.inventory:
        bonus = c(t("bonus_attack", v=item.value), CYAN) if item.item_type == "weapon" else ""
        print(f"  {c('▸', CYAN)} {item.name}{bonus}")
    if not player.inventory:
        print(c("  " + t("empty"), DIM))
    print(c(t("potions"), BOLD, YELLOW))
    for potion in player.potions:
        print(f"  {c('▸', YELLOW)} {potion.name}")
    if not player.potions:
        print(c("  " + t("empty"), DIM))


def play(ime_igraca):
    game_title = f"IGRA_{os.getpid()}"
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetConsoleTitleW(game_title)
    else:
        print(f"\x1b]0;{game_title}\x07", end="", flush=True)
    rooms = build_world()
    start = rooms["radionica"]
    player = Character(ime_igraca)
    flags = set()
    current_room = start
    map_win = MapWindow(start, current_room, player, game_title)

    print(c(t("banner"), BOLD, YELLOW))
    print(c(t("intro", name=ime_igraca), BOLD, GREEN) + "\n")
    print(c(t("commands_label"), DIM) + c(t("commands_list"), CYAN))

    try:
        while player.is_alive():
            player.visited.add(current_room.name)
            map_win.update(start, current_room, player)
            current_room.describe()

            opcije = [t("go_opt")]
            if current_room.items:
                opcije.append(t("take_opt"))
            if current_room.enemy and current_room.enemy.is_alive():
                opcije.append(t("attack_opt"))
            if player.potions:
                opcije.append(t("drink_opt"))
            if current_room.shop_items:
                opcije.append(t("buy_opt"))
            if player.inventory or player.potions:
                opcije.append(t("sell_opt"))
            opcije.append(t("inventory_opt"))
            opcije.append(t("quit_opt"))

            hp_style = GREEN if player.hp > 50 else RED
            print("\n" + c(f"  ♥ {t('hp')} ", DIM) + c("[" + bar(player.hp, 100, 12) + "]", hp_style)
                  + c(f" {player.hp}/100", hp_style)
                  + c(f"   ⚔ {t('attack')} ", DIM) + c(str(player.attack_power), CYAN)
                  + c(f"   ◈ {t('gold')} ", DIM) + c(str(player.gold), YELLOW))
            print(c(t("options_label"), DIM) + c(", ".join(opcije), CYAN))
            command = input(c("\n  > ", BOLD, GREEN)).strip().lower().split(" ", 1)
            raw_action = command[0]
            action = CMD_ALIASES.get(raw_action, raw_action)
            arg = command[1] if len(command) > 1 else ""

            if action == "quit":
                print(c(t("thanks"), BOLD, CYAN))
                break
            elif action == "inventory":
                show_inventory(player)
            elif action == "offer":
                show_shop(current_room)
            elif action == "buy" and arg:
                offer = next(((i, price) for i, price in current_room.shop_items if i.name.lower() == arg), None)
                if not offer:
                    print(c(t("not_in_offer"), RED))
                else:
                    item, price = offer
                    if player.gold < price:
                        print(c(t("not_enough_gold", need=price, have=player.gold), RED))
                    else:
                        player.gold -= price
                        player.take_item(item)
                        if item.item_type == "weapon":
                            player.attack_power += item.value
                            print(c(t("attack_increased", v=player.attack_power), BOLD, CYAN))
                        print(c(t("paid", price=price, gold=player.gold), YELLOW))
            elif action == "sell" and arg:
                found = next((i for i in player.inventory if i.name.lower() == arg), None)
                source = player.inventory
                if not found:
                    found = next((i for i in player.potions if i.name.lower() == arg), None)
                    source = player.potions
                if not found:
                    print(c(t("no_such_item"), RED))
                elif found.item_type == "kljuc":
                    print(c(t("cant_sell_key"), RED))
                else:
                    price = max(1, found.value // 2) if found.item_type == "weapon" else 8
                    source.remove(found)
                    player.gold += price
                    if found.item_type == "weapon":
                        player.attack_power = max(10, player.attack_power - found.value)
                    print(c(t("sold", name=found.name, price=price, gold=player.gold), YELLOW))
            elif action == "drink":
                if arg:
                    potion = next((p for p in player.potions if p.name.lower() == arg), None)
                    if not potion:
                        print(c(t("no_such_potion"), RED))
                    elif getattr(potion, "potion_kind", "hp") == "hp":
                        if player.hp >= 100:
                            print(t("potion_not_needed"))
                        else:
                            player.hp = min(100, player.hp + 20)
                            player.potions.remove(potion)
                            print(c(t("drank_hp", hp=player.hp), BOLD, GREEN))
                    else:
                        if player.attack_power >= 150:
                            print(c(t("max_attack"), YELLOW))
                        else:
                            player.attack_power = min(150, player.attack_power + 10)
                            player.potions.remove(potion)
                            print(c(t("drank_atk", v=player.attack_power), BOLD, CYAN))
                else:
                    print(t("which_potion") + (", ".join(p.name for p in player.potions) if player.potions else t("no_potions")))
            elif action == "go" and arg:
                direction = DIR_ALIASES.get(arg, arg)
                if direction in current_room.exits:
                    current_room = current_room.exits[direction]
                else:
                    print(c(t("cant_go"), RED))

            elif action == "take" and arg:
                found = next((i for i in current_room.items if i.name.lower() == arg), None)
                if found:
                    player.take_item(found)
                    found.describe()
                    current_room.items.remove(found)
                    check_item_events(found, rooms, flags)
                    if found.item_type == "weapon":
                        player.attack_power += found.value
                        print(c(t("attack_increased", v=player.attack_power), BOLD, CYAN))
                else:
                    print(c(t("item_not_here"), RED))

            elif action == "attack":
                if current_room.enemy and current_room.enemy.is_alive():
                    enemy = current_room.enemy
                    enemy.hp -= player.attack_power
                    print(t("hit_enemy", enemy=c(enemy.name, BOLD, RED),
                            dmg=c(str(player.attack_power), BOLD, YELLOW),
                            hp=c(str(max(0, enemy.hp)), RED)))
                    if enemy.is_alive():
                        player.hp -= enemy.attack_power
                        print(t("enemy_hits", enemy=c(enemy.name, RED),
                                dmg=c(str(enemy.attack_power), RED),
                                hp=c(str(player.hp), GREEN if player.hp > 50 else RED)))
                    else:
                        player.gold += enemy.gold_reward
                        print(c(t("defeated_enemy", enemy=enemy.name, gold=enemy.gold_reward), BOLD, GREEN))
                        if check_events(enemy, rooms, flags):
                            break
                else:
                    print(t("nothing_to_attack"))
            else:
                print(c(t("unknown_command"), RED))
    except KeyboardInterrupt:
        print("\nHvala na igranju!")
    finally:
        map_win.close()

    if not player.is_alive():
        print(c("\n" + t("death"), BOLD, RED))


if __name__ == "__main__":
    lang = input(t("language_prompt")).strip()
    set_language(lang)
    ime_igraca = input(t("name_prompt")).strip()
    if not ime_igraca:
        ime_igraca = "Boris"
    play(ime_igraca)
