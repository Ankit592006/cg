from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@dataclass
class FolderAgent:
    """Rule-based agent for filesystem access."""

    def get_class_paths(self, class_id: str, section: str) -> Dict[str, Path]:
        class_dir = DATA_DIR / f"class_{class_id}_{section}"
        attendance_dir = class_dir / "attendance"
        papers_dir = class_dir / "papers"
        class_dir.mkdir(parents=True, exist_ok=True)
        attendance_dir.mkdir(parents=True, exist_ok=True)
        papers_dir.mkdir(parents=True, exist_ok=True)
        return {
            "class_dir": class_dir,
            "attendance_dir": attendance_dir,
            "papers_dir": papers_dir,
        }

    def add_students(self, class_id: str, section: str, students: List[str]) -> Dict[str, List[str]]:
        paths = self.get_class_paths(class_id, section)
        roster_path = paths["class_dir"] / "roster.txt"
        existing = []
        if roster_path.exists():
            existing = roster_path.read_text(encoding="utf-8").splitlines()
        updated = list(dict.fromkeys(existing + students))
        roster_path.write_text("\n".join(updated), encoding="utf-8")
        return {"students": updated}

    def prepare_add_students(self, class_id: str, section: str, students: List[str]) -> Dict[str, List[str]]:
        paths = self.get_class_paths(class_id, section)
        roster_path = paths["class_dir"] / "roster.txt"
        existing = []
        if roster_path.exists():
            existing = roster_path.read_text(encoding="utf-8").splitlines()
        updated = list(dict.fromkeys(existing + students))
        return {"students": updated}

    def save_attendance(self, class_id: str, section: str, data: Dict[str, List[str]]) -> Path:
        paths = self.get_class_paths(class_id, section)
        attendance_path = paths["attendance_dir"] / "attendance.csv"
        lines = ["present,absent"]
        max_len = max(len(data.get("present", [])), len(data.get("absent", [])))
        for i in range(max_len):
            present = data.get("present", [])
            absent = data.get("absent", [])
            lines.append(
                f"{present[i] if i < len(present) else ''},"
                f"{absent[i] if i < len(absent) else ''}"
            )
        attendance_path.write_text("\n".join(lines), encoding="utf-8")
        return attendance_path

    def save_marks(self, class_id: str, section: str, subject: str, marks: Dict[str, int]) -> Path:
        paths = self.get_class_paths(class_id, section)
        marks_path = paths["papers_dir"] / f"marks_{subject}.csv"
        lines = ["student,marks"]
        for student, score in marks.items():
            lines.append(f"{student},{score}")
        marks_path.write_text("\n".join(lines), encoding="utf-8")
        return marks_path
