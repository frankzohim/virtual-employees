# demo.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from orchestrator.interface import get_context, record_lesson

print("=" * 60)
print("DEMO - Virtual Employees Memory & Grounding Layer")
print("=" * 60)

# Step 1: Write lessons to memory
print("\n[STEP 1] Writing lessons to memory...")

entry1 = record_lesson(
    role="supervisor",
    category="testing",
    lesson="Always use unittest for Python agent modules.",
    context="Sprint 1 setup"
)
print(f"  OK - Lesson written by supervisor: {entry1['id']}")

entry2 = record_lesson(
    role="qa",
    category="memory",
    lesson="Only supervisor and QA can write to memory.",
    context="Gated memory design decision"
)
print(f"  OK - Lesson written by qa: {entry2['id']}")

# Step 2: Verify access control
print("\n[STEP 2] Testing access control...")
try:
    record_lesson(
        role="developer",
        category="testing",
        lesson="This should be blocked."
    )
    print("  FAIL - developer was able to write!")
except PermissionError:
    print("  OK - developer write correctly blocked")

# Step 3: Build context pack on this repo
print("\n[STEP 3] Building context pack on this repo...")
result = get_context(
    role="developer",
    task_prompt="Implement gated memory with audit logging and rollback",
    repo_path=".",
    task_id="demo_run_001",
    memory_category="testing",
    save_pack=True,
    packs_output_dir="./context_packs"
)

print(f"  OK - Files extracted : {result['context_pack']['files_count']}")
print(f"  OK - Keywords found  : {result['context_pack']['keywords']}")
print(f"  OK - Memory lessons  : {len(result['memory_lessons'])}")
print(f"  OK - Pack saved at   : {result['pack_saved_at']}")

# Step 4: Preview the prompt block
print("\n[STEP 4] Preview of prompt block sent to agent:")
print("-" * 60)
print(result['prompt_block'][:600])
print("...")
print("-" * 60)

print("\nDEMO COMPLETE - Check the context_packs/ folder for the generated JSON.")