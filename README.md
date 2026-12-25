<div align="center">

# Piercer VISE ZCD Packer & Unlocker (v2.0.0)

**Breaks the 1,024 `.zcd` animation listing limit in VISE (GTA VI 1.0.2.1), unlocking up to ~21,592 custom `.zcd` files in-game!**

`Python 3` · `GTA VI 1.0.2.1` · `VISE 0.9.x` · `VODKA`

[Ler em Português](README.pt-BR.md) · [Framezero Discord](https://discord.gg/framezerodevelopment)

</div>

---

## Why the 1,024 cap happens (and how v2.0.0 unlocks it)

From `vise-vfs` source analysis:
- **GTA VI's ClipStore** has **~21,592 free `.zcd` slots** (`zcd=21592/85000 free`).
- **`vise-vfs`** scans and registers up to **65,536 files** in `mods/stream/addon/`.
- The **only** 1,024 bottleneck is the JSON catalog returned by `vise.anim.list_custom()` (`kMaxCatalogEntries = 1024`, `kMaxCatalogJsonBytes = 256 KiB`).

**`piercer_vise-zcd-packer` v2.0.0** bypasses that cap cleanly:
1. Scans every `.zcd` in `mods/stream/addon/` (2,600+, 5,000+, up to ~21,592).
2. Reads each embedded clip name directly from the `RSC8` binary (`pack:/<clip>.clip`), groups `__1ofN..__NofN` parts, and skips broken orphans.
3. Generates auto-sharded Luau catalog modules (`scripts/lib/piercer_zcd_catalog.luau`, each `<185 KB`) so any Luau menu (including **Framezero Emotes**) plays **every single `.zcd`** via `vise.anim.request_dict()` + `vise.anim.play()` with zero 1,024 cap!

---

## Usage

1. Place all your `.zcd` files in `<runner>\mods\stream\addon\`.
2. Double-click **`piercer_zcd_manager.bat`**.
3. Pick **`[1] DESTRAVAR LIMITE 1.024`** and paste your runner folder path.

```bash
py piercer_zcd_packer.py unlock "C:\...\vodka-win64"
py piercer_zcd_packer.py audit "C:\...\vodka-win64"
py piercer_zcd_packer.py clean-orphans "C:\...\vodka-win64"
```

---

- **Discord:** [discord.gg/framezerodevelopment](https://discord.gg/framezerodevelopment)
- **Store:** [framezero.store](https://framezero.store/)
- **GTA VI Library:** [framezero.store/pt-BR/biblioteca/gta-vi](https://framezero.store/pt-BR/biblioteca/gta-vi)
