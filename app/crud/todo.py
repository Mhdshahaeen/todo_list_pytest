from sqlalchemy.orm import Session

from app.models.todo import Todo


def create_todo(db: Session, owner_id: int, title: str, description: str | None) -> Todo:
    todo = Todo(owner_id=owner_id, title=title, description=description)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


def get_todo(db: Session, todo_id: int, owner_id: int) -> Todo | None:
    return (
        db.query(Todo)
        .filter(Todo.id == todo_id, Todo.owner_id == owner_id)
        .first()
    )


def list_todos(db: Session, owner_id: int, skip: int = 0, limit: int = 50) -> list[Todo]:
    return (
        db.query(Todo)
        .filter(Todo.owner_id == owner_id)
        .order_by(Todo.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_todo(db: Session, todo: Todo, **fields) -> Todo:
    for key, value in fields.items():
        if value is not None:
            setattr(todo, key, value)
    db.commit()
    db.refresh(todo)
    return todo


def delete_todo(db: Session, todo: Todo) -> None:
    db.delete(todo)
    db.commit()
