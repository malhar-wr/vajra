"""Step 1: measure the step-zero tax in Claude Code transcripts.

For each task (one user prompt in a main session), find the first tool call
that changes something. Everything before it is step zero. Report how many
tool calls and tokens step zero costs.

No model calls. Reads transcripts in place. Prints only aggregate numbers.
Per-task numbers (no transcript content) go to local/step1.csv.

    python3 steps/step1_step_zero_tax.py [--root ~/.claude/projects]

Bash calls are ambiguous (`python3 x.py` can read or write), so every Bash
call is classified explore / act / unknown, and the result has two bounds:
  strict: step zero ends at the first call that is not clearly exploring.
  loose:  step zero ends at the first call that is clearly acting.
"""

import argparse
import csv
import glob
import json
import os
import re
import shlex
import statistics

EXPLORE_TOOLS = {"Read", "Grep", "Glob", "LS", "WebFetch", "WebSearch", "ToolSearch", "ListAgents"}
ACT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
MCP_READ = re.compile(r"(read|get|list|search|query|guide|fetch|inspect|find)", re.I)
MCP_ACT = re.compile(r"(update|batch|create|write|send|delete|set|post|publish|upload)", re.I)

EXPLORE_CMDS = {
    "cat", "head", "tail", "less", "grep", "rg", "ag", "find", "fd", "ls", "tree", "wc",
    "du", "stat", "file", "which", "type", "pwd", "jq", "awk", "sed", "diff", "echo",
    "printf", "sort", "uniq", "cut", "tr", "column", "nl", "date", "env", "whoami", "uname",
    "pgrep", "ps", "mdfind", "shasum", "md5", "sleep", "xxd", "od", "realpath", "dirname", "basename",
}
NEUTRAL_CMDS = {"cd", "true", "export", "set"}
SHELL_KEYWORDS = {"time", "do", "done", "while", "if", "then", "else", "fi", "!", "(", ")", "{", "}"}
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n.*?\n\s*\1\b", re.S)
REDIRECT = re.compile(r"(?<![0-9&=<>\-])>{1,2}(?![=&>])\s*(?!/dev/null)[\w./~$\"']")
# Commands that change files or the system. Runners (python3, uv run, make, node) stay unknown.
ACT_CMDS = {"rm", "mv", "cp", "mkdir", "touch", "tee", "chmod", "ln", "kill", "tar", "unzip"}
# Tools whose subcommand decides: these subcommands only read.
READ_SUBCMDS = {"docker": {"ps", "logs", "inspect", "images"}, "brew": {"info", "list", "search"},
                "npm": {"ls", "view", "info"}, "pip": {"show", "list"}, "uv": {"pip"}}
INSTALL_SUBCMDS = {"install", "add", "remove", "uninstall", "rm", "run", "exec", "push", "pull"}
GIT_READ = {"status", "log", "diff", "show", "ls-files", "branch", "blame", "grep",
            "rev-parse", "remote", "describe", "shortlog", "reflog"}
GH_READ = {"view", "list", "status", "diff", "checks"}


def classify_bash(cmd: str) -> str:
    # Judge the shell line, not the body of a heredoc (python3 - <<EOF ... EOF).
    cmd = HEREDOC.sub(lambda m: m.group(0).split("\n", 1)[0], cmd)
    # Writing to a file (not 2>/dev/null or >&2) is acting.
    if REDIRECT.search(cmd):
        return "act"
    verdict = "explore"
    for seg in re.split(r"&&|\|\||;|\||\n", cmd):
        seg = seg.strip()
        if not seg or seg.startswith("#"):
            continue
        try:
            words = shlex.split(seg)
        except ValueError:
            words = seg.split()
        while words and (words[0] in SHELL_KEYWORDS or ("=" in words[0] and not words[0].startswith("-"))):
            words = words[1:]  # VAR=x cmd, time cmd, do cmd
        if words and words[0] == "for":
            continue
        if not words:
            continue
        w0 = os.path.basename(words[0])
        rest = words[1:]
        if w0 in NEUTRAL_CMDS:
            continue
        if w0 in ("sed", "perl") and any(a.startswith("-i") for a in rest):
            return "act"
        if w0 in EXPLORE_CMDS:
            continue
        if w0 == "git":
            sub = next((a for a in rest if not a.startswith("-")), "")
            if sub in GIT_READ:
                continue
            return "act" if sub in ("commit", "push", "add", "checkout", "reset", "merge", "rebase", "stash", "mv", "rm") else "unknown"
        if w0 == "gh":
            if any(a in GH_READ for a in rest[:3]) or (rest[:1] == ["api"] and "-X" not in rest):
                continue
            return "act"
        if w0 in ACT_CMDS:
            return "act"
        if w0 in READ_SUBCMDS:
            sub = next((a for a in rest if not a.startswith("-")), "")
            if sub in READ_SUBCMDS[w0]:
                continue
            if sub in INSTALL_SUBCMDS and not (w0 == "uv" and sub == "run"):
                return "act"
        if w0 == "curl" and not re.search(r"-X\s*(POST|PUT|PATCH|DELETE)|(^|\s)(-d|--data|-F|--form|-o|-O)\b", seg):
            continue
        verdict = "unknown"  # python3, node, scripts, anything else
    return verdict


def classify(block: dict) -> str:
    name, inp = block.get("name", ""), block.get("input") or {}
    if name in EXPLORE_TOOLS:
        return "explore"
    if name in ACT_TOOLS:
        return "act"
    if name == "Bash":
        return classify_bash(inp.get("command", ""))
    if name == "Agent":
        return "explore" if inp.get("subagent_type") in ("Explore", "Plan") else "unknown"
    if name in ("Artifact", "ArtifactData", "ArtifactComments"):
        action = inp.get("action", "publish")
        return "explore" if action in ("read", "list", "get", "query", "quickstart") else "act"
    if name.startswith("mcp__"):
        verb = name.split("__")[-1]
        if MCP_ACT.search(verb):
            return "act"
        if MCP_READ.search(verb):
            return "explore"
    return "unknown"  # AskUserQuestion, SendMessage, Monitor, Skill, ...


def is_prompt(e: dict) -> bool:
    if e.get("type") != "user" or e.get("isMeta") or e.get("isSidechain"):
        return False
    c = e["message"].get("content")
    if isinstance(c, list):
        if any(b.get("type") == "tool_result" for b in c):
            return False
        c = next((b.get("text", "") for b in c if b.get("type") == "text"), "")
    return bool(c and c.strip()) and not c.lstrip().startswith("<")


def ctx_tokens(usage: dict) -> int:
    return (usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
            + usage.get("cache_read_input_tokens", 0))


def load_tasks(path: str):
    """Yield tasks: a list of requests [(ctx_tokens, [labels of tool calls])]."""
    requests, order, task_starts = {}, [], []
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if is_prompt(e):
            task_starts.append(len(order))
        if e.get("type") != "assistant" or e.get("isSidechain"):
            continue
        msg = e["message"]
        rid = e.get("requestId") or msg.get("id")
        if rid not in requests:  # one API request is split into one entry per block
            requests[rid] = [ctx_tokens(msg.get("usage") or {}), []]
            order.append(rid)
        for b in msg.get("content") or []:
            if b.get("type") == "tool_use":
                requests[rid][1].append(classify(b))
    bounds = task_starts + [len(order)]
    for a, b in zip(bounds, bounds[1:]):
        if b > a:
            yield [tuple(requests[r]) for r in order[a:b]]


def step_zero(task, stop_at):
    """Return (explore_calls, ctx_start, ctx_at_stop, processed, acted)."""
    calls, processed = 0, 0
    for i, (ctx, labels) in enumerate(task):
        for lab in labels:
            if lab in stop_at:
                return calls, task[0][0], ctx, processed, True
            calls += 1
        processed += ctx
    return calls, task[0][0], task[-1][0], processed - task[-1][0], False


def pct(xs, p):
    if not xs:
        return 0
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p / 100 * len(xs)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    ap.add_argument("--out", default="local/step1.csv")
    args = ap.parse_args()

    sessions = sorted(glob.glob(os.path.join(args.root, "*", "*.jsonl")))  # main sessions only
    subagents = glob.glob(os.path.join(args.root, "*", "*", "subagents", "*.jsonl"))
    rows = []
    for path in sessions:
        base = None
        for n, task in enumerate(load_tasks(path)):
            base = task[0][0] if base is None else base  # harness overhead: first request of session
            for bound, stop in (("strict", {"act", "unknown"}), ("loose", {"act"})):
                calls, c0, c1, processed, acted = step_zero(task, stop)
                rows.append(dict(session=os.path.basename(path)[:8], task=n, bound=bound,
                                 acted=acted, requests=len(task), explore_calls=calls,
                                 harness_tokens=base, prior_tokens=max(c0 - base, 0),
                                 step_zero_tokens=c1 - c0, processed_tokens=processed))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    print(f"sessions: {len(sessions)} main ({len(subagents)} subagent transcripts not counted)")
    for bound in ("strict", "loose"):
        rs = [r for r in rows if r["bound"] == bound]
        acted = [r for r in rs if r["acted"]]
        compacted = [r for r in acted if r["step_zero_tokens"] < 0]
        ok = [r for r in acted if r["step_zero_tokens"] >= 0]
        print(f"\n== {bound}: {len(rs)} tasks, {len(acted)} acted, {len(rs) - len(acted)} answer-only, "
              f"{len(compacted)} dropped (context shrank: compaction)")
        print(f"{'per acting task':<34}{'p50':>10}{'p75':>10}{'p90':>10}")
        for key, label in (("explore_calls", "tool calls before first action"),
                           ("step_zero_tokens", "tokens added by step zero"),
                           ("processed_tokens", "input tokens paid during step zero"),
                           ("harness_tokens", "harness overhead in context"),
                           ("prior_tokens", "earlier conversation in context")):
            xs = [r[key] for r in ok]
            print(f"{label:<34}{pct(xs, 50):>10,}{pct(xs, 75):>10,}{pct(xs, 90):>10,}")
        total = sum(r["harness_tokens"] + r["prior_tokens"] + r["step_zero_tokens"] for r in ok) or 1
        share = sum(r["step_zero_tokens"] for r in ok) / total
        print(f"step zero share of context at first action: {share:.0%}")
    print(f"\nper-task rows: {args.out}")


if __name__ == "__main__":
    main()
