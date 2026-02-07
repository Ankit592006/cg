from __future__ import annotations

from fastapi import FastAPI, HTTPException

from app.agents.attendance_agent import AttendanceAgent
from app.agents.central_agent import CentralAgent
from app.agents.folder_agent import FolderAgent
from app.agents.government_agent import GovernmentAgent
from app.agents.paper_checking_agent import PaperCheckingAgent
from app.models import (
    ActionType,
    CommandRequest,
    ConfirmationRequest,
    ConfirmationResponse,
    CentralAgentResponse,
    PendingAction,
)
from app.store import STORE

app = FastAPI(title="Teacher Work Automation System (TWAS)")

central_agent = CentralAgent()
folder_agent = FolderAgent()
attendance_agent = AttendanceAgent()
paper_checking_agent = PaperCheckingAgent()
government_agent = GovernmentAgent()


def load_roster(class_id: str, section: str) -> list[str]:
    paths = folder_agent.get_class_paths(class_id, section)
    roster_path = paths["class_dir"] / "roster.txt"
    if roster_path.exists():
        return roster_path.read_text(encoding="utf-8").splitlines()
    return []


@app.post("/command", response_model=CentralAgentResponse)
def command(req: CommandRequest) -> CentralAgentResponse:
    response = central_agent.build_response(req.message, extracted=req.extracted)
    if response.action != ActionType.CALL_AGENT or not response.agent_call:
        return response

    agent_call = response.agent_call
    if agent_call.agent_name == "GovernmentAgent":
        result = government_agent.answer_query(agent_call.params["query"])
        return CentralAgentResponse(
            message_to_teacher=result["answer"],
            action=ActionType.PRESENT_RESULT,
        )

    if agent_call.agent_name == "AttendanceAgent":
        class_id = agent_call.params.get("class_id")
        section = agent_call.params.get("section")
        image_paths = agent_call.params.get("image_paths", [])
        if not class_id or not section:
            return CentralAgentResponse(
                message_to_teacher="Class and section are required for attendance.",
                action=ActionType.ASK_INPUT,
            )
        students = load_roster(class_id, section)
        result = attendance_agent.take_attendance(students, image_paths)
        summary = (
            f"Attendance ready. Present: {len(result['present'])}, "
            f"Absent: {len(result['absent'])}."
        )
        STORE.set_pending(
            req.session_id,
            PendingAction(
                agent_name="AttendanceAgent",
                method="take_attendance",
                params={"class_id": class_id, "section": section},
                result=result,
                summary=summary,
            ),
        )
        return central_agent.build_confirmation(summary)

    if agent_call.agent_name == "PaperCheckingAgent":
        class_id = agent_call.params.get("class_id")
        section = agent_call.params.get("section")
        subject = agent_call.params.get("subject")
        pdf_paths = agent_call.params.get("pdf_paths", [])
        if not class_id or not section or not subject:
            return CentralAgentResponse(
                message_to_teacher="Class, section, and subject are required for paper checking.",
                action=ActionType.ASK_INPUT,
            )
        students = load_roster(class_id, section)
        result = paper_checking_agent.check_papers(
            students,
            pdf_paths,
            agent_call.params.get("marking_rules"),
            agent_call.params.get("model_answers"),
        )
        summary = f"Paper checking complete for {len(result['marks'])} students."
        STORE.set_pending(
            req.session_id,
            PendingAction(
                agent_name="PaperCheckingAgent",
                method="check_papers",
                params={
                    "class_id": class_id,
                    "section": section,
                    "subject": subject,
                },
                result=result,
                summary=summary,
            ),
        )
        return central_agent.build_confirmation(summary)

    if agent_call.agent_name == "FolderAgent" and agent_call.method == "prepare_add_students":
        class_id = agent_call.params.get("class_id")
        section = agent_call.params.get("section")
        students = agent_call.params.get("students", [])
        if not class_id or not section:
            return CentralAgentResponse(
                message_to_teacher="Class and section are required to add students.",
                action=ActionType.ASK_INPUT,
            )
        result = folder_agent.prepare_add_students(class_id, section, students)
        summary = f"Roster update ready for {len(result['students'])} students."
        STORE.set_pending(
            req.session_id,
            PendingAction(
                agent_name="FolderAgent",
                method="add_students",
                params={"class_id": class_id, "section": section, "students": students},
                result=result,
                summary=summary,
            ),
        )
        return central_agent.build_confirmation(summary)

    raise HTTPException(status_code=400, detail="Unsupported agent call")


@app.post("/confirm", response_model=ConfirmationResponse)
def confirm(req: ConfirmationRequest) -> ConfirmationResponse:
    pending = STORE.get_pending(req.session_id)
    if not pending:
        return ConfirmationResponse(message_to_teacher="No pending action to confirm.")
    if not req.confirm:
        STORE.clear_pending(req.session_id)
        return ConfirmationResponse(message_to_teacher="Action canceled. Nothing was saved.")

    if pending.agent_name == "AttendanceAgent":
        folder_agent.save_attendance(
            pending.params["class_id"],
            pending.params["section"],
            pending.result,
        )
    elif pending.agent_name == "PaperCheckingAgent":
        folder_agent.save_marks(
            pending.params["class_id"],
            pending.params["section"],
            pending.params["subject"],
            pending.result["marks"],
        )
    elif pending.agent_name == "FolderAgent" and pending.method == "add_students":
        folder_agent.add_students(
            pending.params["class_id"],
            pending.params["section"],
            pending.params["students"],
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported confirmation action")

    STORE.clear_pending(req.session_id)
    return ConfirmationResponse(message_to_teacher="Saved successfully.")
