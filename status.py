#!/usr/bin/env python3
"""Atualiza AO VIVO o cartão de um episódio no painel (regra do CEO 16/12: o painel mostra o que cada sessão está fazendo agora).

Uso (de qualquer pasta):
  python3 /Volumes/PortableSSD/Animation/SISTEMA/PAINEL-DE-POSTAGENS/status.py "<SÉRIE>" <PARTE> <etapa> "<o que está fazendo, curto>" [--secao criado|analise] [--video caminho.mp4] [--titulo "Título"]

Etapas (tag do cartão):
  roteiro       escrevendo/ajustando o roteiro
  vozes         gerando ou cortando vozes
  codigo        escrevendo código da cena 3D
  som           mixando som
  doublecheck   DOUBLE CHECK (antes ou depois do render)
  renderizando  render rodando
  capa          fazendo a capa
  esperando     parado (cota do Gemini, fila do lote, resposta do CEO) — diga o quê na frase
  analise       vídeo entregue, CEO revisar  (limpa a linha ao vivo)
  criado        primeira versão entregue, ninguém revisou ainda (limpa a linha ao vivo)

Se o cartão não existir, ele é criado (em --secao, padrão "criado").
Faz git pull --rebase, grava, registra no LOG.md e dá push (tenta de novo se alguém subiu antes).
"""
import json, subprocess, sys, os, time, argparse, datetime

REPO = os.path.dirname(os.path.abspath(__file__))
ETAPAS = {"roteiro", "vozes", "codigo", "som", "doublecheck", "renderizando", "capa", "esperando", "analise", "criado", "producao"}

ap = argparse.ArgumentParser()
ap.add_argument("serie"); ap.add_argument("parte"); ap.add_argument("etapa"); ap.add_argument("frase", nargs="?", default="")
ap.add_argument("--secao"); ap.add_argument("--video"); ap.add_argument("--titulo"); ap.add_argument("--quem", default="Claude")
a = ap.parse_args()
if a.etapa not in ETAPAS: sys.exit(f"etapa inválida: {a.etapa} (use {', '.join(sorted(ETAPAS))})")
parte = a.parte.upper() if a.parte.upper().startswith(("P", "EP")) else f"P{a.parte}"
serie = a.serie.upper()

def git(*c, ok=False):
    r = subprocess.run(["git", *c], cwd=REPO, capture_output=True, text=True)
    if r.returncode and not ok: raise SystemExit(r.stderr)
    return r

for tentativa in range(5):
    git("pull", "-q", "--rebase", ok=True)
    p = os.path.join(REPO, "dados.json"); d = json.load(open(p))
    it = next((i for i in d["itens"] if i["serie"].upper() == serie and i["parte"].upper() == parte and i["secao"] != "postadas"), None)
    if not it:
        base = next((i for i in d["itens"] if i["serie"].upper() == serie), {})
        it = dict(secao=a.secao or "criado", serie=base.get("serie", serie), parte=parte, titulo=a.titulo or "", cor=base.get("cor", "#EE1844"), img=base.get("img", ""))
        d["itens"].append(it)
    if a.secao: it["secao"] = a.secao
    if a.titulo: it["titulo"] = a.titulo
    if a.video: it["video"] = os.path.abspath(a.video)
    it["estado"] = a.etapa
    if a.etapa in ("analise", "criado"):
        it.pop("fazendo", None); it.pop("desde", None)
        if a.frase: it["nota"] = a.frase
    else:
        it["fazendo"] = a.frase or a.etapa
        it["desde"] = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M")
    json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
    o_que = f"{serie} {parte} → {a.etapa}" + (f": {a.frase}" if a.frase else "")
    subprocess.run([sys.executable, "registrar.py", "--quem", f"{a.quem}", "--o-que", o_que], cwd=REPO, capture_output=True)
    git("add", "-A"); git("commit", "-qm", f"status: {o_que}", ok=True)
    if git("push", "-q", ok=True).returncode == 0:
        print("painel:", o_que); break
    git("reset", "-q", "--hard", "HEAD~1"); time.sleep(3)
else:
    sys.exit("não consegui subir (5 tentativas)")
