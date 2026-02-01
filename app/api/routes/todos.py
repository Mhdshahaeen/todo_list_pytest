from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.crud.todo import create_todo, delete_todo, get_todo, list_todos, update_todo
from app.db import get_db
from app.models.user import User
from app.schemas.todo import TodoCreate, TodoOut, TodoUpdate

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post("", response_model=TodoOut, status_code=201)
def create_todo_endpoint(
    payload: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return create_todo(db, owner_id=current_user.id, title=payload.title, description=payload.description)


@router.get("", response_model=list[TodoOut])
def list_todos_endpoint(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_todos(db, owner_id=current_user.id, skip=skip, limit=limit)


@router.get("/{todo_id}", response_model=TodoOut)
def get_todo_endpoint(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    todo = get_todo(db, todo_id=todo_id, owner_id=current_user.id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.patch("/{todo_id}", response_model=TodoOut)
def update_todo_endpoint(
    todo_id: int,
    payload: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    todo = get_todo(db, todo_id=todo_id, owner_id=current_user.id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    return update_todo(
        db,
        todo,
        title=payload.title,
        description=payload.description,
        is_done=payload.is_done,
    )


@router.delete("/{todo_id}", status_code=204)
def delete_todo_endpoint(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    todo = get_todo(db, todo_id=todo_id, owner_id=current_user.id)
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    delete_todo(db, todo)
    return None
