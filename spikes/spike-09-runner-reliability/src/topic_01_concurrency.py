from copy import deepcopy
import threading

from topic_01_adapter import handle_request


class _RequestContext:
    def __init__(self, request):
        self.request = request
        self.response = None
        self.terminal_state = None
        self.terminal_history = []


class ConcurrentTopic01Runner:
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
            event = operation()
            with self._condition:
                self._commit_locked(context, event)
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
            self._commit_locked(context, "timeout")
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

    def _commit_locked(self, context, event):
        if context.terminal_state is not None:
            return
        response = handle_request(
            {
                "run_id": context.request["run_id"],
                "from_state": "running",
                "event": event,
            }
        )
        result = response["result"]
        if not response["ok"] or not result.get("is_terminal", False):
            raise ValueError("operation must produce an accepted terminal event")
        context.response = response
        context.terminal_state = result["to_state"]
        context.terminal_history.append(result["to_state"])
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
