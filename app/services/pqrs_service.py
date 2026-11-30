from datetime import datetime, timezone
import unicodedata
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.pqrs import ESTADOS_PQRS, PRIORIDADES_PQRS, TIPOS_PQRS, Pqrs
from app.models.user import User
from app.models.usuario import Usuario
from app.repositories.pqrs_repository import PQRSRepository
from app.schemas.pqrs import PQRSCrearRequest, PQRSResponderRequest, PQRSResponse


class PQRSError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class PQRSService:
    _MAPA_TIPO_DISPLAY = {
        "peticion": "Petición",
        "queja": "Queja",
        "reclamo": "Reclamo",
        "sugerencia": "Sugerencia",
    }

    @staticmethod
    def _normalizar_texto(valor: str | None) -> str:
        if not valor:
            return ""
        sin_tildes = "".join(
            ch
            for ch in unicodedata.normalize("NFD", str(valor).strip().lower())
            if unicodedata.category(ch) != "Mn"
        )
        return sin_tildes

    @classmethod
    def _normalizar_tipo_bd(cls, tipo: str | None) -> str:
        limpio = cls._normalizar_texto(tipo)
        if limpio in TIPOS_PQRS:
            return limpio
        return "peticion"

    @classmethod
    def _tipo_a_display(cls, tipo_bd: str | None) -> str:
        limpio = cls._normalizar_texto(tipo_bd)
        return cls._MAPA_TIPO_DISPLAY.get(limpio, str(tipo_bd or "Petición"))

    @classmethod
    def _normalizar_prioridad_bd(cls, prioridad: str | None) -> str:
        limpio = cls._normalizar_texto(prioridad)
        if limpio in PRIORIDADES_PQRS:
            return limpio
        return "media"

    @staticmethod
    def _obtener_rol_upper(user: User) -> str:
        rol_raw = getattr(user, "role", None) or getattr(user, "rol", None)
        rol_val = rol_raw.value if hasattr(rol_raw, "value") else str(rol_raw or "")
        return rol_val.strip().upper()

    @staticmethod
    def es_admin(user: User) -> bool:
        rol = PQRSService._obtener_rol_upper(user)
        return (
            rol
            in {
                "ADMIN",
                "ADMINISTRADOR",
                "SUPER_ADMIN",
                "SUPERADMIN",
                "SOPORTE",
                "MODERADOR",
            }
            or "ADMIN" in rol
        )

    @staticmethod
    def _nombre_usuario(user: User, usuario_dominio: Usuario | None = None) -> str:
        if usuario_dominio is not None:
            nom_dom = " ".join(
                part
                for part in [
                    getattr(usuario_dominio, "nombre", None),
                    getattr(usuario_dominio, "apellido", None),
                ]
                if part
            ).strip()
            if nom_dom:
                return nom_dom

        nombre = getattr(user, "nombre", None)
        if nombre and str(nombre).strip():
            return str(nombre).strip()

        combinado = " ".join(
            part
            for part in [
                getattr(user, "first_name", None),
                getattr(user, "last_name", None),
            ]
            if part
        ).strip()
        return combinado or getattr(user, "email", None) or "Usuario"

    @staticmethod
    def resolver_id_usuario_dominio(
        db: Session, current_user: User, crear_si_no_existe: bool = True
    ) -> tuple[int, Usuario | None]:
        email = str(getattr(current_user, "email", "") or "").strip().lower()
        usuario = None
        if email:
            usuario = db.scalar(select(Usuario).where(Usuario.email == email))

        if usuario is None and crear_si_no_existe and email:
            usuario = Usuario(
                nombre=getattr(current_user, "first_name", None) or "Usuario",
                apellido=getattr(current_user, "last_name", None) or "",
                email=email,
                contrasena=getattr(current_user, "password_hash", None)
                or hash_password("Temporal123!"),
            )
            db.add(usuario)
            db.flush()

        if usuario is not None and getattr(usuario, "idUsuario", None) is not None:
            return int(usuario.idUsuario), usuario

        user_id = getattr(current_user, "id", None)
        if user_id is not None:
            return int(user_id), None

        raise PQRSError("Sesión no válida.", status_code=401)

    @staticmethod
    def _extraer_mensaje_bd(pqrs: Pqrs, mensaje_fallback: str = "") -> str:
        for attr in ("mensaje", "descripcion", "detalle", "contenido", "cuerpo", "texto"):
            val = getattr(pqrs, attr, None)
            if isinstance(val, str) and val.strip():
                return val.strip()[:500]
        return (mensaje_fallback or "").strip()[:500]

    @staticmethod
    def _serializar(
        pqrs: Pqrs,
        nombre_autor: str = "Usuario",
        mensaje_fallback: str = "",
    ) -> PQRSResponse:
        fecha_dt = pqrs.fecha_creacion
        mensaje_real = PQRSService._extraer_mensaje_bd(
            pqrs, mensaje_fallback=mensaje_fallback
        )
        return PQRSResponse(
            id=pqrs.idPQRS,
            idPQRS=pqrs.idPQRS,
            nroRadicado=pqrs.nroRadicado,
            idUsuario=pqrs.idUsuario,
            usuario_id=pqrs.idUsuario,
            usuario_nombre=nombre_autor,
            tipo=PQRSService._tipo_a_display(pqrs.tipo),
            asunto=pqrs.asunto,
            mensaje=mensaje_real,
            estado=pqrs.estado or "abierto",
            prioridad=pqrs.prioridad or "media",
            fecha=fecha_dt,
            fecha_creacion=fecha_dt,
            respuesta_admin=None,
            fecha_respuesta=None,
            respondido_por=None,
        )

    @staticmethod
    def crear_pqrs(
        db: Session, current_user: User, data: PQRSCrearRequest
    ) -> PQRSResponse:
        id_usuario, usuario_dom = PQRSService.resolver_id_usuario_dominio(
            db, current_user, crear_si_no_existe=True
        )
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)
        nro_radicado = f"PQRS-{ahora.strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"[:30]

        asunto_limpio = (data.asunto.strip() or data.mensaje.strip())[:150]
        if not asunto_limpio:
            raise PQRSError("El asunto es obligatorio.", status_code=400)

        mensaje_limpio = (data.mensaje or "").strip()[:500]
        campos_pqrs = {
            "nroRadicado": nro_radicado,
            "idUsuario": id_usuario,
            "tipo": PQRSService._normalizar_tipo_bd(data.tipo),
            "asunto": asunto_limpio,
            "estado": "abierto",
            "prioridad": PQRSService._normalizar_prioridad_bd(data.prioridad),
            "fecha_creacion": ahora,
        }

        columnas_modelo = getattr(Pqrs, "__table__", None)
        nombres_col = set(columnas_modelo.columns.keys()) if columnas_modelo is not None else set()
        for col_msg in ("mensaje", "descripcion", "detalle", "contenido", "cuerpo", "texto"):
            if col_msg in nombres_col:
                campos_pqrs[col_msg] = mensaje_limpio

        nueva = Pqrs(**campos_pqrs)

        creada = PQRSRepository.crear(db, nueva)
        db.commit()
        nombre_autor = PQRSService._nombre_usuario(current_user, usuario_dom)
        return PQRSService._serializar(
            creada,
            nombre_autor=nombre_autor,
            mensaje_fallback=mensaje_limpio,
        )

    @staticmethod
    def listar_pqrs(db: Session, current_user: User) -> list[PQRSResponse]:
        id_usuario, usuario_dom = PQRSService.resolver_id_usuario_dominio(
            db, current_user, crear_si_no_existe=False
        )

        if PQRSService.es_admin(current_user):
            items = PQRSRepository.listar_todas(db)
        else:
            items = PQRSRepository.listar_por_usuario(db, id_usuario=id_usuario)

        nombre_autor = PQRSService._nombre_usuario(current_user, usuario_dom)
        return [
            PQRSService._serializar(item, nombre_autor=nombre_autor)
            for item in items
        ]

    @staticmethod
    def obtener_pqrs(
        db: Session, current_user: User, pqrs_id: int
    ) -> PQRSResponse:
        id_usuario, usuario_dom = PQRSService.resolver_id_usuario_dominio(
            db, current_user, crear_si_no_existe=False
        )

        pqrs = PQRSRepository.obtener_por_id(db, pqrs_id)
        if pqrs is None:
            raise PQRSError("PQRS no encontrada.", status_code=404)

        es_dueno = int(pqrs.idUsuario) == int(id_usuario)
        if not PQRSService.es_admin(current_user) and not es_dueno:
            raise PQRSError(
                "No tienes permiso para ver esta PQRS.", status_code=403
            )

        nombre_autor = PQRSService._nombre_usuario(current_user, usuario_dom)
        return PQRSService._serializar(pqrs, nombre_autor=nombre_autor)

    @staticmethod
    def responder_pqrs(
        db: Session,
        current_user: User,
        pqrs_id: int,
        data: PQRSResponderRequest,
    ) -> PQRSResponse:
        if not PQRSService.es_admin(current_user):
            raise PQRSError(
                "Solo un administrador puede responder PQRS.", status_code=403
            )

        texto = data.obtener_texto()
        if not texto:
            raise PQRSError(
                "La respuesta no puede estar vacía.", status_code=400
            )

        pqrs = PQRSRepository.obtener_por_id(db, pqrs_id)
        if pqrs is None:
            raise PQRSError("PQRS no encontrada.", status_code=404)

        estado_solicitado = PQRSService._normalizar_texto(data.estado)
        if estado_solicitado in ESTADOS_PQRS:
            pqrs.estado = estado_solicitado
        else:
            pqrs.estado = "resuelto"

        actualizada = PQRSRepository.guardar(db, pqrs)
        db.commit()

        resp = PQRSService._serializar(actualizada)
        resp.respuesta_admin = texto
        resp.fecha_respuesta = datetime.now(timezone.utc).replace(tzinfo=None)
        resp.respondido_por = PQRSService._nombre_usuario(current_user)
        return resp