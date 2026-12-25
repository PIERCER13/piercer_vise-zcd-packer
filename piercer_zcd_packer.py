#!/usr/bin/env python3
"""Piercer VISE ZCD Packer & Slot Manager (GTA VI 1.0.2.1 / VISE / GTA VI MP).

Audita, organiza e otimiza bibliotecas de animacoes .zcd para respeitar o limite
de slots de add-on do ClipStore / vise-vfs (padrao: 1.024 arquivos .zcd por sessao),
evitando partes orfas (__1ofN..__NofN) e maximizando quantos emotes completos cabem.

Autor: Piercer | Framezero Development
Discord: https://discord.gg/framezerodevelopment | Loja: https://framezero.store
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys
from collections import defaultdict

PART_RE = re.compile(r"^(.+)__(\d+)of(\d+)$", re.I)

CATEGORIES = [
    ("dancas", ("danca", "dance", "passo", "samba", "ballet", "shuffle", "twerk", "floss", "boogie", "disco", "groove")),
    ("poses", ("pose", "model", "selfie", "lean", "crossarms")),
    ("trends", ("trend", "tiktok", "viral")),
    ("props", ("prop", "objeto", "phone", "drink", "smoke", "coffee", "guitar", "box")),
    ("relax", ("sentar", "deitar", "sitdown", "sleep", "sitting", "sit", "bed", "chair")),
    ("acao", ("work", "trabalho", "job", "lazer", "treino", "workout", "pushup", "yoga", "clean")),
    ("dupla", ("dupla", "duo", "pair", "casal", "shared", "buddy", "hifive", "hug")),
    ("carro", ("carro", "vehicle", "drive", "drift", "car")),
    ("emotes", ()),
]


def classify_name(name: str) -> str:
    low = name.lower()
    for cat, words in CATEGORIES:
        for w in words:
            if w in low:
                return cat
    return "emotes"


def scan_zcds(root: pathlib.Path, recursive: bool = True):
    files = sorted(root.rglob("*.zcd") if recursive else root.glob("*.zcd"))
    groups: dict[str, dict] = {}
    for f in files:
        # Ignora pasta de overflow se estiver dentro do root
        if "_disabled_overflow" in f.parts:
            continue
        stem = f.stem
        m = PART_RE.match(stem)
        if m:
            base, idx, total = m.group(1), int(m.group(2)), int(m.group(3))
        else:
            base, idx, total = stem, 1, 1
        g = groups.get(base)
        if g is None:
            g = {
                "base": base,
                "category": classify_name(base),
                "expected": total,
                "parts": {},
                "bytes": 0,
                "loop": base.lower().startswith(("framezero_l_", "fz_l_")),
            }
            groups[base] = g
        g["parts"][idx] = f
        g["bytes"] += f.stat().st_size

    complete = []
    orphans = []
    for base, g in sorted(groups.items()):
        expected = g["expected"]
        if len(g["parts"]) == expected and all(i in g["parts"] for i in range(1, expected + 1)):
            g["files"] = [g["parts"][i] for i in range(1, expected + 1)]
            g["slots"] = len(g["files"])
            complete.append(g)
        else:
            g["files"] = [g["parts"][i] for i in sorted(g["parts"])]
            g["slots"] = len(g["files"])
            orphans.append(g)
    return complete, orphans


def simulate_alphabetical(complete, orphans, limit: int):
    """Simula o comportamento padrao do vise-vfs (carrega em ordem alfabetica ate o limite)."""
    all_files = []
    for g in complete + orphans:
        for f in g["files"]:
            all_files.append((f.name.lower(), g["base"], f))
    all_files.sort(key=lambda x: x[0])
    loaded = all_files[:limit]
    loaded_by_base = defaultdict(int)
    for _, base, _ in loaded:
        loaded_by_base[base] += 1
    expected_map = {g["base"]: g["expected"] for g in complete + orphans}
    ok_emotes = 0
    cut_orphans = 0
    for base, cnt in loaded_by_base.items():
        if cnt == expected_map.get(base, 0):
            ok_emotes += 1
        else:
            cut_orphans += 1
    return ok_emotes, cut_orphans, len(all_files)


def select_for_limit(complete: list[dict], limit: int, strategy: str, preferred_cats: list[str]):
    """Escolhe emotes completos que cabem dentro do limite de slots .zcd."""
    if strategy == "max-emotes":
        # Prioriza emotes com menos partes (1 parte -> 2 partes -> 3 partes...) para maximizar total
        ordered = sorted(complete, key=lambda g: (g["slots"], g["bytes"], g["base"]))
    elif strategy == "categories":
        prio = {c.strip().lower(): i for i, c in enumerate(preferred_cats)}
        ordered = sorted(
            complete,
            key=lambda g: (prio.get(g["category"], 999), g["slots"], g["base"]),
        )
    elif strategy == "balanced":
        # Intercala categorias (round-robin), pegando emotes menores primeiro em cada categoria
        by_cat = defaultdict(list)
        for g in sorted(complete, key=lambda x: (x["slots"], x["base"])):
            by_cat[g["category"]].append(g)
        ordered = []
        cats = [c for c, _ in CATEGORIES if by_cat[c]]
        while cats:
            next_cats = []
            for c in cats:
                if by_cat[c]:
                    ordered.append(by_cat[c].pop(0))
                if by_cat[c]:
                    next_cats.append(c)
            cats = next_cats
    else:
        ordered = sorted(complete, key=lambda g: g["base"])

    selected = []
    overflow = []
    used = 0
    for g in ordered:
        if used + g["slots"] <= limit:
            selected.append(g)
            used += g["slots"]
        else:
            overflow.append(g)
    return selected, overflow, used


def cmd_audit(args):
    root = pathlib.Path(args.dir)
    if not root.exists():
        print(f"[ERRO] Pasta nao encontrada: {root}", file=sys.stderr)
        return 1
    complete, orphans = scan_zcds(root, recursive=not args.no_recursive)
    total_slots = sum(g["slots"] for g in complete) + sum(g["slots"] for g in orphans)
    alpha_ok, alpha_cut, _ = simulate_alphabetical(complete, orphans, args.limit)
    max_sel, _, max_used = select_for_limit(complete, args.limit, "max-emotes", [])

    by_cat = defaultdict(lambda: [0, 0])
    for g in complete:
        by_cat[g["category"]][0] += 1
        by_cat[g["category"]][1] += g["slots"]

    report = {
        "dir": str(root),
        "slot_limit": args.limit,
        "total_zcd_files": total_slots,
        "complete_emotes": len(complete),
        "orphan_emotes": len(orphans),
        "overflow_zcd_files": max(0, total_slots - args.limit),
        "alphabetical_loaded_emotes": alpha_ok,
        "alphabetical_cut_orphans": alpha_cut,
        "optimized_max_emotes": len(max_sel),
        "optimized_slots_used": max_used,
        "gain_emotes": len(max_sel) - alpha_ok,
        "categories": {k: {"emotes": v[0], "zcd_slots": v[1]} for k, v in sorted(by_cat.items())},
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("============================================================")
    print("  Piercer VISE ZCD Packer & Slot Manager - Auditoria")
    print("============================================================")
    print(f"Pasta analisada        : {root}")
    print(f"Limite de slots (.zcd) : {args.limit}")
    print(f"Arquivos .zcd achados  : {total_slots}")
    print(f"Emotes completos       : {len(complete)}")
    print(f"Partes orfas (quebr.)  : {len(orphans)}")
    print("------------------------------------------------------------")
    if total_slots > args.limit:
        print(f"[AVISO] Excedeu o limite em {total_slots - args.limit} arquivos .zcd!")
        print(f"  Sem otimizar (ordem alfabetica): ~{alpha_ok} emotes funcionam ({alpha_cut} cortados no meio)")
        print(f"  Com estrategia 'max-emotes'    :  {len(max_sel)} emotes completos ({max_used}/{args.limit} slots, +{len(max_sel) - alpha_ok} emotes!)")
    else:
        print(f"[OK] Tudo cabe no limite ({total_slots}/{args.limit} slots).")
    print("------------------------------------------------------------")
    print("Por categoria:")
    for cat, (em, sl) in sorted(by_cat.items(), key=lambda x: -x[1][0]):
        print(f"  - {cat:<10} : {em:>4} emotes  ({sl:>4} .zcd)")
    print("============================================================")
    return 0


def cmd_optimize(args):
    root = pathlib.Path(args.dir)
    if not root.exists():
        print(f"[ERRO] Pasta nao encontrada: {root}", file=sys.stderr)
        return 1
    complete, orphans = scan_zcds(root, recursive=not args.no_recursive)
    pref = [c.strip() for c in (args.categories or "").split(",") if c.strip()]
    selected, overflow, used = select_for_limit(complete, args.limit, args.strategy, pref)

    print(f"[INFO] Estrategia '{args.strategy}' | Limite: {args.limit} slots")
    print(f"[INFO] Selecionados: {len(selected)} emotes completos ({used}/{args.limit} .zcd)")
    print(f"[INFO] Excedentes  : {len(overflow)} emotes + {len(orphans)} orfaos")

    if args.out:
        out_dir = pathlib.Path(args.out)
        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
        copied = 0
        for g in selected:
            for f in g["files"]:
                if not args.dry_run:
                    shutil.copy2(f, out_dir / f.name)
                copied += 1
        print(f"[OK] {'Simulacao:' if args.dry_run else 'Copiados:'} {copied} arquivos .zcd para {out_dir}")
        return 0

    # Modo in-place: move excedentes e orfaos para _disabled_overflow (reversivel)
    over_dir = root / "_disabled_overflow"
    moved = 0
    if not args.dry_run and (overflow or orphans):
        over_dir.mkdir(parents=True, exist_ok=True)
    for g in overflow + orphans:
        for f in g["files"]:
            if not args.dry_run:
                shutil.move(str(f), str(over_dir / f.name))
            moved += 1
    print(f"[OK] {'Simulacao:' if args.dry_run else 'Movidos:'} {moved} .zcd excedentes/orfaos para {over_dir}")
    print("[DICA] Use o comando 'restore' para devolver tudo a pasta original a qualquer momento.")
    return 0


def cmd_restore(args):
    root = pathlib.Path(args.dir)
    over_dir = root / "_disabled_overflow"
    if not over_dir.exists():
        print("[INFO] Nenhuma pasta _disabled_overflow encontrada. Nada a restaurar.")
        return 0
    restored = 0
    for f in sorted(over_dir.glob("*.zcd")):
        shutil.move(str(f), str(root / f.name))
        restored += 1
    try:
        over_dir.rmdir()
    except OSError:
        pass
    print(f"[OK] Restaurados {restored} arquivos .zcd para {root}")
    return 0


def main():
    p = argparse.ArgumentParser(
        prog="piercer_zcd_packer",
        description="Auditor e otimizador de slots .zcd para VISE e servidores GTA VI MP.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("audit", help="Audita uso de slots .zcd e detecta partes orfas.")
    p_aud.add_argument("dir", help="Pasta com .zcd (ex: mods/stream/addon ou assets/biblioteca)")
    p_aud.add_argument("--limit", type=int, default=1024, help="Limite de slots .zcd (padrao: 1024)")
    p_aud.add_argument("--no-recursive", action="store_true", help="Nao entrar em subpastas")
    p_aud.add_argument("--json", action="store_true", help="Saida em JSON")
    p_aud.set_defaults(func=cmd_audit)

    p_opt = sub.add_parser("optimize", help="Otimiza a pasta para caber no limite de slots sem partes orfas.")
    p_opt.add_argument("dir", help="Pasta de origem com .zcd")
    p_opt.add_argument("--out", help="Pasta destino (copia selecionados). Sem --out, move excedentes para _disabled_overflow.")
    p_opt.add_argument("--limit", type=int, default=1024, help="Limite de slots .zcd (padrao: 1024)")
    p_opt.add_argument("--strategy", choices=["max-emotes", "balanced", "categories", "alpha"], default="max-emotes")
    p_opt.add_argument("--categories", default="dancas,poses,trends,emotes", help="Ordem de categorias quando --strategy=categories")
    p_opt.add_argument("--no-recursive", action="store_true")
    p_opt.add_argument("--dry-run", action="store_true", help="Apenas simula sem copiar/mover arquivos")
    p_opt.set_defaults(func=cmd_optimize)

    p_res = sub.add_parser("restore", help="Restaura arquivos movidos para _disabled_overflow.")
    p_res.add_argument("dir", help="Pasta onde foi rodado optimize in-place")
    p_res.set_defaults(func=cmd_restore)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
