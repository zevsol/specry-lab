import json
import os
import re
import subprocess
import time
from pathlib import Path


MAX_RUNTIME_SECONDS = 4 * 60 * 60 + 45 * 60
TASK_TIMEOUT_SECONDS = 60 * 60
QUOTA_PATTERN = re.compile(
    r"(QoderAuthError|authentication failed|unauthori[sz]ed|invalid.*token|"
    r"rate\s*limit|quota|insufficient[_ ]quota|HTTP\s*(401|403|429)|"
    r"额度不足|超出额度|余额不足|认证失败|令牌无效)",
    re.IGNORECASE,
)
TASK_RE = re.compile(r"^(\s*-\s*)\[\s*\](\s+.+)$")


def run(command, *, check=True, capture_output=False):
    return subprocess.run(
        command,
        check=check,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=capture_output,
    )


def require_safe_config():
    change_name = os.environ.get("CHANGE_NAME", "")
    branch = os.environ.get("WORK_BRANCH", "")
    workflow_file = os.environ.get("WORKFLOW_FILE", "")
    worker_id = os.environ.get("WORKER_ID", "")
    if not re.fullmatch(r"spike-[0-9]{2}-[a-z0-9-]+", change_name):
        raise SystemExit("CHANGE_NAME is not a safe spike change identifier")
    if not re.fullmatch(r"feat/qoder-worker-[0-9]{2}-[a-z0-9-]+", branch):
        raise SystemExit("WORK_BRANCH is not a safe worker branch")
    if not re.fullmatch(r"qoder-spike-[0-9]{2}-[a-z0-9-]+\.yml", workflow_file):
        raise SystemExit("WORKFLOW_FILE is not a safe worker workflow filename")
    if not re.fullmatch(r"[0-9]{2}", worker_id):
        raise SystemExit("WORKER_ID must be a two-digit worker number")
    return change_name, branch, workflow_file, worker_id


def find_next_task(task_path):
    if not task_path.is_file():
        raise SystemExit(f"Missing worker queue: {task_path}")
    lines = task_path.read_text(encoding="utf-8").splitlines(keepends=True)
    for index, line in enumerate(lines):
        match = TASK_RE.match(line.rstrip("\r\n"))
        if match:
            return lines, index, match.group(1), match.group(2)
    return None


def update_task(task_path, index, prefix, suffix, mark):
    lines = task_path.read_text(encoding="utf-8").splitlines(keepends=True)
    old_line = lines[index]
    ending = "\r\n" if old_line.endswith("\r\n") else "\n" if old_line.endswith("\n") else ""
    match = TASK_RE.match(old_line.rstrip("\r\n"))
    if not match:
        raise RuntimeError("Task row changed while the worker was running")
    replacement = f"{prefix}[{mark}]{suffix}"
    if mark == "!":
        replacement += " <!-- FAILED: inspect the matching Actions run -->"
    lines[index] = replacement + ending
    task_path.write_text("".join(lines), encoding="utf-8")


def prepare_branch(branch):
    run(["git", "config", "user.name", "specry-bot"])
    run(["git", "config", "user.email", "specry-bot@users.noreply.github.com"])
    run(["git", "fetch", "origin", "main"])
    remote_branch = run(
        ["git", "ls-remote", "--heads", "origin", branch],
        check=False,
        capture_output=True,
    )
    if remote_branch.stdout.strip():
        run(["git", "fetch", "origin", branch])
        run(["git", "checkout", "-B", branch, f"origin/{branch}"])
        run(["git", "merge", "origin/main", "--no-edit", "-X", "ours"])
    else:
        run(["git", "checkout", "-b", branch, "origin/main"])


def commit_and_push(branch, task_path, output_paths, message):
    paths = [path for path in [*output_paths, str(task_path)] if Path(path).exists()]
    run(["git", "add", "-A", "--", *paths])
    staged = run(["git", "diff", "--cached", "--quiet"], check=False)
    if staged.returncode == 0:
        raise RuntimeError("The task completed without any staged deliverable or queue update")
    run(["git", "commit", "-m", message])
    run(["git", "push", "-u", "origin", branch])


def run_qoder(slot, token, cfg_root, change_name, task_text, research_path, spike_path):
    cfg_dir = cfg_root / f"slot-{slot}"
    cfg_dir.mkdir(parents=True, exist_ok=True)
    (cfg_dir / "settings.json").write_text(
        json.dumps({"general": {"enableAutoUpdate": False}}), encoding="utf-8"
    )

    output_scope = f"研究材料写入 `{research_path}`。"
    if spike_path:
        output_scope += f" 原型与单元测试写入 `{spike_path}`。"
    prompt = (
        f"请先阅读 `openspec/changes/{change_name}/proposal.md`、`design.md`、"
        f"`specs/` 下的契约和当前任务清单，理解这是一个可替换的 Specry 早期 Spike。\n\n"
        f"请只完成下面这一条任务，并满足它的验收条件：\n{task_text}\n\n"
        f"{output_scope} 不得在这些目录之外写入研究材料、原型或测试。"
        "任务如要求测试，必须运行对应本地命令并在结论中给出实际结果。使用合成数据，不调用外部模型、付费 API 或公网服务。"
        "不得修改 OpenSpec 产物、GitHub 工作流、根目录配置、其他 worker 的研究或原型，也不得提交/推送或更改任务勾选状态。"
        "将观察结果、限制和未验证假设明确分开；不要把探索性结论描述为已批准的 Specry 架构。"
    )
    env = os.environ.copy()
    env["CI"] = "true"
    env["QODER_PERSONAL_ACCESS_TOKEN"] = token
    env["QODER_CONFIG_DIR"] = str(cfg_dir)
    env["QODERCN_PERSONAL_ACCESS_TOKEN"] = token
    env["QODERCN_CONFIG_DIR"] = str(cfg_dir)
    command = [
        "qoderclicn",
        "--config-dir",
        str(cfg_dir),
        "--model",
        "Kimi-K3.1-Pro",
        "--reasoning-effort",
        "max",
        "--context-window",
        "1000000",
        "-p",
        prompt,
        "--append-system-prompt",
        "STRICT BOUNDARY: Follow only the assigned worker paths and current OpenSpec task. Do not edit any other repository files.",
        "--dangerously-skip-permissions",
        "--no-session-persistence",
    ]
    try:
        proc = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=TASK_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as exc:
        tail = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        print(tail[-6000:])
        return "TASK_ERROR"

    output = proc.stdout or ""
    print(output[-6000:])
    if proc.returncode == 0:
        return "SUCCESS"
    if QUOTA_PATTERN.search(output):
        return "QUOTA_OR_AUTH"
    return "TASK_ERROR"


def create_or_report_pr(branch, title, worker_id):
    ahead = run(
        ["git", "rev-list", "--count", f"origin/main..{branch}"],
        check=False,
        capture_output=True,
    )
    if ahead.returncode != 0 or ahead.stdout.strip() == "0":
        return
    existing = run(
        ["gh", "pr", "list", "--head", branch, "--state", "open", "--json", "url", "--jq", ".[0].url"],
        check=False,
        capture_output=True,
    )
    if existing.stdout.strip():
        print(f"Worker {worker_id} pull request: {existing.stdout.strip()}")
        return
    run(
        [
            "gh",
            "pr",
            "create",
            "--base",
            "main",
            "--head",
            branch,
            "--title",
            title,
            "--body",
            f"Automated research/prototype deliverables from Qoder worker {worker_id}. Review all findings and local verification evidence before merging.",
        ],
        check=False,
    )


def main():
    change_name, branch, workflow_file, worker_id = require_safe_config()
    task_path = Path("openspec") / "changes" / change_name / "tasks.md"
    research_path = os.environ["RESEARCH_PATH"]
    spike_path = os.environ.get("SPIKE_PATH", "").strip()
    output_paths = [research_path]
    if spike_path:
        output_paths.append(spike_path)
    for path in output_paths:
        if not (path.startswith("docs/research/") or path.startswith("spikes/")) or ".." in Path(path).parts:
            raise SystemExit(f"Unsafe worker output path: {path}")

    tokens = [os.environ.get(f"QODER_TOKEN_{index}", "").strip() for index in range(1, 11)]
    if not any(tokens):
        raise SystemExit(f"Worker {worker_id} has no configured Qoder tokens")
    try:
        start_slot = int(os.environ.get("START_POOL_SLOT", "1") or "1")
        max_tasks = int(os.environ.get("MAX_TASKS", "0") or "0")
    except ValueError as exc:
        raise SystemExit("START_POOL_SLOT and MAX_TASKS must be integers") from exc
    if not 1 <= start_slot <= 10 or max_tasks < 0:
        raise SystemExit("START_POOL_SLOT must be 1-10 and MAX_TASKS must be 0 or greater")

    prepare_branch(branch)
    slot_index = start_slot - 1
    pool_size = max(index + 1 for index, token in enumerate(tokens) if token)
    cfg_root = Path("/tmp") / f"qoder-worker-{worker_id}"
    started_at = time.time()
    completed_count = 0
    relay_needed = False

    while True:
        if max_tasks and completed_count >= max_tasks:
            print(f"Reached max_tasks={max_tasks}; ending this worker run.")
            break
        if time.time() - started_at >= MAX_RUNTIME_SECONDS:
            print("Worker reached the five-hour soft limit; a clean relay may continue the queue.")
            relay_needed = True
            break

        task = find_next_task(task_path)
        if not task:
            print(f"Worker {worker_id}: assigned OpenSpec queue is complete.")
            break
        lines, line_index, prefix, task_text = task
        print(f"\n[worker-{worker_id}] Task: {task_text}")
        task_done = False
        task_errors = 0

        while slot_index < len(tokens):
            token = tokens[slot_index]
            slot_number = slot_index + 1
            if not token:
                print(f"Credential slot {slot_number}/{pool_size} is empty; rotating.")
                slot_index += 1
                continue

            print(f"Trying Qoder credential slot {slot_number}/{pool_size} with Kimi-K3.1-Pro, max effort, 1M context.")
            status = run_qoder(
                slot_number,
                token,
                cfg_root,
                change_name,
                task_text,
                research_path,
                spike_path,
            )
            if status == "SUCCESS":
                latest = find_next_task(task_path)
                if not latest or latest[1] != line_index:
                    raise RuntimeError("The assigned task changed while Qoder was working")
                update_task(task_path, line_index, prefix, task_text, "x")
                commit_and_push(
                    branch,
                    task_path,
                    output_paths,
                    f"chore({change_name}): complete task via worker-{worker_id}",
                )
                completed_count += 1
                task_done = True
                break
            if status == "QUOTA_OR_AUTH":
                print(f"Credential slot {slot_number}/{pool_size} is unavailable; rotating to the next token.")
                slot_index += 1
                continue

            task_errors += 1
            slot_index += 1
            print(f"Task attempt failed ({task_errors}/2); this task will be retried on the next available token.")
            if task_errors >= 2:
                latest = find_next_task(task_path)
                if latest and latest[1] == line_index:
                    update_task(task_path, line_index, prefix, task_text, "!")
                    commit_and_push(
                        branch,
                        task_path,
                        output_paths,
                        f"chore({change_name}): flag failed task via worker-{worker_id}",
                    )
                    completed_count += 1
                task_done = True
                break

        if not task_done:
            print("No remaining credential slot can continue this task; stopping with its checkbox unchanged.")
            break

    create_or_report_pr(branch, os.environ["PR_TITLE"], worker_id)

    next_slot = next((index + 1 for index in range(slot_index, len(tokens)) if tokens[index]), None)
    if relay_needed and max_tasks == 0 and next_slot is not None and find_next_task(task_path):
        print(f"Dispatching a clean relay for {workflow_file}, starting at credential slot {next_slot}.")
        run(
            [
                "gh",
                "workflow",
                "run",
                workflow_file,
                "--ref",
                "main",
                "-f",
                "max_tasks=0",
                "-f",
                f"start_pool_slot={next_slot}",
            ],
            check=False,
        )


if __name__ == "__main__":
    main()
