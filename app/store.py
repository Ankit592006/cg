from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

from app.models import PendingAction


@dataclass
class SessionStore:
    pending: Dict[str, PendingAction] = field(default_factory=dict)

    def set_pending(self, session_id: str, action: PendingAction) -> None:
        self.pending[session_id] = action

    def get_pending(self, session_id: str) -> Optional[PendingAction]:
        return self.pending.get(session_id)

    def clear_pending(self, session_id: str) -> None:
        self.pending.pop(session_id, None)


STORE = SessionStore()
