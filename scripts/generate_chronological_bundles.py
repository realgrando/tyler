#!/usr/bin/env python3
"""
scripts/generate_chronological_bundles.py — Compilador de Bundles Cronológicos
==============================================================================
Agrupa notas densas do índice SQLite em pacotes temáticos e temporais (.md) prontos
para auditoria de contexto longo, revisão anual ou ingestão em pipelines de RAG.
"""

from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(os.environ.get("TYLER_GRAPH_DB", str(Path.home() / ".agents/context/vault_deep_graph.sqlite")))
OUT_DIR = Path(os.environ.get("TYLER_BUNDLES_DIR", str(Path.home() / ".agents/context/chronological_bundles")))

BUNDLE_SPECS = [
    ("01_Archive_Early.md", "year <= 2024 AND word_count >= 40"),
    ("02_2025_H1_Context.md", "year = 2025 AND created_date < '2025-07-01' AND word_count >= 40"),
    ("03_2025_H2_Context.md", "year = 2025 AND created_date >= '2025-07-01' AND word_count >= 40"),
    ("04_2026_Current.md", "year >= 2026 AND word_count >= 30"),
    ("05_Personal_Thoughts.md", "category LIKE '%Personal%' AND word_count >= 30"),
    ("06_Engineering_and_Study.md", "(category LIKE '%Pro%' OR category LIKE '%Study%') AND word_count >= 50"),
]


def build_bundles() -> int:
    if not DB_PATH.is_file():
        print(f"[ERRO] Índice SQLite não encontrado em {DB_PATH}.", file=sys.stderr)
        return 1

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row

    for filename, where_clause in BUNDLE_SPECS:
        rows = conn.execute(
            f"SELECT title, created_date, category, content FROM notes WHERE {where_clause} ORDER BY created_date ASC"
        ).fetchall()
        out_file = OUT_DIR / filename
        chunks = [f"# Bundle: {filename} ({len(rows)} notas)\n"]
        for r in rows:
            chunks.append(f"\n---\n## {r['title']} ({r['created_date']} · {r['category']})\n\n{r['content'] or ''}\n")
        out_file.write_text("".join(chunks), encoding="utf-8")
        print(f"[OK] {filename}: {len(rows)} notas")

    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(build_bundles())
