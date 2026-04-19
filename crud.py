from datetime import datetime
from typing import cast

from sqlalchemy.orm import Session

from models import *
from logger import get_logger

l = get_logger()


def check_forms(db: Session, user_id: int):
    return db.query(Form).where(Form.user_id == user_id).where(Form.status != 'rejected').count() != 0

def create_form(db: Session, user_id: int, name: str, age: int, bio: str, town: str | None, photo: str) -> Form:
    l.info('create form name=%s age=%s town=%s bio=%s photos=%s', name, age, town, bio, photo)
    form = Form(name=name, age=age, town=town, bio=bio, photo=photo, user_id=user_id)
    db.add(form)
    db.commit()
    db.refresh(form)
    l.info('created form id=%s', form.id)
    return form

def reject_form(db: Session, id: int) -> None:
    l.info('reject form id=%s', id)
    form = db.query(Form).where(Form.id == id).first()
    assert form
    form.status = 'rejected'
    db.commit()

def approve_form(db: Session, id: int) -> None:
    l.info('approve form id=%s', id)
    form = db.query(Form).where(Form.id == id).first()
    assert form
    form.status = 'approved'
    db.commit()

def fetch_form(db: Session, id: int) -> Form:
    l.info('fetch form id=%s', id)
    return db.query(Form).where(Form.id == id).first()