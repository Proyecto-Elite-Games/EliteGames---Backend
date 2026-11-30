# scripts/seed.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

# (idCategoria, nombre)
CATEGORIAS = [
    (1, "Sandbox"),
    (2, "Acción"),
    (3, "Carreras"),
    (4, "Deportes"),
    (5, "Estrategia"),
    (6, "Aventura"),
]

# (idProveedor, razon_social, telefono, pais)
PROVEEDORES = [
    (1, "Elite Games Distribuidor", "3000000000", "Colombia"),
]

# (idJuego, nombre, descripcion, desarrollador, fecha_lanzamiento, imagen_url, idProveedor, idCategoria)
JUEGOS = [
    (5, "Forza Horizon 5", "Conduce en un mundo abierto ambientado en México", "PLAYGROUND GAMES", "2021-11-09", "https://res.cloudinary.com/ghoav03o/image/upload/forza.jpg", 1, 3),
    (6, "EA Sports FC 25", "Fútbol competitivo con modos carrera, clubes y más", "EA SPORTS", "2024-09-27", "https://res.cloudinary.com/ghoav03o/image/upload/fc25.jpg", 1, 4),
    (7, "Age of Empires IV", "Estrategia en tiempo real histórica con campañas", "RELIC ENTERTAINMENT", "2021-10-28", "https://res.cloudinary.com/ghoav03o/image/upload/aoe4.jpg", 1, 5),
    (8, "Hollow Knight", "Aventura de acción y plataformas en un reino subterráneo", "TEAM CHERRY", "2017-02-24", "https://res.cloudinary.com/ghoav03o/image/upload/hollow.jpg", 1, 6),
    (9, "Halo Infinite", "343 Industries · Precio: $179.900", "343 Industries", None, "https://res.cloudinary.com/ghoav03o/image/upload/halo.jpg", 1, 2),
    (10, "Grand Theft Auto VI", "Acción y aventura · Rockstar Games · Precio: $", "Acción y aventura / Rockstar Games", None, "https://res.cloudinary.com/ghoav03o/image/upload/gta6.jpg", 1, 2),
    (11, "Crash Bandicoot 4: It's About Time", "Plataformas / Toys for Bob · Precio: $149.900", "Plataformas / Toys for Bob", None, "https://res.cloudinary.com/ghoav03o/image/upload/crash4.jpg", 1, 2),
    (12, "Cuphead", "Run and gun / Studio MDHR · Precio: $89.900", "Run and gun / Studio MDHR", None, "https://res.cloudinary.com/ghoav03o/image/upload/cuphead.jpg", 1, 6),
    (13, "Call of Duty: Black Ops II", "Shooter / Treyarch · Precio: $199.900", "Shooter / Treyarch", None, "https://res.cloudinary.com/ghoav03o/image/upload/cod.jpg", 1, 2),
    (14, "Minecraft", "Sandbox / Mojang Studios · Precio: $119.900", "Sandbox / Mojang Studios", None, "https://res.cloudinary.com/ghoav03o/image/upload/minecraft.jpg", 1, 1),
]


def main():
    with engine.begin() as conn:
        # Categorías
        for id_, nombre in CATEGORIAS:
            conn.execute(
                text("""INSERT INTO categorias (idCategoria, nombre)
                        VALUES (:id, :nombre)
                        ON DUPLICATE KEY UPDATE idCategoria = idCategoria"""),
                {"id": id_, "nombre": nombre},
            )

        # Proveedores
        for id_, razon, tel, pais in PROVEEDORES:
            conn.execute(
                text("""INSERT INTO proveedores (idProveedor, razon_social, telefono, pais, activo)
                        VALUES (:id, :razon, :tel, :pais, 1)
                        ON DUPLICATE KEY UPDATE idProveedor = idProveedor"""),
                {"id": id_, "razon": razon, "tel": tel, "pais": pais},
            )

        # Juegos
        for j in JUEGOS:
            conn.execute(
                text("""INSERT INTO juegos
                        (idJuego, nombre, descripcion, desarrollador,
                         fecha_lanzamiento, imagen_url, idProveedor, idCategoria)
                        VALUES (:id, :nombre, :desc, :dev, :fecha, :img, :prov, :cat)
                        ON DUPLICATE KEY UPDATE idJuego = idJuego"""),
                dict(id=j[0], nombre=j[1], desc=j[2], dev=j[3],
                     fecha=j[4], img=j[5], prov=j[6], cat=j[7]),
            )

    print("✅ Datos insertados correctamente")


if __name__ == "__main__":
    main()