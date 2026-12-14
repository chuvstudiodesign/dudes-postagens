#!/usr/bin/env python3
"""Registra no LOG.md o que mudou no dados.json desde o último commit.

Uso (depois de editar o dados.json, antes do commit):
  python3 registrar.py --quem "Lucas (Claude)" --o-que "BOIA P4 pronta para sex 18/12 19h"

O que faz:
  1. Compara o dados.json atual com o do último commit (git show HEAD:dados.json).
  2. Escreve no topo do LOG.md: data e hora, quem, o que (frase) e a lista automática das mudanças.
  3. Atualiza "atualizado" e "atualizado_por" no dados.json.
Depois: git add -A && git commit -m "<o que>" && git push
"""
import argparse, json, os, subprocess, sys
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
DADOS = os.path.join(AQUI, "dados.json")
LOG = os.path.join(AQUI, "LOG.md")
CAB = "# Histórico do painel de postagens\n\nO mais novo fica em cima. Cada entrada é escrita pelo `registrar.py`.\n"


def chave(it):
    return (it.get("serie", ""), it.get("parte", ""), it.get("conta", ""))


def rotulo(it):
    c = f" [{it['conta']}]" if it.get("conta") else ""
    return f"{it.get('serie', '?')} {it.get('parte', '')}{c}".strip()


def eps_txt(eps):
    return {e.get("parte"): (e.get("insta"), e.get("dudes")) for e in (eps or [])}


def diferencas(antes, depois):
    linhas = []
    a = {chave(i): i for i in antes.get("itens", [])}
    b = {chave(i): i for i in depois.get("itens", [])}
    for k in b.keys() - a.keys():
        linhas.append(f"- novo: {rotulo(b[k])} em {b[k].get('secao')}")
    for k in a.keys() - b.keys():
        linhas.append(f"- saiu: {rotulo(a[k])} (estava em {a[k].get('secao')})")
    for k in a.keys() & b.keys():
        x, y = a[k], b[k]
        if x.get("secao") != y.get("secao"):
            linhas.append(f"- {rotulo(y)}: {x.get('secao')} → {y.get('secao')}")
        for campo in ("titulo", "estado", "agenda", "postado", "nota", "img"):
            if x.get(campo) != y.get(campo) and not (campo == "estado" and x.get("secao") != y.get("secao")):
                linhas.append(f"- {rotulo(y)}: {campo} '{x.get(campo, '')}' → '{y.get(campo, '')}'")
        ea, eb = eps_txt(x.get("eps")), eps_txt(y.get("eps"))
        for p in eb:
            if p not in ea:
                linhas.append(f"- {rotulo(y)}: episódio {p} entrou na lista")
            elif ea[p] != eb[p]:
                ig, du = eb[p]
                linhas.append(f"- {rotulo(y)}: {p} agora Insta {'sim' if ig else 'não'} · DUDE'S {'sim' if du else 'não'}")
    for campo in ("contas", "responsaveis"):
        xa, xb = antes.get(campo, {}), depois.get(campo, {})
        for s in sorted(set(xa) | set(xb)):
            if xa.get(s) != xb.get(s):
                linhas.append(f"- {campo} {s}: {xa.get(s)} → {xb.get(s)}")
    return linhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quem", required=True, help="quem mexeu (ex.: 'Lucas (Claude)')")
    ap.add_argument("--o-que", required=True, dest="oque", help="frase curta do que foi feito")
    ap.add_argument("--quando", help="data e hora, padrão agora (AAAA-MM-DD HH:MM)")
    a = ap.parse_args()
    try:
        antes = json.loads(subprocess.run(["git", "show", "HEAD:dados.json"], cwd=AQUI, capture_output=True, text=True, check=True).stdout)
    except Exception:
        antes = {"itens": []}
    depois = json.load(open(DADOS, encoding="utf-8"))
    linhas = diferencas(antes, depois) or ["- (sem mudança nos itens; só texto ou ordem)"]
    quando = a.quando or datetime.now().strftime("%Y-%m-%d %H:%M")
    entrada = f"\n## {quando} · {a.quem}\n{a.oque}\n\n" + "\n".join(linhas) + "\n"
    velho = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else CAB
    corpo = velho[len(CAB):] if velho.startswith(CAB) else velho
    open(LOG, "w", encoding="utf-8").write(CAB + entrada + corpo)
    depois["atualizado"] = quando.replace(" ", "T")
    depois["atualizado_por"] = a.quem
    json.dump(depois, open(DADOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(entrada)


if __name__ == "__main__":
    sys.exit(main())
