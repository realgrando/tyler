"""
core/kinetic_bridge.py — Propagação de Calor Bottom-Up (PoW) & Ponte Termodinâmica
==================================================================================
Implementa a física de transferência de calor no grafo do Obsidian Vault v5.0:
- Localização rápida de qualquer nota pelo nome ou [[Wikilink]].
- Propagação Bottom-Up (Auto-Wake) subindo a cadeia Parent (Literature -> Course/Book -> Sub-Subject;
  Zettel -> MOC -> Sub-Subject; Doc/Goal -> Project -> Venture).
- Promoção automática para Status: done quando Current >= Target (preenchendo Completed_At).
- Ponte direta com Central/Configs/Scripts/vault_kinetic_engine.py (--tick).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .config import CENTRAL_DIR, KINETIC_ENGINE_SCRIPT
from .db import record_kinetic_event


def clean_wikilink(val: Any) -> str:
    """Extrai o nome limpo de uma nota a partir de '[[Nota|Alias]]' ou '\"[[Nota]]\"'."""
    if not val:
        return ""
    s = str(val).strip().strip('"').strip("'")
    m = re.search(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]", s)
    if m:
        return m.group(1).strip()
    return s


def build_vault_note_index() -> Dict[str, Path]:
    """
    Constrói um índice rápido (case-insensitive e com suporte a Aliases) de todas as notas
    em Central/ (excluindo Configs/Templates e Archive).
    """
    index: Dict[str, Path] = {}
    if not CENTRAL_DIR.exists():
        return index

    for root, dirs, files in os.walk(CENTRAL_DIR):
        rel = os.path.relpath(root, CENTRAL_DIR)
        if rel.startswith("Configs/Templates") or rel.startswith("Configs/Classes"):
            continue
        for f in files:
            if not f.endswith(".md"):
                continue
            full_path = Path(root) / f
            stem = full_path.stem
            # Prioriza notas fora de Archive
            if "Archive" not in rel or stem.lower() not in index:
                index[stem] = full_path
                index[stem.lower()] = full_path
    return index


def find_note_path(note_ref: str, index: Optional[Dict[str, Path]] = None) -> Optional[Path]:
    """Localiza o caminho físico de uma nota por nome, [[Wikilink]], caminho relativo ou Alias."""
    clean = clean_wikilink(note_ref)
    if not clean:
        return None

    # Se já for um caminho direto
    direct = Path(clean)
    if direct.is_absolute() and direct.exists():
        return direct
    rel_cand = CENTRAL_DIR.parent / clean
    if rel_cand.exists():
        return rel_cand

    if clean.endswith(".md"):
        clean = clean[:-3]

    idx = index if index is not None else build_vault_note_index()
    if clean in idx:
        return idx[clean]
    if clean.lower() in idx:
        return idx[clean.lower()]

    # Fallback: busca em Aliases no frontmatter se não bateu pelo nome do arquivo
    target_lower = clean.lower()
    for path in set(idx.values()):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
            if target_lower in text.lower():
                fm, _ = split_frontmatter_and_body(text)
                aliases_raw = extract_yaml_scalar(fm, "Aliases")
                if aliases_raw and target_lower in aliases_raw.lower():
                    return path
        except Exception:
            continue
    return None


def split_frontmatter_and_body(content: str) -> Tuple[str, str]:
    """
    Separa com segurança o bloco YAML frontmatter (sem os delimitadores ---) e o corpo da nota.
    Corrige também delimitadores colados caso existam.
    """
    # Blindagem preventiva contra --- colado no fim de linha do YAML
    fixed = re.sub(r"([^\n])---\n", r"\1\n---\n", content, count=1)
    if not fixed.startswith("---\n") and not fixed.startswith("---\r\n"):
        return "", fixed

    lines = fixed.splitlines(keepends=True)
    fm_lines: List[str] = []
    body_start_idx = 0
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            body_start_idx = i + 1
            break
        fm_lines.append(lines[i])

    if body_start_idx == 0:
        return "", fixed

    fm_str = "".join(fm_lines)
    body_str = "".join(lines[body_start_idx:])
    return fm_str, body_str


def extract_yaml_scalar(fm_text: str, key: str) -> Optional[str]:
    """Extrai o valor escalar de uma chave do frontmatter YAML (estrito na mesma linha)."""
    pattern = re.compile(rf"^{re.escape(key)}:[ \t]*(.*)$", re.MULTILINE)
    m = pattern.search(fm_text)
    if not m:
        return None
    val = m.group(1).strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def set_yaml_scalar(fm_text: str, key: str, new_val: Any) -> str:
    """Atualiza ou insere uma chave escalar no texto do frontmatter YAML garantindo conformidade estrita (key: value)."""
    if isinstance(new_val, bool):
        val_str = "true" if new_val else "false"
    elif isinstance(new_val, list):
        val_str = "[" + ", ".join(f'"{x}"' if isinstance(x, str) else str(x) for x in new_val) + "]"
    elif new_val is None:
        val_str = ""
    else:
        val_str = str(new_val).strip()
        # Blindagem contra quebra do parser YAML (aspas automáticas para ': ', '#', '[', ']' e especiais)
        if val_str and not (
            (val_str.startswith('"') and val_str.endswith('"'))
            or (val_str.startswith("'") and val_str.endswith("'"))
        ):
            is_array_literal = (
                val_str.startswith("[")
                and val_str.endswith("]")
                and not val_str.startswith("[[")
            )
            needs_quotes = (
                re.match(r"^\d{1,2}:\d{2}$", val_str)
                or ": " in val_str
                or "#" in val_str
                or (not is_array_literal and ("[" in val_str or "]" in val_str))
                or val_str.startswith(("@", "%", "&", "*", "!", "?", "|", ">", "-", "`"))
            )
            if needs_quotes:
                escaped = val_str.replace('"', '\\"')
                val_str = f'"{escaped}"'

    target_line = f"{key}: {val_str}" if val_str != "" else f"{key}:"

    pattern = re.compile(rf"^{re.escape(key)}:[ \t]*.*$", re.MULTILINE)
    if pattern.search(fm_text):
        return pattern.sub(lambda _: target_line, fm_text, count=1)
    else:
        if fm_text and not fm_text.endswith("\n"):
            fm_text += "\n"
        return fm_text + f"{target_line}\n"


def wake_note_and_ancestors(
    start_path: Path,
    increment_parent_current: bool = False,
    index: Optional[Dict[str, Path]] = None,
) -> List[str]:
    """
    Executa a propagação Bottom-Up de calor (Proof-of-Work Auto-Wake) com contenção estrita (v5.1):
    Regras Inegociáveis de Contenção Cinética:
    1. Root Subjects (13 filhos diretos de [[Academy]]) e Ventures ([[classVenture]]) NUNCA acordam via cinético.
    2. Livros (classBook) e Cursos (classCourse):
       - Só acordam se Current > 0.
       - Param estritamente neles próprios (depth == 0). NUNCA sobem para Sub-Subject ou Root Subject.
    3. Zettels (classZettel):
       - Acordam o Sub-Subject imediato (depth <= 1) e PARAM nele. NUNCA sobem para Root Subject.
    4. Docs (classDoc):
       - Acordam o Projeto imediato (depth <= 1) e PARAM nele. NUNCA sobem para Venture.
    5. Literature (classLiterature):
       - Incrementa Current e acorda o Livro/Curso pai imediato (depth <= 1) e PARA nele.
    Retorna a lista de wikilinks das entidades aquecidas/atualizadas.
    """
    if not start_path.exists():
        return []

    start_text = start_path.read_text(encoding="utf-8")
    start_fm, _ = split_frontmatter_and_body(start_text)
    if not start_fm:
        return []

    start_class = extract_yaml_scalar(start_fm, "Class") or ""
    start_parent_raw = extract_yaml_scalar(start_fm, "Parent") or ""
    start_parent_name = clean_wikilink(start_parent_raw)

    # 1. Root Subjects e Ventures nunca acordam por cinético
    if start_class == "classSubject" and start_parent_name == "Academy":
        return []
    if start_class == "classVenture":
        return []

    # 2. Livros e Cursos só acordam se Current > 0 (fila/inbox permanece dormente)
    if start_class in ("classBook", "classCourse"):
        cur_val_str = extract_yaml_scalar(start_fm, "Current") or "0"
        try:
            cur_val = float(cur_val_str)
        except ValueError:
            cur_val = 0.0
        if cur_val <= 0:
            return []

    idx = index if index is not None else build_vault_note_index()
    now_dt = datetime.now()
    now_str = now_dt.strftime("%d-%m-%Y %H:%M")
    today_date_str = now_dt.strftime("%d-%m-%Y")

    woken_entities: List[str] = []
    visited: set[Path] = set()

    current_path: Optional[Path] = start_path
    depth = 0

    while current_path is not None and current_path.exists() and current_path not in visited and depth < 6:
        visited.add(current_path)
        text = current_path.read_text(encoding="utf-8")
        fm, body = split_frontmatter_and_body(text)
        if not fm:
            break

        note_class = extract_yaml_scalar(fm, "Class") or ""
        parent_raw = extract_yaml_scalar(fm, "Parent") or ""
        parent_name = clean_wikilink(parent_raw)

        # Hubs soberanos encerram a subida
        if note_class == "classHub" or current_path.stem in ("Life", "Academy", "Library", "Cinema", "Work", "Studio"):
            break

        # Root Subjects (filhos diretos de Academy) e Ventures NUNCA acordam por propagação
        if note_class == "classSubject" and parent_name == "Academy":
            break
        if note_class == "classVenture":
            break

        changed = False
        old_status = extract_yaml_scalar(fm, "Status")

        # Depth 0: a própria nota
        if depth == 0:
            fm = set_yaml_scalar(fm, "Updated", now_str)
            changed = True
            if old_status in ("paused", "inbox"):
                fm = set_yaml_scalar(fm, "Status", "in_progress")
                record_kinetic_event(
                    f"[[{current_path.stem}]]",
                    "wake",
                    f"Auto-Wake direto ({old_status} -> in_progress)",
                )
            else:
                record_kinetic_event(
                    f"[[{current_path.stem}]]",
                    "wake",
                    f"Calor renovado via Proof-of-Work (Status: {old_status or 'active'})",
                )

            if not fm.endswith("\n"):
                fm += "\n"
            if not body.startswith("\n"):
                body = "\n\n" + body.lstrip("\n")
            current_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
            woken_entities.append(f"[[{current_path.stem}]]")

            # Livros e Cursos PARAM estritamente em depth 0 (não sobem para Sub-Subject nem Root Subject)
            if start_class in ("classBook", "classCourse"):
                break

        else:
            # Depth >= 1: Ancestrais
            if start_class == "classLiterature" and depth == 1 and note_class in ("classCourse", "classBook"):
                if increment_parent_current:
                    cur_val_str = extract_yaml_scalar(fm, "Current")
                    targ_val_str = extract_yaml_scalar(fm, "Target")
                    try:
                        cur_num = int(float(cur_val_str or "0")) + 1
                        fm = set_yaml_scalar(fm, "Current", cur_num)
                        if targ_val_str:
                            targ_num = int(float(targ_val_str))
                            if targ_num > 0:
                                prog = min(100, round((cur_num / targ_num) * 100))
                                fm = set_yaml_scalar(fm, "Progress", prog)
                                if cur_num >= targ_num:
                                    fm = set_yaml_scalar(fm, "Status", "done")
                                    fm = set_yaml_scalar(fm, "Completed_At", f'"{today_date_str}"')
                                    record_kinetic_event(
                                        f"[[{current_path.stem}]]",
                                        "done",
                                        f"Meta atingida ({cur_num}/{targ_num}) via nova Literature filha",
                                    )
                    except ValueError:
                        pass

                if old_status in ("paused", "inbox"):
                    fm = set_yaml_scalar(fm, "Status", "in_progress")
                    record_kinetic_event(
                        f"[[{current_path.stem}]]",
                        "wake",
                        f"Auto-Wake do Livro/Curso pai a partir de [[{start_path.stem}]] ({old_status} -> in_progress)",
                    )
                fm = set_yaml_scalar(fm, "Updated", now_str)
                changed = True

                if not fm.endswith("\n"):
                    fm += "\n"
                if not body.startswith("\n"):
                    body = "\n\n" + body.lstrip("\n")
                current_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
                woken_entities.append(f"[[{current_path.stem}]]")
                # Literature só acorda o Book/Course pai e PARA nele!
                break

            elif start_class == "classZettel" and depth == 1 and note_class == "classSubject":
                # Zettel acorda apenas o Sub-Subject imediato (MOC / Tier 2) e PARA nele
                if old_status in ("paused", "inbox"):
                    fm = set_yaml_scalar(fm, "Status", "in_progress")
                    record_kinetic_event(
                        f"[[{current_path.stem}]]",
                        "wake",
                        f"Auto-Wake do Sub-Subject [[{current_path.stem}]] via Zettel [[{start_path.stem}]] ({old_status} -> in_progress)",
                    )
                fm = set_yaml_scalar(fm, "Updated", now_str)
                changed = True

                if not fm.endswith("\n"):
                    fm += "\n"
                if not body.startswith("\n"):
                    body = "\n\n" + body.lstrip("\n")
                current_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
                woken_entities.append(f"[[{current_path.stem}]]")
                # Zettel nunca sobe para Root Subject!
                break

            elif start_class == "classDoc" and depth == 1 and note_class == "classProject":
                # Doc acorda apenas o Projeto imediato e PARA nele
                if old_status in ("paused", "inbox"):
                    fm = set_yaml_scalar(fm, "Status", "in_progress")
                    record_kinetic_event(
                        f"[[{current_path.stem}]]",
                        "wake",
                        f"Auto-Wake do Projeto [[{current_path.stem}]] via Doc [[{start_path.stem}]] ({old_status} -> in_progress)",
                    )
                fm = set_yaml_scalar(fm, "Updated", now_str)
                changed = True

                if not fm.endswith("\n"):
                    fm += "\n"
                if not body.startswith("\n"):
                    body = "\n\n" + body.lstrip("\n")
                current_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
                woken_entities.append(f"[[{current_path.stem}]]")
                # Doc nunca sobe para Venture!
                break

            else:
                # Caso genérico
                if old_status in ("paused", "inbox"):
                    fm = set_yaml_scalar(fm, "Status", "in_progress")
                    record_kinetic_event(
                        f"[[{current_path.stem}]]",
                        "wake",
                        f"Propagação Bottom-Up de calor a partir de [[{start_path.stem}]] ({old_status} -> in_progress)",
                    )
                fm = set_yaml_scalar(fm, "Updated", now_str)
                changed = True

                if not fm.endswith("\n"):
                    fm += "\n"
                if not body.startswith("\n"):
                    body = "\n\n" + body.lstrip("\n")
                current_path.write_text(f"---\n{fm}---{body}", encoding="utf-8")
                woken_entities.append(f"[[{current_path.stem}]]")

        # Sobe para o próximo Parent se não houve break
        if not parent_name or parent_name == current_path.stem:
            break
        current_path = find_note_path(parent_name, idx)
        depth += 1

    return woken_entities


def run_kinetic_engine_tick(dry_run: bool = False) -> Dict[str, Any]:
    """Executa o motor termodinâmico vault_kinetic_engine.py --tick e retorna o resultado."""
    if not KINETIC_ENGINE_SCRIPT.exists():
        return {"status": "error", "message": f"Script não encontrado: {KINETIC_ENGINE_SCRIPT}"}

    cmd = [sys.executable, str(KINETIC_ENGINE_SCRIPT), "--tick"]
    if dry_run:
        cmd.append("--dry-run")

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        output = (proc.stdout or "") + (proc.stderr or "")
        return {
            "status": "ok" if proc.returncode == 0 else "error",
            "returncode": proc.returncode,
            "output": output.strip(),
        }
    except Exception as exc:
        return {"status": "error", "message": str(exc)}
