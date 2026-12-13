#!/usr/bin/env python3
"""Ripristina i file binari da eventuali copie .b64 nel repository.

Alcuni canali di pubblicazione trasportano solo testo: .blend, .glb,
texture e render possono essere presenti come `<nome>.b64`.
Questo script li decodifica accanto al file .b64, senza sovrascrivere
file esistenti con contenuto diverso.
"""
import base64
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    restored = 0
    for b64 in sorted(ROOT.rglob("*.b64")):
        target = b64.with_suffix("")
        data = base64.b64decode(b64.read_text(encoding="utf-8"))
        if target.exists():
            if target.read_bytes() == data:
                print("ok (gia' presente):", target.relative_to(ROOT))
                continue
            print("ATTENZIONE, esiste con contenuto diverso, non sovrascrivo:",
                  target.relative_to(ROOT))
            continue
        target.write_bytes(data)
        print("ripristinato:", target.relative_to(ROOT),
              len(data), "byte, sha256", hashlib.sha256(data).hexdigest()[:16])
        restored += 1
    print("file ripristinati:", restored)


if __name__ == "__main__":
    main()
