# Digimon Evolution Explorer 🦖

A comprehensive CLI reference tool for Digimon — fetches the official [digimon-api.com](https://digimon-api.vercel.app) catalog (209 Digimon), groups by evolution level, provides search & filtering, and includes a curated evolution tree for 66 classic Digimon from Adventure 01/02/Tamers/Frontier.

## Features

- **209 Digimon** — full catalog from the Digimon API, cached locally (6-hour TTL)
- **8 evolution levels** — Fresh → In Training → Rookie → Champion → Ultimate → Mega → Armor → Hybrid
- **66 curated evolution lines** — Adventure 01, Adventure 02, Tamers, and Frontier
- **CLI-powered** — works in any terminal, no browser needed
- **Color-coded output** — each evolution level has its own color
- **Pure Python stdlib** — zero dependencies, runs with just `python3`
- **JSON export** — structured data for downstream tools

## Usage

```bash
# Full interactive report
python3 digimon-evolution-explorer.py

# Search by name
python3 digimon-evolution-explorer.py --search WarGreymon

# Filter by evolution level
python3 digimon-evolution-explorer.py --level Mega

# Show evolution chain
python3 digimon-evolution-explorer.py --evolve Agumon

# Level distribution stats only
python3 digimon-evolution-explorer.py --stats

# Export full database as JSON
python3 digimon-evolution-explorer.py --json
```

## Sample Output

```
╔════════════════════════════════════════════════════════╗
║  🦖  Digimon Evolution Explorer
║  Generated: Jun 30, 2026 — 06:08 WIB
║  Source: cached
╚════════════════════════════════════════════════════════╝

─── DIGIMON DATABASE (209 total across 8 levels) ───

  📊 Level Distribution:
    🥚 Fresh           │████ 9
    🐣 In Training     │████ 9
    ⭐ Rookie          │█████████████ 31
    ⚡ Champion        │██████████████████████████████ 67
    🔥 Ultimate        │████████████████████ 46
    💫 Mega            │██████████████ 32
    🛡️ Armor           │█████ 12
    🌀 Hybrid          │█ 1

─── CURATED EVOLUTION CHART (66 Digimon) ───

  Agumon (Rookie) → Greymon (Champion) → MetalGreymon (Ultimate) → WarGreymon (Mega)
  Gabumon (Rookie) → Garurumon (Champion) → WereGarurumon (Ultimate) → MetalGarurumon (Mega)
  Patamon (Rookie) → Angemon (Champion) → MagnaAngemon (Ultimate) → Seraphimon (Mega)
  Gatomon (Champion) → Angewomon (Ultimate) → Magnadramon (Mega)
  ...
```

## Evolution Lines Included

| Season | Partner | Chain |
|--------|---------|-------|
| Adventure 01 | Agumon | Agumon → Greymon → MetalGreymon → WarGreymon |
| Adventure 01 | Gabumon | Gabumon → Garurumon → WereGarurumon → MetalGarurumon |
| Adventure 01 | Biyomon | Biyomon → Birdramon → Garudamon → Phoenixmon |
| Adventure 01 | Tentomon | Tentomon → Kabuterimon → MegaKabuterimon → HerculesKabuterimon |
| Adventure 01 | Palmon | Palmon → Togemon → Lillymon → Rosemon |
| Adventure 01 | Gomamon | Gomamon → Ikkakumon → Zudomon → Vikemon |
| Adventure 01 | Patamon | Patamon → Angemon → MagnaAngemon → Seraphimon |
| Adventure 01 | Gatomon | Gatomon → Angewomon → Magnadramon |
| Adventure 02 | Veemon | Veemon → ExVeemon → Paildramon → Imperialdramon |
| Adventure 02 | Hawkmon | Hawkmon → Aquilamon → Silphymon → Valkyrimon |
| Adventure 02 | Armadillomon | Armadillomon → Ankylomon → Shakkoumon → Vikemon |
| Tamers | Guilmon | Guilmon → Growlmon → WarGrowlmon → Gallantmon |
| Tamers | Renamon | Renamon → Kyubimon → Taomon → Sakuyamon |
| Tamers | Terriermon | Terriermon → Gargomon → Rapidmon → MegaGargomon |
| Frontier | Agunimon | Agunimon → Vritramon → Ardhamon → KaiserGreymon |
| Frontier | Lobomon | Lobomon → KendoGarurumon → BeoWolfmon → Magnagarurumon |

## Data Source

- [Digimon API](https://digimon-api.vercel.app) — free, public, no authentication required

## Requirements

- Python 3.8+
- No external packages needed (stdlib only)
- Internet connection for first run (data is cached for 6 hours)

## License

MIT
