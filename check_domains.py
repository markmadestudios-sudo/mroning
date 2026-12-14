"""Which obvious domains exist for each business?  uv run check_domains.py "Name|Town" ...

A hit is not proof the site is theirs: open it and check. No hit is not proof there is no site.
"""
import itertools
import socket
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

FILLER = {"de", "del", "la", "el", "i", "y", "the", "sl", "slu"}
TRADE = {"peluqueria", "perruqueria", "barberia", "barber", "shop", "taller", "talleres", "auto", "autotaller",
         "centro", "centre", "estetica", "salon", "salo", "studio", "estudio"}


def words(text):
    text = unicodedata.normalize("NFKD", text.casefold()).encode("ascii", "ignore").decode()
    return "".join(c if c.isalnum() else " " for c in text).split()


def guesses(name, town):
    full = [w for w in words(name) if w not in words(town)]
    short = [w for w in full if w not in FILLER]
    core = [w for w in short if w not in TRADE]
    stems = set()
    for part in (full, short, core):
        if part and len("".join(part)) >= 4:
            stems |= {"".join(part), "-".join(part)}
    stems |= {stem + words(town)[0] for stem in list(stems)}
    return sorted(f"{stem}.{end}" for stem, end in itertools.product(stems, ("com", "es", "cat")))


def exists(domain):
    for host in (domain, "www." + domain):
        try:
            socket.getaddrinfo(host, 443)
            return domain
        except OSError:
            pass
    return None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ThreadPoolExecutor(30) as pool:
        for entry in sys.argv[1:]:
            name, town = entry.split("|")
            tried = guesses(name, town)
            found = [d for d in pool.map(exists, tried) if d]
            print(f"{name} | tried {len(tried)} | EXISTS: {', '.join(found) or 'none'}")
