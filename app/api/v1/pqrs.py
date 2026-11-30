from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.infrastructure.database.session import get_db
from app.models.user import User
from app.schemas.pqrs import (
    PQRSCrearRequest,
    PQRSResponderRequest,
    PQRSResponse,
)
from app.services.pqrs_service import PQRSError, PQRSService

router = APIRouter(
    prefix="/pqrs",
    tags=["PQRS"],
)


@router.post("", response_model=PQRSResponse, status_code=status.HTTP_201_CREATED)
def crear_pqrs(
    data: PQRSCrearRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """E-031: Crea un ticket PQRS asociado al usuario autenticado."""
    try:
        return PQRSService.crear_pqrs(db=db, current_user=current_user, data=data)
    except PQRSError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.get("", response_model=list[PQRSResponse], status_code=status.HTTP_200_OK)
def listar_pqrs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """E-032: Devuelve las PQRS del usuario autenticado (o todas si es administrador)."""
    try:
        return PQRSService.listar_pqrs(db=db, current_user=current_user)
    except PQRSError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.get("/{pqrs_id}", response_model=PQRSResponse, status_code=status.HTTP_200_OK)
def obtener_pqrs(
    pqrs_id: int = Path(..., gt=0, description="ID de la PQRS"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """E-033: Consulta el detalle de una PQRS (solo dueño o administrador)."""
    try:
        return PQRSService.obtener_pqrs(
            db=db, current_user=current_user, pqrs_id=pqrs_id
        )
    except PQRSError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)


@router.post(
    "/{pqrs_id}/responder",
    response_model=PQRSResponse,
    status_code=status.HTTP_200_OK,
)
def responder_pqrs(
    data: PQRSResponderRequest,
    pqrs_id: int = Path(..., gt=0, description="ID de la PQRS"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Registra o actualiza la respuesta del administrador a una PQRS."""
    try:
        return PQRSService.responder_pqrs(
            db=db,
            current_user=current_user,
            pqrs_id=pqrs_id,
            data=data,
        )
    except PQRSError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)