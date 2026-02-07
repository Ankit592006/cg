from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ActionType(str, Enum):
    ASK_INPUT = "ask_input"
    CALL_AGENT = "call_agent"
    PRESENT_RESULT = "present_result"


class AgentCall(BaseModel):
    agent_name: str
    method: str
    params: Dict[str, Any] = Field(default_factory=dict)


class CentralAgentResponse(BaseModel):
    message_to_teacher: str
    action: ActionType
    agent_call: Optional[AgentCall] = None


class TeacherMessage(BaseModel):
    session_id: str
    message: str


class CommandRequest(BaseModel):
    session_id: str
    message: str
    extracted: Optional[Dict[str, Any]] = None


class AgentResult(BaseModel):
    result: Dict[str, Any]
    summary: str


class ConfirmationRequest(BaseModel):
    session_id: str
    confirm: bool


class ConfirmationResponse(BaseModel):
    message_to_teacher: str


class PendingAction(BaseModel):
    agent_name: str
    method: str
    params: Dict[str, Any]
    result: Dict[str, Any]
    summary: str


class AttendanceRequest(BaseModel):
    class_id: str
    section: str
    image_paths: List[str]


class PaperCheckRequest(BaseModel):
    class_id: str
    subject: str
    pdf_paths: List[str]
    marking_rules: Optional[str] = None
    model_answers: Optional[str] = None


class DataManagementRequest(BaseModel):
    class_id: str
    section: str
    students: List[str]
