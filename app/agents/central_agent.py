from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from app.models import ActionType, AgentCall, CentralAgentResponse


@dataclass
class Intent:
    name: str
    params: Dict[str, Any]


class CentralAgent:
    """
    Central Agent (LLM stub)
    - Plans and orchestrates only.
    - Never reads files.
    - Never saves data.
    - Always responds with structured JSON.
    """

    def detect_intent(self, message: str) -> Intent:
        text = message.lower().strip()
        if "attendance" in text:
            return Intent("attendance", {})
        if "check" in text and "paper" in text:
            return Intent("paper_check", {})
        if "add" in text and "student" in text:
            return Intent("data_management", {})
        if "adhyayan" in text or "nep" in text or "policy" in text:
            return Intent("government_query", {"query": message})
        return Intent("unknown", {"message": message})

    def build_response(
        self,
        message: str,
        extracted: Optional[Dict[str, Any]] = None,
    ) -> CentralAgentResponse:
        intent = self.detect_intent(message)
        if intent.name == "attendance":
            if not extracted:
                return CentralAgentResponse(
                    message_to_teacher="Please provide class, section, and upload today’s class photo(s).",
                    action=ActionType.ASK_INPUT,
                )
            return CentralAgentResponse(
                message_to_teacher="Collecting attendance data.",
                action=ActionType.CALL_AGENT,
                agent_call=AgentCall(
                    agent_name="AttendanceAgent",
                    method="take_attendance",
                    params=extracted,
                ),
            )
        if intent.name == "paper_check":
            if not extracted:
                return CentralAgentResponse(
                    message_to_teacher="Please provide class, subject, PDF paths, and optional marking rules/model answers.",
                    action=ActionType.ASK_INPUT,
                )
            return CentralAgentResponse(
                message_to_teacher="Checking papers now.",
                action=ActionType.CALL_AGENT,
                agent_call=AgentCall(
                    agent_name="PaperCheckingAgent",
                    method="check_papers",
                    params=extracted,
                ),
            )
        if intent.name == "data_management":
            if not extracted:
                return CentralAgentResponse(
                    message_to_teacher="Please provide class, section, and list of new student names.",
                    action=ActionType.ASK_INPUT,
                )
            return CentralAgentResponse(
                message_to_teacher="Preparing student updates.",
                action=ActionType.CALL_AGENT,
                agent_call=AgentCall(
                    agent_name="FolderAgent",
                    method="prepare_add_students",
                    params=extracted,
                ),
            )
        if intent.name == "government_query":
            return CentralAgentResponse(
                message_to_teacher="Routing your policy query to the Government/Education Agent.",
                action=ActionType.CALL_AGENT,
                agent_call=AgentCall(
                    agent_name="GovernmentAgent",
                    method="answer_query",
                    params=intent.params,
                ),
            )
        return CentralAgentResponse(
            message_to_teacher="I need more details to proceed. Please clarify your request.",
            action=ActionType.ASK_INPUT,
        )

    def build_confirmation(self, summary: str) -> CentralAgentResponse:
        return CentralAgentResponse(
            message_to_teacher=f"{summary} Do you want to save it?",
            action=ActionType.PRESENT_RESULT,
        )
