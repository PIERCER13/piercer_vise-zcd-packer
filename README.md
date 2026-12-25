<div align="center">

# Piercer VISE ZCD Packer & Slot Manager

**Audit and optimize `.zcd` animation libraries for VISE and GTA VI Multiplayer servers.**

`Python 3` · `GTA VI 1.0.2.1` · `VISE` · `VI:MP / FasterMP / SixM`

[Ler em Português](README.pt-BR.md) · [Framezero Discord](https://discord.gg/framezerodevelopment)

</div>

---

If you drop a large custom `.zcd` animation pack into `mods/stream/addon/` on **VISE** (or a GTA VI multiplayer server), half your emotes silently disappear and some end up stuck as broken partial animations.

This happens because of two real engine / VFS limits:
1. **1,024 add-on `.zcd` slot cap per session** — anything past the 1,024th file in alphabetical order is silently skipped.
2. **`0xFFF0` (~64 KB) single-page RSC8 limit** — long dances split into `__1of2`, `__2of2`, `__1of4`. When the 1,024 cut lands mid-dance, it leaves broken orphan parts behind.

This tool solves both without deleting a single file.

---

## Features

- **Full Audit (`audit`)**: counts exact `.zcd` slot usage (`X / 1024`), detects incomplete/orphan `__1ofN` sets, breaks down counts by category, and previews how many extra working emotes you gain after optimizing.
- **Smart Optimization (`optimize`)**:
  - `max-emotes`: packs 1-part emotes first, then 2-part, nearly **doubling** how many complete emotes fit in 1,024 slots with **zero orphan parts**.
  - `categories`: prioritizes your chosen categories (`dancas,poses,trends,emotes`).
  - `balanced`: round-robin distribution across every category.
- **100% Reversible (`restore`)**: overflow `.zcd` files are safely moved to `_disabled_overflow/` and can be restored in one click.
- **VISE & GTA VI MP ready**: pass `--limit` to match any runner or server streaming cap.

---

## Usage

### 1-Click Menu (Windows)
Double-click **`piercer_zcd_manager.bat`**, pick an option (`1` Audit, `2` Max Emotes, `3` By Categories, `4` Balanced, `5` Restore), and paste your `mods\stream\addon` (or server stream) path.

### CLI
```bash
py piercer_zcd_packer.py audit "C:\...\vodka-win64\mods\stream\addon"
py piercer_zcd_packer.py optimize "C:\...\vodka-win64\mods\stream\addon" --strategy max-emotes --limit 1024
py piercer_zcd_packer.py restore "C:\...\vodka-win64\mods\stream\addon"
```

---

## Community & Support

Need help with `.zcd` animations, VISE, or GTA VI servers? Join our Discord:

- **Discord:** [discord.gg/framezerodevelopment](https://discord.gg/framezerodevelopment)
- **Store:** [framezero.store](https://framezero.store/)
- **GTA VI Library:** [framezero.store/pt-BR/biblioteca/gta-vi](https://framezero.store/pt-BR/biblioteca/gta-vi)
