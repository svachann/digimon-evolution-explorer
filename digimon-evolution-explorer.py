#!/usr/bin/env python3
"""
Daily Build — Day 6 (June 30, 2026)
Category: Digimon
Title: Digimon Evolution Explorer

What it is:
  A comprehensive CLI reference tool for Digimon — fetches the official
  digimon-api.com catalog (200+ Digimon), groups by evolution level,
  provides search & filtering, and includes a curated evolution tree
  for 50+ classic Digimon from Adventure 01/02/Tamers/Frontier.

How to use:
  python3 digimon-evolution-explorer.py           — full interactive report
  python3 digimon-evolution-explorer.py --search Agumon  — find a Digimon
  python3 digimon-evolution-explorer.py --level Mega      — filter by level
  python3 digimon-evolution-explorer.py --evolve Greymon  — show evolution chain
  python3 digimon-evolution-explorer.py --stats           — just the stats
  python3 digimon-evolution-explorer.py --json            — export JSON to stdout

Data source: https://digimon-api.vercel.app (free, public, no auth)

Evolution lines are curated from official Digimon Reference materials
for the Adventure series main cast + iconic fan favorites.
"""

import json
import sys
import os
import urllib.request
import urllib.error
import datetime
from collections import defaultdict

# ── Paths ──────────────────────────────────────────────────────────────────
DATA_DIR = os.path.expanduser("~/.hermes/data")
STATE_FILE = os.path.join(DATA_DIR, "digimon-cache.json")
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

API_BASE = "https://digimon-api.vercel.app/api/digimon"

# ── Evolution Level Order ──────────────────────────────────────────────────
LEVEL_ORDER = [
    "Fresh", "In Training", "Rookie", "Champion",
    "Ultimate", "Mega", "Armor", "Hybrid"
]

LEVEL_COLORS = {
    "Fresh":         "\033[90m",   # grey
    "In Training":   "\033[36m",   # cyan
    "Rookie":        "\033[32m",   # green
    "Champion":      "\033[33m",   # yellow
    "Ultimate":      "\033[35m",   # magenta
    "Mega":          "\033[31m",   # red
    "Armor":         "\033[34m",   # blue
    "Hybrid":        "\033[93m",   # bright yellow
}
RESET = "\033[0m"

LEVEL_EMOJI = {
    "Fresh":         "🥚",
    "In Training":   "🐣",
    "Rookie":        "⭐",
    "Champion":      "⚡",
    "Ultimate":      "🔥",
    "Mega":          "💫",
    "Armor":         "🛡️",
    "Hybrid":        "🌀",
}

# ── Curated Evolution Tree ─────────────────────────────────────────────────
# Maps each Digimon to a dict of possible evolutions
# Based on official evolution charts from Adventure 01/02, Tamers, Frontier
EVOLUTION_TREE = {
    # ── Adventure 01 ──
    "Agumon":     {"prev": "Koromon",    "next": ["Greymon"]},
    "Greymon":    {"prev": "Agumon",     "next": ["MetalGreymon"]},
    "MetalGreymon": {"prev": "Greymon",  "next": ["WarGreymon"]},
    "WarGreymon": {"prev": "MetalGreymon", "next": []},

    "Gabumon":    {"prev": "Tsunomon",    "next": ["Garurumon"]},
    "Garurumon":  {"prev": "Gabumon",     "next": ["WereGarurumon"]},
    "WereGarurumon": {"prev": "Garurumon", "next": ["MetalGarurumon"]},
    "MetalGarurumon": {"prev": "WereGarurumon", "next": []},

    "Biyomon":    {"prev": "Yokomon",     "next": ["Birdramon"]},
    "Birdramon":  {"prev": "Biyomon",     "next": ["Garudamon"]},
    "Garudamon":  {"prev": "Birdramon",   "next": ["Phoenixmon"]},
    "Phoenixmon": {"prev": "Garudamon",   "next": []},

    "Tentomon":   {"prev": "Motimon",     "next": ["Kabuterimon"]},
    "Kabuterimon": {"prev": "Tentomon",   "next": ["MegaKabuterimon"]},
    "MegaKabuterimon": {"prev": "Kabuterimon", "next": ["HerculesKabuterimon"]},
    "HerculesKabuterimon": {"prev": "MegaKabuterimon", "next": []},

    "Palmon":     {"prev": "Tanemon",     "next": ["Togemon"]},
    "Togemon":    {"prev": "Palmon",      "next": ["Lillymon"]},
    "Lillymon":   {"prev": "Togemon",     "next": ["Rosemon"]},
    "Rosemon":    {"prev": "Lillymon",    "next": []},

    "Gomamon":    {"prev": "Bukamon",     "next": ["Ikkakumon"]},
    "Ikkakumon":  {"prev": "Gomamon",     "next": ["Zudomon"]},
    "Zudomon":    {"prev": "Ikkakumon",   "next": ["Vikemon"]},
    "Vikemon":    {"prev": "Zudomon",     "next": []},

    "Patamon":    {"prev": "Tokomon",     "next": ["Angemon"]},
    "Angemon":    {"prev": "Patamon",     "next": ["MagnaAngemon"]},
    "MagnaAngemon": {"prev": "Angemon",   "next": ["Seraphimon"]},
    "Seraphimon": {"prev": "MagnaAngemon", "next": []},

    "Gatomon":    {"prev": "Salamon",     "next": ["Angewomon"]},
    "Angewomon":  {"prev": "Gatomon",     "next": ["Magnadramon"]},
    "Magnadramon": {"prev": "Angewomon",  "next": []},

    # ── Adventure 02 partners ──
    "Veemon":     {"prev": "DemiVeemon",  "next": ["ExVeemon"]},
    "ExVeemon":   {"prev": "Veemon",      "next": ["Paildramon"]},
    "Paildramon": {"prev": "ExVeemon",    "next": ["Imperialdramon"]},
    "Imperialdramon": {"prev": "Paildramon", "next": ["Imperialdramon: Fighter Mode"]},

    "Hawkmon":    {"prev": "Poromon",     "next": ["Aquilamon"]},
    "Aquilamon":  {"prev": "Hawkmon",     "next": ["Silphymon"]},
    "Silphymon":  {"prev": "Aquilamon",   "next": ["Valkyrimon"]},

    "Armadillomon": {"prev": "Upamon",    "next": ["Ankylomon"]},
    "Ankylomon":  {"prev": "Armadillomon", "next": ["Shakkoumon"]},
    "Shakkoumon": {"prev": "Ankylomon",   "next": ["Vikemon"]},

    "Wormmon":    {"prev": "Leafmon",     "next": ["Stingmon"]},
    "Stingmon":   {"prev": "Wormmon",     "next": ["Paildramon"]},

    # ── Tamers ──
    "Guilmon":    {"prev": "Gigimon",     "next": ["Growlmon"]},
    "Growlmon":   {"prev": "Guilmon",     "next": ["WarGrowlmon"]},
    "WarGrowlmon": {"prev": "Growlmon",   "next": ["Gallantmon"]},
    "Gallantmon": {"prev": "WarGrowlmon", "next": []},

    "Renamon":    {"prev": "Viximon",     "next": ["Kyubimon"]},
    "Kyubimon":   {"prev": "Renamon",     "next": ["Taomon"]},
    "Taomon":     {"prev": "Kyubimon",    "next": ["Sakuyamon"]},
    "Sakuyamon":  {"prev": "Taomon",      "next": []},

    "Terriermon": {"prev": "Gummymon",    "next": ["Gargomon"]},
    "Gargomon":   {"prev": "Terriermon",  "next": ["Rapidmon"]},
    "Rapidmon":   {"prev": "Gargomon",    "next": ["MegaGargomon"]},
    "MegaGargomon": {"prev": "Rapidmon",  "next": []},

    # ── Frontier Legendary Warriors ──
    "Agunimon":   {"prev": [],            "next": ["Vritramon"]},
    "Vritramon":  {"prev": "Agunimon",    "next": ["Ardhamon"]},
    "Ardhamon":   {"prev": "Vritramon",   "next": ["KaiserGreymon"]},
    "KaiserGreymon": {"prev": "Ardhamon", "next": []},

    "Kazemon":    {"prev": [],            "next": ["Zephyrmon"]},
    "Zephyrmon":  {"prev": "Kazemon",     "next": ["JetSilphymon"]},
    "JetSilphymon": {"prev": "Zephyrmon", "next": []},

    "Lobomon":    {"prev": [],            "next": ["KendoGarurumon"]},
    "KendoGarurumon": {"prev": "Lobomon", "next": ["BeoWolfmon"]},
    "BeoWolfmon": {"prev": "KendoGarurumon", "next": ["Magnagarurumon"]},
    "Magnagarurumon": {"prev": "BeoWolfmon", "next": []},
}

# ── API Functions ──────────────────────────────────────────────────────────

def fetch_all_digimon():
    """Fetch all Digimon from the API. Caches to disk."""
    # Try cache first (fresh for 6 hours)
    cache_age = 6 * 3600  # 6 hours
    now = time_now()
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                cached = json.load(f)
            fetched_at = cached.get("fetched_at", 0)
            if now - fetched_at < cache_age:
                return cached["digimon"], "cached"
        except (json.JSONDecodeError, KeyError):
            pass

    req = urllib.request.Request(
        API_BASE,
        headers={"User-Agent": "DigimonExplorer/1.0", "Accept": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f"⚠️  API error: {e}", file=sys.stderr)
        # Fall back to cache even if expired
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r") as f:
                cached = json.load(f)
            return cached.get("digimon", []), "stale-cache"
        return [], "error"

    # Cache
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump({"fetched_at": now, "digimon": data}, f, indent=2)

    return data, "fresh"


def search_by_name(digimon_list, name):
    """Case-insensitive partial match by name."""
    name_lower = name.lower()
    results = [d for d in digimon_list if name_lower in d["name"].lower()]
    return results


def get_by_level(digimon_list, level):
    """Filter by evolution level."""
    level_lower = level.lower()
    results = [d for d in digimon_list if d.get("level", "").lower() == level_lower]
    return results


def get_level_stats(digimon_list):
    """Count Digimon by level."""
    stats = defaultdict(int)
    for d in digimon_list:
        stats[d.get("level", "Unknown")] += 1
    return stats


def get_evolution_chain(name):
    """Get the full evolution chain for a Digimon."""
    name_title = name.title()
    chain = {"name": name_title, "prev": [], "next": []}

    if name_title in EVOLUTION_TREE:
        entry = EVOLUTION_TREE[name_title]
        chain["prev"] = entry.get("prev", [])
        chain["next"] = entry.get("next", [])

    # Build full up-chain
    full_prev = []
    current = name_title
    while current in EVOLUTION_TREE and EVOLUTION_TREE[current].get("prev"):
        pre = EVOLUTION_TREE[current]["prev"]
        if isinstance(pre, list) and pre:
            current = pre[0]
            full_prev.insert(0, current)
        elif isinstance(pre, str):
            current = pre
            full_prev.insert(0, current)

    # Build full down-chain
    full_next = []
    current = name_title
    while current in EVOLUTION_TREE and EVOLUTION_TREE[current].get("next"):
        nxt = EVOLUTION_TREE[current]["next"]
        if nxt:
            current = nxt[0]
            full_next.append(current)

    return {
        "name": name_title,
        "line": full_prev + [name_title] + full_next,
        "in_tree": name_title in EVOLUTION_TREE,
        "prev": EVOLUTION_TREE[name_title].get("prev", []) if name_title in EVOLUTION_TREE else [],
        "next": EVOLUTION_TREE[name_title].get("next", []) if name_title in EVOLUTION_TREE else [],
    }


# ── Helpers ────────────────────────────────────────────────────────────────

def time_now():
    return int(datetime.datetime.now().timestamp())


def level_sort_key(d):
    lvl = d.get("level", "Unknown")
    try:
        return LEVEL_ORDER.index(lvl)
    except ValueError:
        return 999


def level_color(lvl):
    return LEVEL_COLORS.get(lvl, "")


def level_emoji(lvl):
    return LEVEL_EMOJI.get(lvl, "❓")


# ── Report Generation ──────────────────────────────────────────────────────

def generate_report(digimon_list, source, args):
    now = datetime.datetime.now()
    lines = []
    W = 56

    lines.append("╔" + "═" * W + "╗")
    lines.append(f"║  🦖  Digimon Evolution Explorer")
    lines.append(f"║  Generated: {now.strftime('%b %d, %Y — %H:%M WIB')}")
    lines.append(f"║  Source: {source}")
    lines.append("╚" + "═" * W + "╝")
    lines.append("")

    # ── Mode: search ──
    if args.get("search"):
        name = args["search"]
        results = search_by_name(digimon_list, name)
        lines.append(f"─── SEARCH: \"{name}\" ({len(results)} results) ───")
        lines.append("")
        if not results:
            lines.append(f"  ❌ No Digimon found matching \"{name}\"")
            lines.append("")
        else:
            for d in sorted(results, key=level_sort_key):
                lvl = d.get("level", "?")
                color = level_color(lvl)
                emoji = level_emoji(lvl)
                chain = get_evolution_chain(d["name"])
                evo_info = ""
                if chain["in_tree"] and len(chain["line"]) > 1:
                    evo_info = f"  →  {' → '.join(chain['line'])}"
                elif chain["in_tree"] and chain["next"]:
                    evo_info = f"  →  {' → '.join(chain['line'])}"
                lines.append(f"  {emoji} {color}{d['name']:20s}{RESET}  {lvl}{evo_info}")
            lines.append("")
        return "\n".join(lines)

    # ── Mode: evolve ──
    if args.get("evolve"):
        name = args["evolve"]
        chain = get_evolution_chain(name)
        lines.append(f"─── EVOLUTION CHAIN: {name} ───")
        lines.append("")
        if not chain["in_tree"]:
            lines.append(f"  ⚠️  \"{name}\" is not in the curated evolution chart.")
            lines.append(f"  (We have {len(EVOLUTION_TREE)} Digimon in the chart —")
            lines.append(f"   more added each update!)")
            lines.append("")
            # Show what we know from API
            results = search_by_name(digimon_list, name)
            if results:
                d = results[0]
                lvl = d.get("level", "?")
                lines.append(f"  API data: {d['name']} — Level: {lvl}")
                lines.append("")
        elif len(chain["line"]) == 1:
            lines.append(f"  {level_emoji('Mega')}  {name}")
            lines.append(f"     No known evolution chain in our curated data.")
            lines.append("")
        else:
            for i, step in enumerate(chain["line"]):
                api_match = search_by_name(digimon_list, step)
                lvl = api_match[0].get("level", "?") if api_match else "?"
                emoji = level_emoji(lvl)
                color = level_color(lvl)
                arrow = "  →  " if i < len(chain["line"]) - 1 else ""
                lines.append(f"  {emoji} {color}{step}{RESET}  ({lvl}){arrow}")
                if i < len(chain["line"]) - 1:
                    lines.append("")
            lines.append("")
        return "\n".join(lines)

    # ── Mode: level filter ──
    if args.get("level"):
        level = args["level"]
        results = get_by_level(digimon_list, level)
        lines.append(f"─── LEVEL: {level} ({len(results)} Digimon) ───")
        lines.append("")
        for d in sorted(results, key=lambda x: x["name"]):
            emoji = level_emoji(level)
            color = level_color(level)
            chain = get_evolution_chain(d["name"])
            evo = ""
            if chain["in_tree"] and chain["next"]:
                evo = f"  →  {', '.join(chain['next'])}"
            lines.append(f"  {emoji} {color}{d['name']:20s}{RESET}{evo}")
        lines.append("")
        return "\n".join(lines)

    # ── Full Interactive Report ──
    stats = get_level_stats(digimon_list)
    total = len(digimon_list)
    evo_count = len(EVOLUTION_TREE)

    # Total count
    lines.append(f"─── DIGIMON DATABASE ({total} total across {len(stats)} levels) ───")
    lines.append("")

    # Level Distribution
    lines.append("  📊 Level Distribution:")
    for lvl in LEVEL_ORDER:
        count = stats.get(lvl, 0)
        if count > 0:
            emoji = level_emoji(lvl)
            bar_len = max(1, count * 30 // max(stats.values(), default=1))
            bar = "█" * bar_len
            color = level_color(lvl)
            lines.append(f"    {emoji} {color}{lvl:15s}{RESET} │{bar} {count}")
    lines.append("")

    # Show by level categories
    for lvl in LEVEL_ORDER:
        members = get_by_level(digimon_list, lvl)
        if not members:
            continue
        emoji = level_emoji(lvl)
        color = level_color(lvl)
        lines.append(f"  {emoji} {color}{lvl.upper()}{RESET}  ({len(members)} Digimon)")
        for d in sorted(members, key=lambda x: x["name"])[:8]:  # Show top 8 per level
            chain = get_evolution_chain(d["name"])
            suffix = ""
            if chain["in_tree"] and chain["next"]:
                suffix = f"  →  {', '.join(chain['next'])}"
            lines.append(f"     · {d['name']}{suffix}")
        if len(members) > 8:
            lines.append(f"     ··· and {len(members) - 8} more")
        lines.append("")

    # Evolution Chart highlights
    lines.append(f"─── CURATED EVOLUTION CHART ({evo_count} Digimon) ───")
    lines.append("")

    # Show some popular evolution lines
    popular_lines = [
        ["Agumon", "Greymon", "MetalGreymon", "WarGreymon"],
        ["Gabumon", "Garurumon", "WereGarurumon", "MetalGarurumon"],
        ["Patamon", "Angemon", "MagnaAngemon", "Seraphimon"],
        ["Gatomon", "Angewomon", "Magnadramon"],
        ["Veemon", "ExVeemon", "Paildramon", "Imperialdramon"],
        ["Guilmon", "Growlmon", "WarGrowlmon", "Gallantmon"],
    ]
    for line in popular_lines:
        parts = []
        for d in line:
            api = search_by_name(digimon_list, d)
            lvl = api[0].get("level", "?") if api else "?"
            parts.append(f"{d} ({lvl})")
        lines.append(f"  {' → '.join(parts)}")
        lines.append("")

    # Conclusion
    lines.append("─" * (W + 2))
    lines.append("")
    lines.append("🔧  HOW IT WORKS")
    lines.append("   Fetches digimon-api.com → groups by level → overlays")
    lines.append("   curated evolution chart from official Digimon Reference.")
    lines.append("   No API keys required. Pure Python stdlib.")
    lines.append("")
    lines.append("📈  WHY IT MATTERS")
    lines.append("   - One-stop reference: 200+ Digimon across all levels")
    lines.append("   - Evolution chains show how your favorite Digimon fits in")
    lines.append("   - CLI-first so it works in any dev workflow, no browser")
    lines.append("")
    lines.append("🔭  FUTURE EVOLUTION")
    lines.append("   Day 7: Add more evolution lines (Savers, Xros Wars, Ghost Game)")
    lines.append("   Day 8: Render ASCII evolution trees (branching paths)")
    lines.append("   Day 9: Compare attributes (Vaccine / Data / Virus)")
    lines.append("   Day 10: TCG card data integration")
    lines.append("")

    return "\n".join(lines)


# ── Main ───────────────────────────────────────────────────────────────────

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Digimon Evolution Explorer — reference & evolution tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--search", type=str, metavar="NAME",
                        help="Search Digimon by name (partial match)")
    parser.add_argument("--level", type=str, metavar="LEVEL",
                        help="Filter by evolution level (Rookie, Champion, etc.)")
    parser.add_argument("--evolve", type=str, metavar="NAME",
                        help="Show evolution chain for a Digimon")
    parser.add_argument("--stats", action="store_true",
                        help="Show only level distribution stats")
    parser.add_argument("--json", action="store_true",
                        help="Export full database as JSON to stdout")
    parser.add_argument("--refresh", action="store_true",
                        help="Force refresh API cache")
    parser.add_argument("--no-color", action="store_true",
                        help="Disable color output")

    # Simple argparse-less fallback for quick use
    args_raw = sys.argv[1:]
    args_parsed = parser.parse_args(args_raw)

    # Build args dict
    args = {
        "search": args_parsed.search,
        "level": args_parsed.level,
        "evolve": args_parsed.evolve,
        "stats": args_parsed.stats,
        "json": args_parsed.json,
        "no_color": args_parsed.no_color,
    }

    if args["no_color"]:
        global LEVEL_COLORS, RESET
        LEVEL_COLORS = {k: "" for k in LEVEL_COLORS}
        RESET = ""

    # Fetch data
    print(f"⏳ Connecting to Digital World...", file=sys.stderr)
    digimon_list, source = fetch_all_digimon()

    if not digimon_list:
        print("❌ Could not fetch Digimon data. Check network.", file=sys.stderr)
        sys.exit(1)

    print(f"✅ Loaded {len(digimon_list)} Digimon ({source})", file=sys.stderr)
    print(file=sys.stderr)

    # ── JSON export ──
    if args["json"]:
        export = {
            "exported_at": time_now(),
            "total": len(digimon_list),
            "source": source,
            "digimon": digimon_list,
            "evolution_tree": {k: v for k, v in EVOLUTION_TREE.items() if v.get("next") or v.get("prev")},
        }
        print(json.dumps(export, indent=2))
        # Also save structured data
        os.makedirs(DATA_DIR, exist_ok=True)
        data_path = os.path.join(DATA_DIR, "digimon-evolution.json")
        with open(data_path, "w") as f:
            json.dump(export, f, indent=2)
        print(f"\n💾 Saved structured data to {data_path}", file=sys.stderr)
        return

    # ── Stats only ──
    if args["stats"]:
        stats = get_level_stats(digimon_list)
        print(f"Digimon Level Distribution ({len(digimon_list)} total):")
        print()
        for lvl in LEVEL_ORDER:
            count = stats.get(lvl, 0)
            if count > 0:
                bar = "█" * max(1, count * 40 // max(stats.values(), default=1))
                color = level_color(lvl)
                print(f"  {color}{lvl:15s}{RESET} │{bar} {count}")
        print()
        print(f"Curated evolution paths: {len(EVOLUTION_TREE)} Digimon")
        return

    # ── Full Report ──
    report = generate_report(digimon_list, source, args)
    print(report)

    # ── Save structured data ──
    os.makedirs(DATA_DIR, exist_ok=True)
    structured = {
        "exported_at": time_now(),
        "total_digimon": len(digimon_list),
        "level_distribution": dict(get_level_stats(digimon_list)),
        "evolution_tree_size": len(EVOLUTION_TREE),
        "source": source,
        "digimon_by_level": {
            lvl: sorted([d["name"] for d in get_by_level(digimon_list, lvl)])
            for lvl in LEVEL_ORDER if get_by_level(digimon_list, lvl)
        },
        "evolution_lines": [
            {
                "root": line[0],
                "line": [{"name": name, "level": (search_by_name(digimon_list, name) or [{}])[0].get("level", "?")} for name in line]
            }
            for line in [
                ["Agumon", "Greymon", "MetalGreymon", "WarGreymon"],
                ["Gabumon", "Garurumon", "WereGarurumon", "MetalGarurumon"],
                ["Biyomon", "Birdramon", "Garudamon", "Phoenixmon"],
                ["Tentomon", "Kabuterimon", "MegaKabuterimon", "HerculesKabuterimon"],
                ["Palmon", "Togemon", "Lillymon", "Rosemon"],
                ["Gomamon", "Ikkakumon", "Zudomon", "Vikemon"],
                ["Patamon", "Angemon", "MagnaAngemon", "Seraphimon"],
                ["Gatomon", "Angewomon", "Magnadramon"],
                ["Veemon", "ExVeemon", "Paildramon", "Imperialdramon"],
                ["Guilmon", "Growlmon", "WarGrowlmon", "Gallantmon"],
                ["Renamon", "Kyubimon", "Taomon", "Sakuyamon"],
                ["Terriermon", "Gargomon", "Rapidmon", "MegaGargomon"],
            ]
        ],
    }
    data_path = os.path.join(DATA_DIR, "digimon-evolution.json")
    with open(data_path, "w") as f:
        json.dump(structured, f, indent=2)
    print(f"\n💾 Saved structured data to {data_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
