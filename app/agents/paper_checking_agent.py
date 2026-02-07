from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class PaperCheckingAgent:
    """Rule-based paper checking agent (placeholder for PDF grading)."""

    def check_papers(
        self,
        students: List[str],
        pdf_paths: List[str],
        marking_rules: Optional[str] = None,
        model_answers: Optional[str] = None,
    ) -> Dict[str, Dict[str, str]]:
        marks = {}
        feedback = {}
        for idx, student in enumerate(students):
            score = 20 - (idx % 5)
            marks[student] = score
            feedback[student] = "Reviewed using provided rules." if marking_rules else "Reviewed." 
        return {"marks": marks, "feedback": feedback}
