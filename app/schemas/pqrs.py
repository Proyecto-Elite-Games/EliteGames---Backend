from datetime import datetime
from pydantic import BaseModel, Field


class PQRSCrearRequest(BaseModel):
    tipo: str = Field(default="Petición", min_length=1, max_length=40)
    asunto: str = Field(..., min_length=1, max_length=150)
    mensaje: str = Field(default="", max_length=500)
    prioridad: str | None = Field(default="media", max_length=20)


class PQRSResponderRequest(BaseModel):
    respuesta: str | None = Field(default=None, max_length=500)
    respuesta_admin: str | None = Field(default=None, max_length=500)
    estado: str | None = Field(default="resuelto", max_length=20)

    def obtener_texto(self) -> str:
        texto = (self.respuesta_admin or self.respuesta or "").strip()
        return texto[:500]


class PQRSResponse(BaseModel):
    id: int
    idPQRS: int
    nroRadicado: str
    idUsuario: int
    usuario_id: int
    usuario_nombre: str
    tipo: str
    asunto: str
    mensaje: str = ""
    estado: str | None = "abierto"
    prioridad: str | None = "media"
    fecha: datetime | None = None
    fecha_creacion: datetime | None = None
    respuesta_admin: str | None = None
    fecha_respuesta: datetime | None = None
    respondido_por: str | None = None

    class Config:
        from_attributes = True