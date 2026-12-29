# Trezor od zupcanika

Tekstualna avantura u terminalu sa zasebnim prozorom podijeljenim na dvije jednake polovine: **gore mapa, dolje inventar**. Kad se igrica pokrene, terminal sa igrom ide na lijevu polovinu ekrana, a prozor sa mapom/inventarom na desnu. Mapa se azurira svakim potezom (otkrivene sobe, trenutna lokacija, predmeti, neprijatelji, HP, napad i zlato).

Cilj: istraziti 17 soba, pobijediti cuvare, kupovati i prodavati opremu i na kraju poraziti **Gospodara trezora** u Podzemnom jezeru.

Na pocetku se bira jezik: `Language (srpski/english):`. Sve (sobe, predmeti, neprijatelji, komande, mapa i inventar) prelazi na izabrani jezik.

## Pokretanje

Potreban je Python 3.10+ (bez dodatnih paketa):

```bash
python3 main.py
```

Komande (srpski / english): `idi` / `go`, `uzmi` / `take`, `popij` / `drink`, `napadni` / `attack`, `kupi` / `buy`, `prodaj` / `sell`, `ponuda` / `offer`, `inventar` / `inventory`, `izlaz` / `quit`. Pravci: `sjever`/`north`, `jug`/`south`, `istok`/`east`, `zapad`/`west`.

Prodavnice su na Pijaci i u Dvorcu; zlato se dobija od porazenih neprijatelja.

## Bez instaliranog Pythona

Moze se napraviti jedan izvrsni fajl pomocu PyInstallera:

```bash
pip install pyinstaller
pyinstaller --onefile main.py
```

Rezultat je `dist/main` na Linuxu, odnosno `dist/main.exe` na Windowsu. Svi fajlovi igre su ugradjeni u taj fajl.

## Napomena o prozorima

- Linux: otvara se terminal emulator (alacritty, xterm, gnome-terminal, kitty, ...); na KDE/Waylandu i X11 prozori se automatski smjestaju lijevo/desno.
- Windows: koristi se Windows Terminal (`wt.exe`) ili `cmd /c start`, a pozicije se postavljaju preko Win32 API-ja.
- Ako nema grafickog display-a, igra radi i bez prozora sa mapom.

## Fajlovi

- `main.py` - tok igre, sobe, neprijatelji, prodavnica i komande
- `room.py`, `item.py`, `character.py` - sobe, predmeti, igrac i neprijatelji
- `map_view.py` - raspored soba, crtanje mape i inventara
- `map_launcher.py` - pokretanje i pozicioniranje prozora
- `map_window.py` - prikaz mape i inventara u zasebnom prozoru
# shadows-of-the-underworld
