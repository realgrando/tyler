#!/usr/bin/env python3
"""
scripts/vault_chronological_cognition.py — Síntese Cronológica Cognitiva do Vault
==================================================================================
Lê o índice profundo em SQLite (gerado por vault_deep_indexer.py), agrupa notas por
ano e domínio (Personal, Professional, Study, Studio), mede volume de escrita, temas
dominantes e produz um dossiê cronológico enxuto em Markdown + JSON para memória longa
e preparação de futuros pipelines de RAG.
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DB_PATH = Path(os.environ.get("TYLER_GRAPH_DB", str(Path.home() / ".agents/context/vault_deep_graph.sqlite")))
OUT_DIR = Path(os.environ.get("TYLER_CONTEXT_DIR", str(Path.home() / ".agents/context")))
OUT_JSON = OUT_DIR / "tyler_chronological_ledger.json"
OUT_MD = OUT_DIR / "tyler_chronological_cognition.md"


def synthesize() -> int:
    if not DB_PATH.is_file():
        print(f"[ERRO] Índice SQLite não encontrado em {DB_PATH}. Rode scripts/vault_deep_indexer.py antes.", file=sys.stderr)
        return 1

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT title, category, year, created_date, word_count, tags FROM notes ORDER BY created_date ASC"
    ).fetchall()
    conn.close()

    by_year: dict = defaultdict(lambda: {"notes": 0, "words": 0, "categories": Counter(), "tags": Counter(), "top_notes": []})
    for r in rows:
        yr = str(r["year"] or "unknown")
        bucket = by_year[yr]
        wc = int(r["word_count"] or 0)
        bucket["notes"] += 1
        bucket["words"] += wc
        bucket["categories"][r["category"] or "General"] += 1
        for tg in (r["tags"] or "").split(","):
            tg = tg.strip().lstrip("#")
            if tg:
                bucket["tags"][tg] += 1
        bucket["top_notes"].append((wc, r["title"], r["created_date"] or ""))

    ledger = {"generated_at": datetime.now().isoformat(), "total_notes": len(rows), "years": {}}
    md_lines = [
        "# Síntese Cronológica do Segundo Cérebro",
        "",
        f"*Gerado automaticamente em {datetime.now().strftime('%Y-%m-%d %H:%M')} sobre `{len(rows)}` notas indexadas.*",
        "",
    ]

    for yr in sorted(by_year.keys()):
        b = by_year[yr]
        top_cats = b["categories"].most_common(5)
        top_tags = b["tags"].most_common(8)
        top_notes = sorted(b["top_notes"], reverse=True)[:5]
        ledger["years"][yr] = {
            "notes": b["notes"],
            "words": b["words"],
            "top_categories": top_cats,
            "top_tags": top_tags,
            "longest_notes": [{"title": t, "words": w, "date": d} for w, t, d in top_notes],
        }
        md_lines.append(f"## {yr} — {b['notes']} notas · {b['words']:,} palavras")
        if top_cats:
            md_lines.append("- **Domínios dominantes:** " + ", ".join(f"`{k}` ({v})" for k, v in top_cats))
        if top_tags:
            md_lines.append("- **Tags recorrentes:** " + ", ".join(f"`#{k}` ({v})" for k, v in top_tags))
        if top_notes:
            md_lines.append("- **Notas mais densas:** " + ", ".join(f"[[{t}]] ({w}w)" for w, t, _ in top_notes))
        md_lines.append("")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    OUT_MD.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"[OK] Síntese gerada: {OUT_MD.name} + {OUT_JSON.name} ({len(rows)} notas)")
    return 0


if __name__ == "__main__":
    sys.exit(synthesize())
