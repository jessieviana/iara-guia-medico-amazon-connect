#!/usr/bin/env python3
"""
Gera um diagrama Mermaid COMPLETO (todos os blocos e transições) a partir do export
JSON de um fluxo do Amazon Connect. Serve para conferir se a documentação bate com o fluxo real.

    python scripts/flow_to_mermaid.py fluxos-connect/iara-fluxo-principal.json docs/fluxo-completo.mmd
"""
import json
import re
import sys
from collections import defaultdict


def idn(nome):
    return "n" + re.sub(r"\W", "_", nome)


def rotulo(nome):
    return nome.replace('"', "'")


def main(entrada, saida):
    flow = json.load(open(entrada, encoding="utf-8"))
    meta = flow["Metadata"]["ActionMetadata"]
    acoes = {a["Identifier"]: a for a in flow["Actions"]}

    def nome(i):
        m = meta.get(i, {})
        if i == "e550e9ef-d839-4e05-ace5-7cda093a2f0d":
            return "fila da Iara (hook)"
        return i

    linhas = ["flowchart LR"]
    for i, a in acoes.items():
        forma = {"Compare": ("{", "}"), "Loop": ("{", "}"), "DisconnectParticipant": ("([", "])")}.get(a["Type"], ("[", "]"))
        linhas.append(f'    {idn(i)}{forma[0]}"{rotulo(nome(i))}<br/><small>{a["Type"]}</small>"{forma[1]}')

    erros = defaultdict(set)
    for i, a in acoes.items():
        t = a.get("Transitions", {})
        if t.get("NextAction"):
            linhas.append(f"    {idn(i)} --> {idn(t['NextAction'])}")
        for c in t.get("Conditions", []):
            r = " / ".join(c["Condition"]["Operands"])
            linhas.append(f'    {idn(i)} -->|"{rotulo(r)}"| {idn(c["NextAction"])}')
        for e in t.get("Errors", []):
            if e["NextAction"] != t.get("NextAction"):
                linhas.append(f'    {idn(i)} -.->|"{e["ErrorType"]}"| {idn(e["NextAction"])}')
    open(saida, "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    print(f"{len(acoes)} blocos -> {saida}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
