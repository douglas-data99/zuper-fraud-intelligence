"""Desloca as datas de 2019-2021 em arquivos de texto em +1827 dias (261 semanas: mesmo dia da semana).

Uso único (27/11/2026): a base Sparkov (2019-2020) passa a aparecer como 2024-2025 a partir da Silver.
A Bronze fica com as datas originais do arquivo do Kaggle. Uso: python tools/deslocar_datas.py arquivo [arquivo...]
Formatos tratados: AAAA-MM-DD (com hora opcional, preservada) e DD/MM/AAAA. Só anos 2019, 2020 e 2021.
"""
import re
import sys
from datetime import date, timedelta

DIAS = 1827


def iso(m):
    d = date(int(m.group(1)), int(m.group(2)), int(m.group(3))) + timedelta(days=DIAS)
    return d.isoformat()


def br(m):
    d = date(int(m.group(3)), int(m.group(2)), int(m.group(1))) + timedelta(days=DIAS)
    return d.strftime("%d/%m/%Y")


ISO = re.compile(r"\b(2019|2020|2021)-(\d{2})-(\d{2})(?!\d)")
BR = re.compile(r"\b(\d{2})/(\d{2})/(2019|2020|2021)\b")

if __name__ == "__main__":
    for arq in sys.argv[1:]:
        s = open(arq, encoding="utf-8").read()
        n = len(ISO.findall(s)) + len(BR.findall(s))
        s = BR.sub(br, ISO.sub(iso, s))
        open(arq, "w", encoding="utf-8", newline="").write(s)
        print(f"{arq}: {n} datas")
