# Teacher Work Automation System (TWAS)

TWAS is an AI-driven platform that automates repetitive teacher tasks while keeping all decisions under a Central Agent. This repository provides a FastAPI backend that follows the command → plan → execute → confirm → save loop.

## Architecture Summary

- **Central Agent (LLM stub)**: Plans and orchestrates only. It never reads files or saves data and always responds in structured JSON.
- **Worker Agents**: Rule-based agents that execute tasks (attendance, paper checking, file operations, policy queries).
- **Confirmation Gate**: No data is saved until the teacher confirms.

## Key Endpoints

### `POST /command`
Handles teacher messages and returns the Central Agent's response.

Request body:
```json
{
  "session_id": "session-123",
  "message": "Take attendance of class 10 section A",
  "extracted": {
    "class_id": "10",
    "section": "A",
    "image_paths": ["/path/to/photo.jpg"]
  }
}
```

### `POST /confirm`
Confirms or cancels a pending action.

Request body:
```json
{
  "session_id": "session-123",
  "confirm": true
}
```

## Running Locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Data Storage

Saved data is written under `data/`:
- `attendance/attendance.csv`
- `papers/marks_<subject>.csv`
- `roster.txt`
