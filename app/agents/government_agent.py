from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class GovernmentAgent:
    """Agent for education policy queries (stubbed response)."""

    def answer_query(self, query: str) -> Dict[str, str]:
        return {
            "answer": (
                "This request should be resolved using official policy documents "
                "(e.g., NEP-2020, board circulars). Provide the exact board/class "
                "details to fetch precise guidance."
            ),
            "query": query,
        }
