from math import ceil
from uuid import UUID
from fastapi import APIRouter, Depends, Query, Request
from app.api.deps import require_permission
from app.db.dependencies import get_db
from app.schemas.auth import UserRead
from app.schemas.common import PageMeta, PageResponse, SuccessResponse
from app.schemas.user import ResetPasswordRequest, UserCreate, UserUpdate
from app.services import user_service as svc

router = APIRouter(prefix="/users", tags=["Users"])
can_read = require_permission("user.read")
can_manage = require_permission("user.manage")
One = SuccessResponse[UserRead]

def _ip(request):
    return request.client.host if request.client else None

def _one(user):
    return SuccessResponse(data=UserRead.model_validate(user))

@router.get("", response_model=PageResponse[UserRead])
def list_users(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
               _=Depends(can_read), db=Depends(get_db)):
    users, total = svc.list_users(db, page, page_size)
    meta = PageMeta(page=page, page_size=page_size, total_items=total,
                    total_pages=ceil(total / page_size))
    return PageResponse(data=[UserRead.model_validate(u) for u in users], meta=meta)

@router.post("", status_code=201, response_model=One)
def create_user(payload: UserCreate, request: Request,
                actor=Depends(can_manage), db=Depends(get_db)):
    return _one(svc.create_user(db, payload, actor, _ip(request)))

@router.get("/{user_id}", response_model=One)
def get_user(user_id: UUID, _=Depends(can_read), db=Depends(get_db)):
    return _one(svc.get_user(db, user_id))

@router.patch("/{user_id}", response_model=One)
def update_user(user_id: UUID, payload: UserUpdate, request: Request,
                actor=Depends(can_manage), db=Depends(get_db)):
    return _one(svc.update_user(db, user_id, payload, actor, _ip(request)))

@router.post("/{user_id}/activate", response_model=One)
def activate(user_id: UUID, request: Request,
             actor=Depends(can_manage), db=Depends(get_db)):
    return _one(svc.set_active(db, user_id, True, actor, _ip(request)))

@router.post("/{user_id}/deactivate", response_model=One)
def deactivate(user_id: UUID, request: Request,
               actor=Depends(can_manage), db=Depends(get_db)):
    return _one(svc.set_active(db, user_id, False, actor, _ip(request)))

@router.post("/{user_id}/reset-password", status_code=204)
def reset_password(user_id: UUID, payload: ResetPasswordRequest, request: Request,
                   actor=Depends(can_manage), db=Depends(get_db)):
    svc.reset_password(db, user_id, payload.temporary_password, actor, _ip(request))
