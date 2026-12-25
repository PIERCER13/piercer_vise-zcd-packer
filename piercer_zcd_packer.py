#!/usr/bin/env python3
"""Piercer VISE ZCD Packer & Unlocker (GTA VI 1.0.2.1 / VISE).

REMOVE O LIMITE DE 1.024 ANIMACOES DO vise.anim.list_custom() NO VISE!
O GTA VI (ClipStore) possui ~21.592 slots livres de .zcd e o vise-vfs registra
ate 65.536 arquivos — o unico gargalo de 1.024 esta no catalogo JSON de
`vise.anim.list_custom()` (kMaxCatalogEntries = 1024 / 256 KiB).

O comando `unlock` le TODOS os .zcd da pasta `mods/stream/addon/` (2.600+, 5.000+,
ate 21.000+), extrai o nome real de cada clipe direto do binario RSC8 e gera
modulos Luau compactos (`scripts/lib/piercer_zcd_catalog.luau` + shards <185 KB)
para qualquer menu Luau tocar TODOS os emotes via `vise.anim.play()` sem limite!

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
CLIP_RE = re.compile(rb"pack:/([A-Za-z0-9_\-\.\s]+)\.clip")
MAX_SHARD_BYTES = 180_000  # abaixo do teto de 262.144 bytes do VISE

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


def lua_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", "") + '"'


def extract_clips_from_zcd(path: pathlib.Path) -> list[str]:
    """Extrai nomes de clipes embutidos no binario RSC8 (.zcd)."""
    try:
        data = path.read_bytes()
    except OSError:
        return []
    if len(data) < 16 or data[:4] != b"RSC8":
        return []
    found = []
    seen = set()
    for m in CLIP_RE.finditer(data):
        name = m.group(1).decode("utf-8", errors="ignore").strip()
        if name and name not in seen:
            seen.add(name)
            found.append(name)
    if not found:
        stem = PART_RE.sub(r"\1", path.stem)
        stem = re.sub(r"^(framezero_[ls]_|fz_[ls]_)", "", stem, flags=re.I)
        found.append(stem or path.stem)
    return found


def scan_zcds(root: pathlib.Path, recursive: bool = True):
    files = sorted(root.rglob("*.zcd") if recursive else root.glob("*.zcd"))
    groups: dict[str, dict] = {}
    for f in files:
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


def cmd_unlock(args):
    """Destrava o limite de 1.024 animacoes gerando catalogo Luau direto de todos os .zcd."""
    addon_dir = pathlib.Path(args.dir)
    if (addon_dir / "mods" / "stream" / "addon").is_dir():
        runner_dir = addon_dir
        addon_dir = runner_dir / "mods" / "stream" / "addon"
        out_lib = pathlib.Path(args.out_lib) if args.out_lib else (runner_dir / "scripts" / "lib")
    else:
        if not args.out_lib:
            # Tenta detectar runner a partir de .../mods/stream/addon
            cand = addon_dir.parent.parent.parent / "scripts" / "lib"
            out_lib = cand if cand.parent.is_dir() else (addon_dir / "_piercer_catalog_out")
        else:
            out_lib = pathlib.Path(args.out_lib)

    if not addon_dir.exists():
        print(f"[ERRO] Pasta de .zcd nao encontrada: {addon_dir}", file=sys.stderr)
        return 1

    complete, orphans = scan_zcds(addon_dir, recursive=True)
    total_zcd = sum(g["slots"] for g in complete)
    print(f"[INFO] Lendo {total_zcd} arquivos .zcd ({len(complete)} emotes completos, {len(orphans)} orfaos)...")

    # Cada entrada compacta: { dictBase, clipName, totalParts, isLoop(1/0) }
    rows = []
    for g in complete:
        clips = extract_clips_from_zcd(g["files"][0])
        for clip_name in clips:
            rows.append((g["base"], clip_name, g["slots"], 1 if g["loop"] else 0))

    out_lib.mkdir(parents=True, exist_ok=True)
    for old in out_lib.glob("piercer_zcd_part_*.luau"):
        old.unlink()

    shards = []
    buf = []
    size = 80
    shard_idx = 1

    def flush():
        nonlocal shard_idx, buf, size
        if not buf:
            return
        mod = f"piercer_zcd_part_{shard_idx:02d}"
        text = f"-- Piercer VISE ZCD Unlocker shard #{shard_idx}\nreturn {{\n" + "\n".join(buf) + "\n}\n"
        (out_lib / f"{mod}.luau").write_text(text, encoding="utf-8")
        shards.append((mod, len(buf), len(text.encode("utf-8"))))
        shard_idx += 1
        buf = []
        size = 80

    for base, clip_name, total_parts, is_loop in rows:
        line = f"    {{{lua_str(base)},{lua_str(clip_name)},{total_parts},{is_loop}}},"
        b = len(line.encode("utf-8")) + 1
        if buf and size + b > MAX_SHARD_BYTES:
            flush()
        buf.append(line)
        size += b
    flush()

    mod_list = ", ".join(lua_str(m) for m, _, _ in shards)
    cat_lua = (
        f"-- Piercer VISE ZCD Unlocker — Catalogo ilimitado ({len(rows)} emotes / {total_zcd} .zcd)\n"
        f"-- Bypassa o limite de 1.024 entradas de vise.anim.list_custom() no VISE 0.9.x.\n"
        f"-- Discord: https://discord.gg/framezerodevelopment | https://framezero.store\n"
        f"return {{\n"
        f"    version = 1,\n"
        f"    total_emotes = {len(rows)},\n"
        f"    total_zcd = {total_zcd},\n"
        f"    shards = {{ {mod_list} }},\n"
        f"}}\n"
    )
    (out_lib / "piercer_zcd_catalog.luau").write_text(cat_lua, encoding="utf-8")

    print("============================================================")
    print("  [OK] LIMITE DE 1.024 DESTRAVADO COM SUCESSO!")
    print("============================================================")
    print(f"  Emotes indexados : {len(rows)} (antes limitado a ~394 em 1.024 slots)")
    print(f"  Arquivos .zcd    : {total_zcd} / ~21.592 livres no ClipStore do GTA VI")
    print(f"  Shards gerados   : {len(shards)} (todos < 185 KB, abaixo do teto de 256 KiB)")
    print(f"  Saida            : {out_lib}\\piercer_zcd_catalog.luau")
    if orphans:
        print(f"  [AVISO] {len(orphans)} emotes com partes orfas ignorados (rode 'audit' para ver).")
    print("============================================================")
    return 0


def cmd_audit(args):
    root = pathlib.Path(args.dir)
    if (root / "mods" / "stream" / "addon").is_dir():
        root = root / "mods" / "stream" / "addon"
    if not root.exists():
        print(f"[ERRO] Pasta nao encontrada: {root}", file=sys.stderr)
        return 1
    complete, orphans = scan_zcds(root, recursive=not args.no_recursive)
    total_slots = sum(g["slots"] for g in complete) + sum(g["slots"] for g in orphans)

    by_cat = defaultdict(lambda: [0, 0])
    for g in complete:
        by_cat[g["category"]][0] += 1
        by_cat[g["category"]][1] += g["slots"]

    if args.json:
        print(json.dumps({
            "dir": str(root),
            "total_zcd_files": total_slots,
            "complete_emotes": len(complete),
            "orphan_emotes": len(orphans),
            "clipstore_free_est": 21592,
            "categories": {k: {"emotes": v[0], "zcd_slots": v[1]} for k, v in sorted(by_cat.items())},
        }, indent=2, ensure_ascii=False))
        return 0

    print("============================================================")
    print("  Piercer VISE ZCD Packer & Unlocker - Auditoria")
    print("============================================================")
    print(f"Pasta analisada        : {root}")
    print(f"Arquivos .zcd achados  : {total_slots} (ClipStore GTA VI suporta ~21.592 livres)")
    print(f"Emotes completos       : {len(complete)}")
    print(f"Partes orfas (quebr.)  : {len(orphans)}")
    if total_slots > 1024:
        print("------------------------------------------------------------")
        print(f"[DICA] Voce tem {total_slots} .zcd (acima dos 1.024 de vise.anim.list_custom()).")
        print("       Rode a opcao [1] DESTRAVAR LIMITE para liberar TODOS os emotes no jogo!")
    print("------------------------------------------------------------")
    for cat, (em, sl) in sorted(by_cat.items(), key=lambda x: -x[1][0]):
        print(f"  - {cat:<10} : {em:>4} emotes  ({sl:>4} .zcd)")
    print("============================================================")
    return 0


def cmd_clean_orphans(args):
    root = pathlib.Path(args.dir)
    if (root / "mods" / "stream" / "addon").is_dir():
        root = root / "mods" / "stream" / "addon"
    if not root.exists():
        print(f"[ERRO] Pasta nao encontrada: {root}", file=sys.stderr)
        return 1
    _, orphans = scan_zcds(root, recursive=True)
    if not orphans:
        print("[OK] Nenhuma parte orfa encontrada!")
        return 0
    over_dir = root / "_disabled_overflow"
    over_dir.mkdir(parents=True, exist_ok=True)
    moved = 0
    for g in orphans:
        for f in g["files"]:
            shutil.move(str(f), str(over_dir / f.name))
            moved += 1
    print(f"[OK] Movidos {moved} arquivos de {len(orphans)} emotes incompletos para {over_dir}")
    return 0


def cmd_restore(args):
    root = pathlib.Path(args.dir)
    if (root / "mods" / "stream" / "addon").is_dir():
        root = root / "mods" / "stream" / "addon"
    over_dir = root / "_disabled_overflow"
    if not over_dir.exists():
        print("[INFO] Nada para restaurar.")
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
        description="Destrava o limite de 1.024 animacoes no VISE e audita pacotes .zcd do GTA VI.",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    p_unl = sub.add_parser("unlock", help="Destrava o limite de 1.024 emotes gerando catalogo Luau ilimitado.")
    p_unl.add_argument("dir", help="Pasta do runner VODKA/VISE ou pasta mods/stream/addon")
    p_unl.add_argument("--out-lib", help="Pasta scripts/lib destino (detectada automaticamente se omitida)")
    p_unl.set_defaults(func=cmd_unlock)

    p_aud = sub.add_parser("audit", help="Audita todos os .zcd, categorias e partes orfas.")
    p_aud.add_argument("dir", help="Pasta do runner ou mods/stream/addon")
    p_aud.add_argument("--no-recursive", action="store_true")
    p_aud.add_argument("--json", action="store_true")
    p_aud.set_defaults(func=cmd_audit)

    p_cln = sub.add_parser("clean-orphans", help="Move partes orfas (__1ofN quebrados) para _disabled_overflow.")
    p_cln.add_argument("dir", help="Pasta do runner ou mods/stream/addon")
    p_cln.set_defaults(func=cmd_clean_orphans)

    p_res = sub.add_parser("restore", help="Restaura arquivos movidos para _disabled_overflow.")
    p_res.add_argument("dir", help="Pasta do runner ou mods/stream/addon")
    p_res.set_defaults(func=cmd_restore)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
