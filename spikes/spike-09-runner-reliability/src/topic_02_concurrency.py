from copy import deepcopy
import threading

from topic_02_adapter import handle_request


_TERMINAL_OUTCOMES = frozenset(
    ("succeeded", "cancelled", "timed_out", "failed")
)


class _RequestContext:
    def __init__(self, request):
        self.request = request
        self.response = None
        self.terminal_state = None
        self.terminal_history = []


class ConcurrentTopic02Runner:
    def __init__(self):
        self._condition = threading.Condition()
        self._contexts = {}

    def execute(self, request, operation):
        request = deepcopy(request)
        key = request["idempotency_key"]
        with self._condition:
            while True:
                context = self._contexts.get(key)
                if context is None:
                    context = _RequestContext(request)
                    self._contexts[key] = context
                    break
                if context.request != request:
                    return _idempotency_conflict()
                if context.terminal_state is not None:
                    return deepcopy(context.response)
                self._condition.wait()

        try:
            outcome = operation()
            with self._condition:
                self._commit_locked(context, outcome)
                return deepcopy(context.response)
        except BaseException:
            with self._condition:
                if (
                    context.terminal_state is None
                    and self._contexts.get(key) is context
                ):
                    del self._contexts[key]
                self._condition.notify_all()
            raise

    def expire(self, idempotency_key, now):
        with self._condition:
            context = self._contexts[idempotency_key]
            if context.terminal_state is not None:
                return deepcopy(context.response)
            if now < context.request["deadline"]:
                return None
            self._commit_locked(context, "timed_out")
            return deepcopy(context.response)

    def snapshot(self):
        with self._condition:
            return {
                key: {
                    "request": deepcopy(self._contexts[key].request),
                    "response": deepcopy(self._contexts[key].response),
                    "terminal_state": self._contexts[key].terminal_state,
                    "terminal_history": tuple(
                        self._contexts[key].terminal_history
                    ),
                }
                for key in sorted(self._contexts)
            }

    def _commit_locked(self, context, outcome):
        if context.terminal_state is not None:
            return
        if outcome not in _TERMINAL_OUTCOMES:
            raise ValueError("operation must produce a terminal outcome")

        request = context.request
        duration_ticks = (
            request["deadline"]
            if outcome == "timed_out"
            else request["duration_ticks"]
        )
        response = handle_request(
            {
                "batch_id": request["request_id"],
                "mode": "parallel",
                "requests": [
                    {
                        "run_id": request["run_id"],
                        "duration_ticks": duration_ticks,
                    }
                ],
            }
        )
        if not response["ok"]:
            raise ValueError("synthetic request must produce an accepted batch")
        response["result"]["runs"][0]["outcome"] = outcome
        context.response = response
        context.terminal_state = outcome
        context.terminal_history.append(outcome)
        self._condition.notify_all()


def _idempotency_conflict():
    return {
        "ok": False,
        "error": {
            "code": "IDEMPOTENCY_KEY_CONFLICT",
            "issues": [
                {
                    "path": "input.idempotency_key",
                    "code": "IDEMPOTENCY_KEY_CONFLICT",
                    "message": (
                        "idempotency key is already associated with a different request"
                    ),
                }
            ],
        },
    }
