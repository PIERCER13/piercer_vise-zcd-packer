<div align="center">

# Piercer VISE ZCD Packer & Slot Manager

**Auditor e otimizador de slots `.zcd` para VISE e servidores Multiplayer de GTA VI.**

`Python 3` · `GTA VI 1.0.2.1` · `VISE` · `VI:MP / FasterMP / SixM`

[Read in English](README.md) · [Discord Framezero](https://discord.gg/framezerodevelopment)

</div>

---

Se você já jogou um pacote grande de animações `.zcd` em `mods/stream/addon/` no **VISE** (ou em um servidor multiplayer de GTA VI), provavelmente percebeu que **metade dos emotes simplesmente sumiu** — e alguns ficam travados como `PARCIAL` sem tocar.

Isso acontece por dois motivos técnicos reais do motor RAGE / `vise-vfs`:
1. **Limite de 1.024 add-ons `.zcd` registrados por sessão** — tudo que passa do 1.024º arquivo em ordem alfabética é ignorado silenciosamente.
2. **Teto de `0xFFF0` (~64 KB) por `.zcd` de 1 página** — danças longas são fatiadas em `__1of2`, `__2of2`, `__1of4`. Se o corte de 1.024 cair no meio de uma dança, ela vira uma parte órfã quebrada.

Essa ferramenta resolve isso sem apagar nenhum arquivo seu.

---

## O que ela faz

- **Auditoria completa (`audit`)**: mostra exatamente quantos slots `.zcd` estão ocupados (`X / 1.024`), lista partes órfãs (`__1ofN` incompletos), conta emotes por categoria e simula quantos emotes a mais você ganha otimizando.
- **Otimização inteligente (`optimize`)**:
  - `max-emotes`: prioriza emotes de 1 parte e depois 2 partes, **quase dobrando** a quantidade de emotes completos que cabem nos mesmos 1.024 slots — com **zero partes órfãs**.
  - `categories`: garante que suas categorias favoritas (`dancas,poses,trends,emotes`) sempre entrem primeiro.
  - `balanced`: distribui os 1.024 slots de forma proporcional entre todas as categorias.
- **100% reversível (`restore`)**: os `.zcd` excedentes nunca são deletados — vão para `_disabled_overflow/` e voltam com 1 clique.
- **Compatível com VISE e GTA VI MP**: use `--limit` para ajustar o teto do seu runner ou servidor.

---

## Como usar

### Jeito rápido (1 clique no Windows)
Dê dois cliques em **`piercer_zcd_manager.bat`**, escolha a opção (`1` Auditar, `2` Otimizar máximo de emotes, `3` Por categorias, `4` Balanceado, `5` Restaurar) e cole o caminho da sua pasta `mods\stream\addon` (ou pasta de stream do servidor).

### Via terminal (CLI)
```bash
# Auditar sua pasta de animações
py piercer_zcd_packer.py audit "C:\...\vodka-win64\mods\stream\addon"

# Otimizar in-place (move excedentes para _disabled_overflow)
py piercer_zcd_packer.py optimize "C:\...\vodka-win64\mods\stream\addon" --strategy max-emotes --limit 1024

# Exportar um pack otimizado para outra pasta sem mexer na original
py piercer_zcd_packer.py optimize ".\assets\biblioteca" --out ".\pack_1024" --strategy categories --categories dancas,poses,trends

# Restaurar todos os arquivos movidos
py piercer_zcd_packer.py restore "C:\...\vodka-win64\mods\stream\addon"
```

---

## Comunidade e suporte

Precisa de ajuda com animações `.zcd`, VISE ou servidores de GTA VI? Cola lá no nosso Discord!

- **Discord:** [discord.gg/framezerodevelopment](https://discord.gg/framezerodevelopment)
- **Loja:** [framezero.store](https://framezero.store/)
- **Biblioteca GTA VI:** [framezero.store/pt-BR/biblioteca/gta-vi](https://framezero.store/pt-BR/biblioteca/gta-vi)
