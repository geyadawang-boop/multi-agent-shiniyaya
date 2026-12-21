"""Plan one dispatch wave from a controller snapshot. Never launch or modify anything."""
import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path, PurePosixPath
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def label(value):
    require(isinstance(value, str) and value.strip() == value and value, "expected nonempty label")
    return value


def labels(values):
    require(isinstance(values, list), "expected list")
    require(len({label(v) for v in values}) == len(values), "duplicate label")
    return values


def number(value, minimum=0):
    require(type(value) is int and value >= minimum, "invalid count")
    return value


def path(value, *, exact=False):
    raw = label(value).replace(chr(92), "/").rstrip("/")
    require(raw and not raw.startswith("/") and ":" not in raw and
            all(p and not p.endswith((".", " ")) for p in raw.split("/")), "unsafe relative path")
    return PurePosixPath(raw if exact else raw.casefold())


def overlap(a, b):
    return any(x.is_relative_to(y) or y.is_relative_to(x) for x in a for y in b)


def footprint(task):
    writes, reads, denied = ([path(x) for x in labels(task.get(k, []))]
                              for k in ("owns", "reads", "forbidden"))
    require(not overlap(writes, denied), "forbidden write")
    resources = {s.casefold() for s in labels(task.get("resources", []))}
    tree = path(task["worktree"]) if writes else None
    return writes, reads, resources, tree


def collides(left, right):
    w, r, locks, tree = left
    other_w, other_r, other_locks, other_tree = right
    return (bool(locks & other_locks) or overlap(w, other_w + other_r) or
            overlap(other_w, r) or bool(tree and other_tree and overlap([tree], [other_tree])))


def check_result(task, receipt):
    if not isinstance(receipt, dict):
        return "missing-receipt"
    for key in ("id", "attempt", "revision"):
        if type(receipt.get(key)) is not type(task[key]) or receipt[key] != task[key]:
            return "stale-receipt"
    changed = [path(x, exact=True) for x in labels(receipt["changed"])]
    allowed = [path(x, exact=True) for x in task.get("owns", [])]
    if any(not any(x.is_relative_to(y) for y in allowed) for x in changed):
        return "out-of-scope"
    if allowed and not changed:
        return "no-writer-diff"
    if set(labels(receipt["passed"])) != set(task["checks"]) or receipt.get("failed") != []:
        return "check-mismatch"
    label(receipt["evidence"])
    return "review"


def packet(t, attempt):
    # Deliberate allowlist. Do not send sibling state, past logs or controller decisions.
    result = {k: t[k] for k in ("id", "goal", "revision", "checks")}
    result.update(attempt=attempt, mode="writer" if t.get("owns") else "read-only")
    for key in ("owns", "reads", "forbidden", "resources", "worktree", "inputs"):
        if key in t:
            result[key] = t[key]
    return result


def plan(snapshot):
    require(set(snapshot) == {"tasks", "worker_limit"}, "unexpected snapshot fields")
    slots = number(snapshot["worker_limit"])
    tasks, graph, claims = {}, {}, {}
    require(isinstance(snapshot["tasks"], list), "tasks must be a list")
    for t in snapshot["tasks"]:
        require(set(t) <= {"id", "goal", "revision", "attempt", "checks", "state", "needs",
                           "inputs", "owns", "reads", "forbidden", "worktree", "resources",
                           "effect", "receipt", "verified", "stopped", "transient",
                           "max_attempts", "new_evidence"}, "unknown task field")
        k = label(t["id"])
        require(t.get("owns") or "worktree" not in t, "unexpected read-only worktree")
        require(k not in tasks, "duplicate task")
        require(t["state"] in ("queued", "running", "unknown", "failed", "returned", "integrated"),
                "unknown state")
        label(t["goal"])
        label(t["revision"])
        require(labels(t["checks"]), "missing acceptance checks")
        labels(t.get("inputs", []))
        number(t["attempt"], 0 if t["state"] == "queued" else 1)
        if t["state"] == "queued":
            require(t["attempt"] == 0, "requeue must use failed state")
        tasks[k] = t
        graph[k] = labels(t.get("needs", []))
        claims[k] = footprint(t)
    require(all(n in tasks for deps in graph.values() for n in deps), "missing predecessor")
    order = list(TopologicalSorter(graph).static_order())
    accepted, decisions, packets = set(), {}, []
    active = {k for k, t in tasks.items() if t["state"] in ("running", "unknown")
              or (t["state"] == "failed" and t.get("stopped") is not True)}
    slots = max(0, slots - len(active))
    reserved = []
    for k, t in tasks.items():
        if k in active or t["state"] == "returned" or t.get("effect") == "unknown":
            require(not any(collides(claims[k], claims[j]) for j in reserved),
                    "conflicting reservations: reconcile before planning")
            reserved.append(k)
    for k in order:
        t = tasks[k]
        state = t["state"]
        effect = t.get("effect", "none")
        require(effect in ("none", "unknown", "confirmed", "absent"), "unknown effect status")
        ready = set(graph[k]) <= accepted
        if k in active:
            reason = "active" if state == "running" and ready and effect != "unknown" else "reconcile"
        elif effect == "unknown":
            reason = "reconcile"
        elif not ready:
            reason = "revalidate" if state in ("integrated", "returned") else "dependency"
        elif state in ("returned", "integrated"):
            reason = check_result(t, t.get("receipt"))
            if reason == "review" and state == "integrated" and t.get("verified") is True:
                accepted.add(k)
                reason = "accepted"
        else:
            continue
        decisions[k] = reason
        if state == "integrated" and reason != "accepted" and k not in reserved:
            reserved.append(k)
    for k in order:
        if k in decisions:
            continue
        t = tasks[k]
        if t.get("effect") == "confirmed":
            reason = "do-not-repeat"
        elif t["state"] == "failed" and not (
                t.get("transient") is True and
                t["attempt"] < number(t.get("max_attempts", 1), 1) and
                isinstance(t.get("new_evidence"), str) and t["new_evidence"].strip()):
            reason = "blocked-retry"
        elif slots == 0:
            reason = "capacity"
        elif any(collides(claims[k], claims[j]) for j in reserved):
            reason = "conflict"
        else:
            reason = "proposed"
            reserved.append(k)
            slots -= 1
            packets.append(packet(t, t["attempt"] + 1))
        decisions[k] = reason
    return dict(decisions=decisions, packets=packets, accepted=len(accepted), total=len(tasks))


def unique_fields(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON field")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", help="UTF-8 JSON path or - for stdin")
    arg = parser.parse_args().snapshot
    try:
        data = sys.stdin.buffer.read() if arg == "-" else Path(arg).read_bytes()
        result = plan(json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_fields))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        print(json.dumps({"error": str(exc), "packets": []}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
