"""Memoria efímera aislada por sesión; no persiste información personal."""

from collections import defaultdict, deque
from threading import RLock


class SessionMemory:
    def __init__(self, max_turns: int = 8):
        self._turns = defaultdict(lambda: deque(maxlen=max_turns))
        self._lock = RLock()

    def add(self, session_id: str, question: str, answer: str) -> None:
        if not session_id:
            raise ValueError("session_id es obligatorio")
        with self._lock:
            self._turns[session_id].append({"question": question, "answer": answer})

    def get(self, session_id: str) -> list[dict]:
        with self._lock:
            return list(self._turns.get(session_id, ()))

    def clear(self, session_id: str) -> None:
        with self._lock:
            self._turns.pop(session_id, None)
