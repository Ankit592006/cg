from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class AttendanceAgent:
    """Rule-based attendance agent (placeholder for face recognition)."""

    def take_attendance(self, students: List[str], image_paths: List[str]) -> Dict[str, List[str]]:
        if not students:
            return {"present": [], "absent": []}
        midpoint = max(1, len(students) // 2)
        return {
            "present": students[:midpoint],
            "absent": students[midpoint:],
        }
