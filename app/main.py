from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .schemas import Subtask, SubtaskCreate, SubtaskUpdate, Task, TaskCreate, TaskPriority, TaskStatus
from .service import complete_task, create_task, delete_task, get_task, list_tasks, reopen_task, update_task
from .service import add_subtask, delete_subtask, update_subtask


app = FastAPI(
    title="Codex Task Tracker API",
    description="A small task manager API used for Codex App lab exercises.",
    version="0.1.0",
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task])
def read_tasks(
    status: TaskStatus | None = Query(default=None),
    q: str | None = Query(
        default=None,
        min_length=1,
        description="Case-insensitive text search across title and description.",
    ),
    priority: TaskPriority | None = Query(default=None),
    sort: Literal["priority"] | None = Query(default=None),
) -> list[Task]:
    return list_tasks(status=status, q=q, priority=priority, sort=sort)


@app.get("/tasks/{task_id}", response_model=Task)
def read_task(task_id: int) -> Task:
    task = get_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks", response_model=Task, status_code=201)
def add_task(payload: TaskCreate) -> Task:
    return create_task(payload.model_dump())


@app.post("/tasks/{task_id}/complete", response_model=Task)
def complete_existing_task(task_id: int) -> Task:
    task = complete_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def edit_task(task_id: int, payload: TaskCreate) -> Task:
    task = update_task(task_id, payload.model_dump())
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks/{task_id}/reopen", response_model=Task)
def reopen_existing_task(task_id: int) -> Task:
    task = reopen_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_existing_task(task_id: int) -> Response:
    if not delete_task(task_id):
        raise HTTPException(status_code=404, detail="Task not found")
    return Response(status_code=204)


@app.post('/tasks/{task_id}/subtasks', response_model=Subtask, status_code=201)
def create_subtask(task_id: int, payload: SubtaskCreate) -> Subtask:
    subtask = add_subtask(task_id, payload.title)
    if subtask is None:
        raise HTTPException(status_code=404, detail='Task not found')
    return subtask


@app.patch('/tasks/{task_id}/subtasks/{subtask_id}', response_model=Subtask)
def edit_subtask(task_id: int, subtask_id: int, payload: SubtaskUpdate) -> Subtask:
    subtask = update_subtask(task_id, subtask_id, payload.done)
    if subtask is None:
        raise HTTPException(status_code=404, detail='Subtask not found')
    return subtask


@app.delete('/tasks/{task_id}/subtasks/{subtask_id}', status_code=204)
def remove_subtask(task_id: int, subtask_id: int) -> Response:
    if not delete_subtask(task_id, subtask_id):
        raise HTTPException(status_code=404, detail='Subtask not found')
    return Response(status_code=204)
