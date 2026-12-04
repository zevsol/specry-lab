from copy import deepcopy
from pathlib import Path
import selectors
import subprocess
import sys

from topic_03_concurrency import ConcurrentTopic03Runner


CHILD_PATH = Path(__file__).with_name("topic_03_synthetic_child.py")
READY_TIMEOUT_SECONDS = 5
REAP_TIMEOUT_SECONDS = 5


class SyntheticSubprocessRunner:
    def __init__(self, request, grace_period_seconds):
        if grace_period_seconds < 0:
            raise ValueError("grace_period_seconds must be non-negative")
        self._request = deepcopy(request)
        self._grace_period_seconds = grace_period_seconds
        self._terminal_runner = ConcurrentTopic03Runner()
        self._process = None
        self._runner_state = "queued"
        self._runner_history = []
        self._process_state = "not_started"
        self._returncode = None
        self._cleanup = "not_dispatched"
        self._response = None
        self._diagnostics = []
        self._closed = False

    def dispatch(self, mode=None, executable=None):
        if self._runner_state != "queued" or self._closed:
            raise RuntimeError("dispatch requires an open queued runner")

        self._runner_state = "running"
        self._runner_history.append("running")
        command = [
            str(executable) if executable is not None else sys.executable,
            str(CHILD_PATH),
            mode or "",
        ]
        try:
            self._process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
        except OSError:
            self._cleanup = "dispatch_failed"
            self._diagnostics = [
                {
                    "code": "SYNTH_DISPATCH_FAILED",
                    "path": "dispatch.executable",
                    "message": "synthetic child executable could not be started",
                }
            ]
            self._commit("failed")
            return self.snapshot()

        self._process_state = "running"
        self._cleanup = "pending"
        if _read_ready(self._process) != "READY":
            self._fail_before_ready()
        return self.snapshot()

    def wait_for_exit(self):
        if self._runner_state != "running":
            return self.snapshot()

        returncode = self._process.wait(timeout=REAP_TIMEOUT_SECONDS)
        self._record_process_exit(returncode, "reaped")
        if returncode == 0:
            self._commit("succeeded")
        else:
            self._diagnostics = [
                {
                    "code": "SYNTH_CHILD_EXIT_NONZERO",
                    "path": "child.returncode",
                    "message": "synthetic child exited nonzero before cancellation",
                }
            ]
            self._commit("failed")
        return self.snapshot()

    def cancel(self):
        if self._runner_state != "running":
            return self.snapshot()

        if self._process.poll() is not None:
            return self.wait_for_exit()

        self._process.terminate()
        try:
            returncode = self._process.wait(
                timeout=self._grace_period_seconds
            )
            cleanup = "terminated"
        except subprocess.TimeoutExpired:
            self._process.kill()
            returncode = self._process.wait(timeout=REAP_TIMEOUT_SECONDS)
            cleanup = "killed"

        self._record_process_exit(returncode, cleanup)
        self._commit("cancelled")
        return self.snapshot()

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self._process is not None:
            if self._process.poll() is None:
                self._process.kill()
                returncode = self._process.wait(timeout=REAP_TIMEOUT_SECONDS)
                self._record_process_exit(returncode, "killed")
                if self._runner_state == "running":
                    self._commit("cancelled")
            for stream in (self._process.stdout, self._process.stderr):
                stream.close()

    def snapshot(self):
        context = self._terminal_runner.snapshot().get(
            self._request["idempotency_key"]
        )
        terminal_history = () if context is None else context["terminal_history"]
        return {
            "run_id": self._request["run_id"],
            "runner_state": self._runner_state,
            "runner_history": tuple(self._runner_history),
            "terminal_history": terminal_history,
            "process_state": self._process_state,
            "returncode": self._returncode,
            "cleanup": self._cleanup,
            "response": deepcopy(self._response),
            "diagnostics": deepcopy(self._diagnostics),
        }

    def _commit(self, outcome):
        response = self._terminal_runner.execute(
            self._request, lambda: outcome
        )
        if not response["ok"]:
            raise RuntimeError("internal synthetic terminal commit was rejected")
        self._response = response
        self._runner_state = outcome
        self._runner_history.append(outcome)

    def _record_process_exit(self, returncode, cleanup):
        self._returncode = returncode
        self._process_state = "exited" if returncode >= 0 else "signaled"
        self._cleanup = cleanup

    def _fail_before_ready(self):
        if self._process.poll() is None:
            self._process.kill()
        returncode = self._process.wait(timeout=REAP_TIMEOUT_SECONDS)
        self._record_process_exit(returncode, "ready_failed")
        self._diagnostics = [
            {
                "code": "SYNTH_CHILD_READY_FAILED",
                "path": "child.stdout",
                "message": "synthetic child did not emit the READY marker",
            }
        ]
        self._commit("failed")


def _read_ready(process):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        if not selector.select(timeout=READY_TIMEOUT_SECONDS):
            return None
        return process.stdout.readline().strip()
