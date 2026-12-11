"""Command-line utilities for Arow Master."""
from __future__ import annotations
import argparse, json, sys
from .catalog import load_registry, source_present
from .orchestrator import describe_plan, plan_task
from .runtime import dispatch_task, worker_status

def cmd_list() -> int:
    registry = load_registry()
    core = registry["core_engine"]
    print(f"Arow Master — {core['display_name']} + {len(registry['workers'])} worker engines")
    print(f"Core source: {core['source_project']} ({core['license']})\n")
    status = {item["id"]: item for item in worker_status()}
    for worker in registry["workers"]:
        item = status[worker["id"]]
        source = "source ready" if item["source_present"] else "source missing"
        adapter = "command configured" if item["adapter_configured"] else "bridge not configured"
        print(f"- {worker['display_name']:<24} [{worker['id']}] — {source}; {adapter}")
    print("\nDispatch is disabled unless explicitly enabled and sandbox-attested.")
    return 0

def cmd_doctor() -> int:
    statuses = worker_status()
    missing = [item for item in statuses if not item["source_present"]]
    configured = [item for item in statuses if item["adapter_configured"]]
    print(f"Worker sources present: {len(statuses) - len(missing)}/{len(statuses)}")
    print(f"Worker bridge commands configured: {len(configured)}/{len(statuses)}")
    for item in statuses:
        if not item["source_present"]: print(f"  MISSING SOURCE  {item['id']}")
        elif not item["adapter_configured"]: print(f"  NOT CONFIGURED  {item['id']}")
        else: print(f"  CONFIGURED      {item['id']}")
    print(f"Dispatch enabled: {any(item['dispatch_enabled'] for item in statuses)}")
    print(f"Sandbox attested: {any(item['sandbox_attested'] for item in statuses)}")
    if missing:
        print("\nRun: bash scripts/bootstrap_agent_engines.sh")
        return 1
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="arow-master", description="Arow unified worker registry and guarded runtime.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="List registered workers and local readiness")
    sub.add_parser("doctor", help="Check sources and bridge configuration without launching workers")
    plan = sub.add_parser("plan", help="Show selected worker; does not execute")
    plan.add_argument("task"); plan.add_argument("--worker")
    dispatch = sub.add_parser("dispatch", help="Dispatch one approved task to a configured worker")
    dispatch.add_argument("task"); dispatch.add_argument("--worker")
    dispatch.add_argument("--approve", action="store_true", help="Confirm this task was reviewed and approved")
    dispatch.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)
    if args.command == "list": return cmd_list()
    if args.command == "doctor": return cmd_doctor()
    if args.command == "plan":
        try: result = plan_task(args.task, args.worker)
        except (ValueError, KeyError) as exc:
            print(f"Error: {exc}", file=sys.stderr); return 2
        print(describe_plan(result))
        if not result.source_ready: print("\nWorker source missing; run bootstrap."); return 1
        print("\nPlanning only: no worker was launched."); return 0
    if args.command == "dispatch":
        try:
            result = dispatch_task(args.task, approved=args.approve, requested_worker=args.worker, timeout=args.timeout)
        except Exception as exc:
            print(f"Dispatch blocked/failed: {exc}", file=sys.stderr); return 2
        print(json.dumps({"worker_id": result.worker_id, "exit_code": result.exit_code, "output": result.output, "stderr": result.stderr}, ensure_ascii=False, indent=2))
        return 0
    return 2

if __name__ == "__main__": raise SystemExit(main())