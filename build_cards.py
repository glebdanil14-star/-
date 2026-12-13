#!/usr/bin/env python3
"""Один раз рисует карточки всех твистедов в папку cards/ (воркер Дендиса берёт их оттуда).
Картинки — рендеры с вики, оформление — как раньше в bot.py (make_card)."""
import os
import re
import sys

from bot import TOONS, WIKI, download, http_get_json, make_card
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cards")
EXTRA = ["Waxwell", "Dyle", "Dessa", "Dioda", "Bassie", "Brusha"]


def file_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", name.replace("&", "and")) + ".jpg"


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    names = list(dict.fromkeys(list(TOONS) + EXTRA))
    ok = 0
    for name in names:
        path = os.path.join(OUT, file_name(name))
        if os.path.exists(path) and "--force" not in sys.argv:
            ok += 1
            continue
        try:
            # Прямая ссылка на файл через API вики (Special:FilePath отдаёт 403)
            data = http_get_json(f"{WIKI}/api.php", {
                "action": "query", "titles": f"File:Twisted {name} Render.png",
                "prop": "imageinfo", "iiprop": "url", "format": "json", "formatversion": "2",
            })
            info = data["query"]["pages"][0].get("imageinfo")
            if not info:
                raise RuntimeError("нет файла на вики")
            card = make_card(download(info[0]["url"]))
        except Exception as e:
            print(f"[skip] {name}: {e}")
            continue
        with open(path, "wb") as f:
            f.write(card)
        ok += 1
        print(f"[ok] {name}")
    print(f"Готово: {ok} из {len(names)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
