from copy import deepcopy
from pathlib import Path
import selectors
import subprocess
import sys

from topic_01_adapter import handle_request


CHILD_PATH = Path(__file__).with_name("topic_01_synthetic_child.py")
READY_TIMEOUT_SECONDS = 5
REAP_TIMEOUT_SECONDS = 5


class SyntheticSubprocessRunner:
    def __init__(self, run_id, grace_period_seconds):
        if grace_period_seconds < 0:
            raise ValueError("grace_period_seconds must be non-negative")
        self._run_id = run_id
        self._grace_period_seconds = grace_period_seconds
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

        self._apply("dispatch")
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
            self._apply("fail")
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
            self._apply("succeed")
        else:
            self._diagnostics = [
                {
                    "code": "SYNTH_CHILD_EXIT_NONZERO",
                    "path": "child.returncode",
                    "message": "synthetic child exited nonzero before cancellation",
                }
            ]
            self._apply("fail")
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
        self._apply("cancel")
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
                    self._apply("cancel")
            for stream in (self._process.stdout, self._process.stderr):
                stream.close()

    def snapshot(self):
        return {
            "run_id": self._run_id,
            "runner_state": self._runner_state,
            "runner_history": tuple(self._runner_history),
            "process_state": self._process_state,
            "returncode": self._returncode,
            "cleanup": self._cleanup,
            "response": deepcopy(self._response),
            "diagnostics": deepcopy(self._diagnostics),
        }

    def _apply(self, event):
        response = handle_request(
            {
                "run_id": self._run_id,
                "from_state": self._runner_state,
                "event": event,
            }
        )
        if not response["ok"]:
            raise RuntimeError("internal synthetic transition was rejected")
        self._response = response
        self._runner_state = response["result"]["to_state"]
        self._runner_history.append(self._runner_state)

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
        self._apply("fail")


def _read_ready(process):
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        if not selector.select(timeout=READY_TIMEOUT_SECONDS):
            return None
        return process.stdout.readline().strip()
