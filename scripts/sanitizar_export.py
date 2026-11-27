#!/usr/bin/env python3
"""
Sanitiza (ou apenas verifica) exports do Amazon Connect / Lex / configs antes de
publicar no GitHub.

O que ele troca por marcadores:
  - ID da conta AWS dentro de ARNs            -> 123456789012
  - IDs de instância, fila, fluxo, assistente,
    agente de IA e perfil dentro de ARNs      -> <INSTANCE_ID>, <QUEUE_ID>, ...
  - IDs de bot/alias do Lex                   -> <BOT_ID> / <BOT_ALIAS_ID>
  - Chaves de acesso AWS (AKIA..., ASIA...)   -> <AWS_ACCESS_KEY>
  - E-mails                                   -> <email>
  - Telefones fora da lista de números fictícios -> <telefone>
  - CPF (000.000.000-00)                      -> <cpf>

Uso:
  python scripts/sanitizar_export.py entrada.json -o saida.json     # sanitiza
  python scripts/sanitizar_export.py --check .                      # só varre a pasta (CI)
  python scripts/sanitizar_export.py entrada.json --extra 5599999999999 "nome-do-bucket"

Depois de sanitizar, os ARNs com <PLACEHOLDER> não importam direto no Connect:
troque pelos IDs da SUA instância antes de importar (veja fluxos-connect/README.md).
"""

import argparse
import pathlib
import re
import sys

# Telefones usados nos testes (fictícios, ver dados/beneficiarios-ficticios.md).
TELEFONES_FICTICIOS = {"41900000001", "91900000002", "71900000003"}

SUBSTITUICOES = [
    # ARNs do Connect: instance/<uuid>/queue/<uuid> etc.
    (re.compile(r"(instance/)[0-9a-f-]{36}"), r"\1<INSTANCE_ID>"),
    (re.compile(r"(queue/)[0-9a-f-]{36}"), r"\1<QUEUE_ID>"),
    (re.compile(r"(contact-flow/)[0-9a-f-]{36}"), r"\1<FLOW_ID>"),
    (re.compile(r"(assistant/)[0-9a-f-]{36}"), r"\1<ASSISTANT_ID>"),
    (re.compile(r"(ai-agent/)[0-9a-f-]{36}/[0-9a-f-]{36}"), r"\1<ASSISTANT_ID>/<AI_AGENT_ID>"),
    # Qualquer outro recurso do Connect (operating-hours, routing-profile, user, prompt, view...)
    (re.compile(r"(arn:aws:connect:[a-z0-9-]+:[0-9]{12}:instance/<INSTANCE_ID>/[a-z-]+/)[0-9a-f]{8}-[0-9a-f-]{27}"), r"\1<RESOURCE_ID>"),
    # ai-agent/<assistente>/<agente>: o ID do assistente sempre vira marcador
    (re.compile(r"(ai-agent/)[0-9a-f]{8}-[0-9a-f-]{27}/"), r"\1<ASSISTANT_ID>/"),
    # Lex: bot-alias/<BOTID>/<ALIASID>
    (re.compile(r"(bot-alias/)[A-Z0-9]{10}/[A-Z0-9]{10}"), r"\1<BOT_ID>/<BOT_ALIAS_ID>"),
    # Conta AWS dentro de qualquer ARN: arn:aws:svc:region:123456789012:
    (re.compile(r"(arn:aws[a-z-]*:[a-z0-9-]+:[a-z0-9-]*:)\d{12}(:)"), r"\g<1>123456789012\2"),
    # Segredos e dados pessoais
    (re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"), "<AWS_ACCESS_KEY>"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<email>"),
    (re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"), "<cpf>"),
]

# Telefones: +55 41 9xxxx-xxxx, +1 855-..., etc. (ignora os fictícios de teste)
RE_TELEFONE = re.compile(r"(?<![\w/])\+?\d[\d\s().-]{9,16}\d(?![\w/])")

# Padrões que, se ainda existirem, reprovam o --check.
PADROES_PROIBIDOS = {
    "ID de conta AWS em ARN": re.compile(r"arn:aws[a-z-]*:[a-z0-9-]+:[a-z0-9-]*:(?!123456789012)\d{12}:"),
    "UUID em ARN": re.compile(r"arn:aws[^\"\s]*/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    "Chave de acesso AWS": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "E-mail": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "CPF": re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b"),
}

EXTENSOES = {".json", ".md", ".py", ".yaml", ".yml", ".txt", ".html", ".js", ".csv"}
IGNORAR = {".git", "node_modules", "__pycache__", "pdf"}


def _trocar_telefone(m):
    so_digitos = re.sub(r"\D", "", m.group(0))
    if so_digitos == "123456789012":  # marcador de conta AWS já sanitizada
        return m.group(0)
    if any(so_digitos.endswith(f) for f in TELEFONES_FICTICIOS):
        return m.group(0)
    return "<telefone>"


def sanitizar(texto, extras=(), mapa=None):
    # Marcadores personalizados primeiro (ex.: distinguir agente de voz e de chat)
    for real, marcador in (mapa or {}).items():
        texto = texto.replace(real, marcador)
    for padrao, troca in SUBSTITUICOES:
        texto = padrao.sub(troca, texto)
    texto = RE_TELEFONE.sub(_trocar_telefone, texto)
    for extra in extras:
        texto = texto.replace(extra, "<removido>")
    return texto


def varrer(raiz):
    problemas = []
    for caminho in pathlib.Path(raiz).rglob("*"):
        if (not caminho.is_file() or caminho.suffix.lower() not in EXTENSOES
                or any(p in IGNORAR for p in caminho.parts)
                or caminho.name == pathlib.Path(__file__).name):
            continue
        for n, linha in enumerate(caminho.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            for nome, padrao in PADROES_PROIBIDOS.items():
                if padrao.search(linha):
                    problemas.append(f"{caminho}:{n}: {nome}")
    return problemas


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrada", help="arquivo a sanitizar, ou pasta com --check")
    ap.add_argument("-o", "--saida", help="arquivo de saída (padrão: imprime na tela)")
    ap.add_argument("--check", action="store_true", help="só varre e falha se achar dado sensível")
    ap.add_argument("--extra", nargs="*", default=[], help="textos extras a remover (ex.: nome do bucket)")
    ap.add_argument("--mapa", nargs="*", default=[], metavar="REAL=<MARCADOR>",
                    help='troca um ID específico por um marcador legível, ex.: "TRAMGRA69J=<BOT_ID_G6>"')
    args = ap.parse_args()

    if args.check:
        problemas = varrer(args.entrada)
        for p in problemas:
            print("⚠️ ", p)
        print("OK: nada sensível encontrado." if not problemas else f"{len(problemas)} problema(s).")
        sys.exit(1 if problemas else 0)

    mapa = dict(item.split("=", 1) for item in args.mapa)
    limpo = sanitizar(pathlib.Path(args.entrada).read_text(encoding="utf-8"), args.extra, mapa)
    if args.saida:
        pathlib.Path(args.saida).write_text(limpo, encoding="utf-8")
        print(f"Gravado em {args.saida}. Revise o arquivo antes de dar commit.")
    else:
        print(limpo)


if __name__ == "__main__":
    main()
