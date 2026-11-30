from fastapi import FastAPI, Query, Path, status, HTTPException, Depends
from datetime import datetime, timezone
from data_models import TaskRecieve, Task, TaskPatch
from models import engine, User, TaskModel, Important, FilterTypes
from sqlmodel import Session, select
from typing import Optional
from typing_extensions import Annotated

from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from security import hash_password, check_password, create_token, open_token
from pydantic import BaseModel  
import os

api = FastAPI(version='1.0.0.1')
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token/")


class UserInput(BaseModel):
    username: str
    password: str




def get_task_or_404(id: int, session: Session):
    task = session.exec(select(TaskModel).where(TaskModel.id == id)).first()

    if task is None:
        raise HTTPException(status_code=404, detail='task not found 404')
    
    return task


def get_session():
    with Session(engine) as session:
        yield session


@api.get('/users/me')
def current_user(token: str = Depends(oauth2_scheme)):
    error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token yaroqsiz yoki muddati o'tgan",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    data = open_token(token)
    
    if data is None:
        raise error
    
    user_id = data.get("id")
    if user_id is None:
        raise error
    return {'id' : int(user_id), 'username' : data['username']}


@api.get('/')
def redirect():
    return {'docs' : 'http://127.0.0.1:8000/docs'}


@api.post("/token")
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], session: Session = Depends(get_session)):
    user_dict = session.exec(select(User).where(User.username == form_data.username)).first()
    if not user_dict:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    

    if not check_password(form_data.password, user_dict.password):
        return {'error' : 'password is incorrect!!!'}

    user_dict = dict(user_dict)
    return {"access_token": create_token(user_dict), "token_type": "bearer"}


@api.post('/register')
def register(form_data: UserInput, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == form_data.username)).first()
    if user:
        return {'error' : 'Like this username alrady in use!'}

    new_user = User(
        username = form_data.username,
        password = hash_password(form_data.password)
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)

    return form_data


@api.get('/tasks')
def get_tasks(filtr: Optional[FilterTypes] = None, session: Session = Depends(get_session), user: dict = Depends(current_user)):
    if filtr == 'new':
        tasks = session.exec(select(TaskModel).order_by(TaskModel.created_time.desc())).all()
    
    if filtr == 'old':
        tasks = session.exec(select(TaskModel).order_by(TaskModel.created_time)).all()

    if filtr == 'important':
        tasks = session.exec(select(TaskModel).where(TaskModel.important =='high')).all() + \
                session.exec(select(TaskModel).where(TaskModel.important =='medium')).all() + \
                session.exec(select(TaskModel).where(TaskModel.important =='low')).all()
    
    if filtr == 'done':
        tasks = session.exec(select(TaskModel).where(TaskModel.is_done == True)).all()
    
    if filtr == 'undone':
        tasks = session.exec(select(TaskModel).where(TaskModel.is_done == False)).all()
    

    if filtr is None:
        tasks = session.exec(select(TaskModel)).all()
    return tasks


@api.get('/tasks/{id}')
def get_task(id: int, session: Session = Depends(get_session), user: dict = Depends(current_user)) -> Task:
    task = get_task_or_404(id, session)

    return task


@api.post('/tasks', status_code=status.HTTP_201_CREATED)
def task_create(task: TaskRecieve, session: Session = Depends(get_session), user: dict = Depends(current_user)) -> Task:
    new = TaskModel(
        name = task.name,
        important = task.important,
        deadline = task.deadline,
        is_done = False,
        created_time = datetime.now(timezone.utc)
    )

    session.add(new)
    session.commit()
    session.refresh(new)

    return new


@api.patch('/tasks/{id}')
def task_patch(id: int, patch: TaskPatch, session: Session = Depends(get_session), user: dict = Depends(current_user)) -> Task:
    task = get_task_or_404(id, session)

    task.name = patch.name \
        if patch.name is not None else task.name
    task.important = patch.important \
        if patch.important is not None else task.important
    task.is_done = patch.is_done \
        if patch.is_done is not None else task.is_done
    task.deadline = patch.deadline \
        if patch.deadline is not None else task.deadline

    session.commit()
    session.refresh(task)

    return task


@api.patch('/tasks/{id}/done')
def task_done(id: int, session: Session = Depends(get_session), user: dict = Depends(current_user)):
    task = get_task_or_404(id, session)

    task.is_done = True

    session.commit()
    session.refresh(task)

    return task


@api.delete('/tasks/{id}', status_code=status.HTTP_204_NO_CONTENT)
def task_delete(id: int, session: Session = Depends(get_session), user: dict = Depends(current_user)):
    task = get_task_or_404(id, session)

    session.delete(task)
    session.commit()

    return None





