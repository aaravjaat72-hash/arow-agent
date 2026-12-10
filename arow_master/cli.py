"""Command-line utilities for inspecting Arow Master worker sources."""
from __future__ import annotations
import argparse
import sys
from .catalog import load_registry, source_present
from .orchestrator import describe_plan, plan_task

def cmd_list() -> int:
    registry = load_registry()
    core = registry["core_engine"]
    print(f"Arow Master — {core['display_name']} + {len(registry['workers'])} worker engines")
    print(f"Core source: {core['source_project']} ({core['license']})")
    print()
    for worker in registry["workers"]:
        state = "source checked out" if source_present(worker) else "source not checked out"
        print(f"- {worker['display_name']:<24} [{worker['id']}] — {state}; adapter pending")
    print()
    print("This command does not execute any worker.")
    return 0

def cmd_doctor() -> int:
    registry = load_registry()
    missing = [w for w in registry["workers"] if not source_present(w)]
    print(f"Worker sources present: {len(registry['workers']) - len(missing)}/{len(registry['workers'])}")
    for worker in missing:
        print(f"  MISSING  {worker['id']} -> {worker['path']}")
    print("Execution adapters: pending for all external workers")
    print("Safety default: approval required")
    if missing:
        print("Run: bash scripts/bootstrap_agent_engines.sh")
        return 1
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arow-master", description="Arow's unified worker registry and task planner.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List the integrated worker engines")
    sub.add_parser("doctor", help="Check whether pinned worker source folders are present")
    plan = sub.add_parser("plan", help="Show which worker Arow would select; does not execute")
    plan.add_argument("task", help="Task description")
    plan.add_argument("--worker", help="Explicit worker id")
    args = parser.parse_args(argv)
    if args.command == "list":
        return cmd_list()
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "plan":
        try:
            result = plan_task(args.task, args.worker)
        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        print(describe_plan(result))
        if not result.source_ready:
            print("\nWorker source is not checked out. Run the bootstrap script first.")
            return 1
        print("\nPlanning only: the external worker is not dispatched in this build.")
        return 0
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
