"""
Orchestrator Interface
=======================
Single entry point for Ben's orchestrator (Microsoft Agent Framework).

Exposes two clean calls:
  - get_context(task)   → memory lessons + repo context pack
  - write_lesson(...)   → gated memory write

This is the ONLY file Ben needs to import.
"""

import sys
from pathlib import Path

# Allow imports from sibling packages
sys.path.insert(0, str(Path(__file__).parent.parent))

from memory.gated_memory import (
    write_lesson,
    read_lessons,
    rollback_lesson,
    get_audit_log,
)
from grounding.context_pack import (
    build_context_pack,
    save_context_pack,
    format_pack_for_prompt,
)


def get_context(
    role: str,
    task_prompt: str,
    repo_path: str,
    task_id: str = None,
    memory_category: str = None,
    save_pack: bool = True,
    packs_output_dir: str = "./context_packs",
) -> dict:
    """
    Main orchestrator call — fetches everything needed before a task runs.

    Parameters
    ----------
    role              : agent role requesting context (e.g. 'developer')
    task_prompt       : the task description
    repo_path         : path to the local repository
    task_id           : optional task identifier
    memory_category   : optional filter for memory lessons (e.g. 'testing')
    save_pack         : if True, persists the context pack to disk
    packs_output_dir  : where to save context pack files

    Returns
    -------
    {
        "memory_lessons"  : [...],        # relevant lessons from gated memory
        "context_pack"    : {...},        # structured repo context
        "prompt_block"    : "...",        # ready-to-inject string for agent prompt
        "pack_saved_at"   : "path/..."   # path to saved pack file (if save_pack=True)
    }
    """
    # 1. Fetch relevant memory lessons
    lessons = read_lessons(role=role, category=memory_category)

    # 2. Build repo context pack
    pack = build_context_pack(
        repo_path=repo_path,
        task_prompt=task_prompt,
        task_id=task_id,
    )

    # 3. Optionally persist the pack (for traceability / audit)
    pack_path = None
    if save_pack:
        pack_path = save_context_pack(pack, output_dir=packs_output_dir)

    # 4. Build prompt-injectable block
    memory_block = ""
    if lessons:
        memory_block = "\n=== LESSONS LEARNED ===\n"
        for lesson in lessons:
            memory_block += f"[{lesson['category']}] {lesson['lesson']}\n"
        memory_block += "=== END LESSONS ===\n\n"

    prompt_block = memory_block + format_pack_for_prompt(pack)

    return {
        "memory_lessons": lessons,
        "context_pack":   pack,
        "prompt_block":   prompt_block,
        "pack_saved_at":  str(pack_path) if pack_path else None,
    }


# ── Re-export memory write/rollback for Ben's orchestrator ─────────────────

def record_lesson(role: str, category: str, lesson: str, context: str = "") -> dict:
    """Proxy to gated memory write — enforces role access control."""
    return write_lesson(role=role, category=category, lesson=lesson, context=context)


def undo_lesson(role: str, entry_id: str) -> dict:
    """Proxy to memory rollback."""
    return rollback_lesson(role=role, entry_id=entry_id)


def fetch_audit_log(role: str) -> list:
    """Proxy to audit log — supervisor only."""
    return get_audit_log(role=role)
