#!/usr/bin/env python3
"""Servidor local da página de postagens (só biblioteca padrão).

  /usr/bin/python3 /Volumes/PortableSSD/Animation/SISTEMA/TABELAS-DE-POSTAGENS/pagina/servidor.py [porta]

- Arquivos estáticos da pasta deste script.
- GET  /video?id=<n>  transmite o "video" do item n de dados.json (com Range).
- POST /abrir?id=<n>  roda `open -R <arquivo>` (mostra no Finder).
Segurança: o navegador só manda o índice; o caminho vem do dados.json,
precisa existir e ficar dentro de /Volumes/PortableSSD/Animation.
Escuta só em 127.0.0.1.
"""
import json
import mimetypes
import os
import re
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.realpath("/Volumes/PortableSSD/Animation")
DADOS = os.path.join(PASTA, "dados.json")
HOST = "127.0.0.1"
PORTA = int(sys.argv[1]) if len(sys.argv) > 1 else 5420
BLOCO = 1024 * 512


def video_por_parte(itens, serie, parte):
    """Vídeo de um episódio (série + parte): cartão com essa parte ou o episódio no "+"."""
    for it in itens:
        if it.get("serie") == serie and it.get("parte") == parte and it.get("video"):
            return it["video"]
    for it in itens:
        if it.get("serie") != serie:
            continue
        for e in it.get("eps") or []:
            if e.get("parte") == parte and e.get("video"):
                return e["video"]
    return None


def caminho_do_item(qs):
    """Devolve o caminho real do vídeo pedido (?id=<n> ou ?s=<série>&p=<parte>), ou None."""
    try:
        with open(DADOS, encoding="utf-8") as f:
            itens = json.load(f).get("itens", [])
        if "s" in qs:
            v = video_por_parte(itens, qs["s"][0], qs.get("p", [""])[0])
        else:
            n = int(qs.get("id", [""])[0])
            if n < 0 or n >= len(itens):
                return None
            v = itens[n].get("video")
        if not isinstance(v, str) or not os.path.isabs(v):
            return None
        real = os.path.realpath(v)
        if not real.startswith(RAIZ + os.sep) or not os.path.isfile(real):
            return None
        return real
    except (ValueError, OSError, json.JSONDecodeError, AttributeError):
        return None


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/video":
            return self.video(parse_qs(u.query), corpo=True)
        return super().do_GET()

    def do_HEAD(self):
        u = urlparse(self.path)
        if u.path == "/video":
            return self.video(parse_qs(u.query), corpo=False)
        return super().do_HEAD()

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/abrir":
            return self.send_error(404)
        arq = caminho_do_item(parse_qs(u.query))
        if not arq:
            return self.send_error(404, "Item sem vídeo válido")
        try:
            subprocess.run(["/usr/bin/open", "-R", arq], check=True, timeout=10)
        except Exception as e:  # noqa: BLE001
            return self.send_error(500, str(e))
        corpo = b'{"ok":true}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def video(self, qs, corpo):
        arq = caminho_do_item(qs)
        if not arq:
            return self.send_error(404, "Item sem vídeo válido")
        tam = os.path.getsize(arq)
        ini, fim = 0, tam - 1
        parcial = False
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", "").strip())
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                ini = int(m.group(1))
                if m.group(2):
                    fim = min(int(m.group(2)), tam - 1)
            else:  # bytes=-N (últimos N)
                ini = max(0, tam - int(m.group(2)))
            if ini > fim or ini >= tam:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{tam}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            parcial = True
        tipo = mimetypes.guess_type(arq)[0] or "video/mp4"
        if not tipo.startswith("video/"):
            tipo = "video/mp4"
        self.send_response(206 if parcial else 200)
        self.send_header("Content-Type", tipo)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(fim - ini + 1))
        if parcial:
            self.send_header("Content-Range", f"bytes {ini}-{fim}/{tam}")
        self.end_headers()
        if not corpo:
            return
        try:
            with open(arq, "rb") as f:
                f.seek(ini)
                falta = fim - ini + 1
                while falta > 0:
                    b = f.read(min(BLOCO, falta))
                    if not b:
                        break
                    self.wfile.write(b)
                    falta -= len(b)
        except (BrokenPipeError, ConnectionResetError):
            pass  # o <video> corta conexões ao avançar/voltar

    def log_message(self, fmt, *args):
        if "/video" not in str(args[0] if args else ""):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    os.chdir(PASTA)
    srv = ThreadingHTTPServer((HOST, PORTA), partial(Handler, directory=PASTA))
    print(f"Postagens em http://{HOST}:{PORTA}/  (Ctrl+C para parar)", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
