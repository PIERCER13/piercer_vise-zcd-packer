<div align="center">

# Piercer VISE ZCD Packer & Unlocker (v2.0.0)

**Destrava o limite de 1.024 animações `.zcd` no VISE (GTA VI 1.0.2.1) e libera até ~21.592 arquivos `.zcd` direto no jogo!**

`Python 3` · `GTA VI 1.0.2.1` · `VISE 0.9.x` · `VODKA`

[Read in English](README.md) · [Discord Framezero](https://discord.gg/framezerodevelopment)

</div>

---

## Como o limite de 1.024 realmente funciona (e como destravamos)

Analisando o código-fonte do **`vise-vfs`**:
- O **ClipStore do GTA VI** tem cerca de **21.592 slots `.zcd` livres** (`zcd=21592/85000 free`).
- O **`vise-vfs`** escaneia e registra até **65.536 arquivos** em `mods/stream/addon/` (`stream_index.hpp`).
- O **único** gargalo que cortava tudo em **1.024** é o catálogo JSON de `vise.anim.list_custom()` (`anim_stream_catalog.hpp`: `kMaxCatalogEntries = 1024`, `kMaxCatalogJsonBytes = 256 KiB`).

O **`piercer_vise-zcd-packer` v2.0.0** resolve isso na raiz:
1. Lê **todos** os arquivos `.zcd` da sua pasta `mods/stream/addon/` (2.600+, 5.000+, até ~21.592).
2. Extrai o nome real de cada clipe diretamente do binário `RSC8` (`pack:/<clip>.clip`), agrupa partes `__1ofN..__NofN` e ignora partes órfãs quebradas.
3. Gera automaticamente módulos Luau compactos (`scripts/lib/piercer_zcd_catalog.luau` + shards `<185 KB`) para qualquer menu Luau (como o **Framezero Emotes**) tocar **100% dos seus `.zcd`** via `vise.anim.request_dict()` + `vise.anim.play()` sem depender do teto de 1.024 de `list_custom()`!

---

## Como usar (1 clique)

1. Coloque todos os seus `.zcd` dentro de `<runner>\mods\stream\addon\`.
2. Dê dois cliques em **`piercer_zcd_manager.bat`**.
3. Escolha **`[1] DESTRAVAR LIMITE 1.024`** e cole o caminho do seu runner (`vodka-win64`).
4. Abra o jogo — todos os emotes aparecem e tocam normalmente!

### Via terminal (CLI)
```bash
# Destravar o limite de 1.024 no seu runner VISE / VODKA
py piercer_zcd_packer.py unlock "C:\...\vodka-win64"

# Auditar todos os .zcd, categorias e partes órfãs
py piercer_zcd_packer.py audit "C:\...\vodka-win64"

# Isolar partes órfãs (__1ofN incompletos) sem apagar nada
py piercer_zcd_packer.py clean-orphans "C:\...\vodka-win64"
```

---

## Comunidade e suporte

- **Discord:** [discord.gg/framezerodevelopment](https://discord.gg/framezerodevelopment)
- **Loja:** [framezero.store](https://framezero.store/)
- **Biblioteca GTA VI:** [framezero.store/pt-BR/biblioteca/gta-vi](https://framezero.store/pt-BR/biblioteca/gta-vi)
