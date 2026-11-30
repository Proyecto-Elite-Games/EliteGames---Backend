from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.pqrs import Pqrs


class PQRSRepository:
    @staticmethod
    def crear(db: Session, pqrs: Pqrs) -> Pqrs:
        db.add(pqrs)
        db.flush()
        db.refresh(pqrs)
        return pqrs

    @staticmethod
    def listar_todas(db: Session) -> list[Pqrs]:
        stmt = select(Pqrs).order_by(desc(Pqrs.fecha_creacion), desc(Pqrs.idPQRS))
        return list(db.scalars(stmt).all())

    @staticmethod
    def listar_por_usuario(db: Session, id_usuario: int) -> list[Pqrs]:
        stmt = (
            select(Pqrs)
            .where(Pqrs.idUsuario == id_usuario)
            .order_by(desc(Pqrs.fecha_creacion), desc(Pqrs.idPQRS))
        )
        return list(db.scalars(stmt).all())

    @staticmethod
    def obtener_por_id(db: Session, pqrs_id: int) -> Pqrs | None:
        return db.get(Pqrs, pqrs_id)

    @staticmethod
    def guardar(db: Session, pqrs: Pqrs) -> Pqrs:
        db.add(pqrs)
        db.flush()
        db.refresh(pqrs)
        return pqrs