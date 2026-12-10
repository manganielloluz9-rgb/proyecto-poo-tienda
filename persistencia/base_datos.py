from pathlib import Path
import sqlite3


RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_BD = RUTA_BASE / "tienda.db"


def conectar():
    conexion = sqlite3.connect(RUTA_BD)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar_base_datos():
    conexion = conectar()

    try:
        conexion.executescript("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                mail TEXT NOT NULL UNIQUE COLLATE NOCASE,
                contrasena TEXT NOT NULL,
                tipo TEXT NOT NULL
                    CHECK (tipo IN ('cliente', 'administrador'))
            );

            CREATE TABLE IF NOT EXISTS productos (
                id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
                nombrep TEXT NOT NULL UNIQUE COLLATE NOCASE,
                precio REAL NOT NULL CHECK (precio >= 0),
                stock INTEGER NOT NULL CHECK (stock >= 0)
            );

            CREATE TABLE IF NOT EXISTS pedidos (
                id_pedido INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                estado TEXT NOT NULL,
                total REAL NOT NULL DEFAULT 0,
                FOREIGN KEY (cliente_id)
                    REFERENCES usuarios(id_usuario)
            );

            CREATE TABLE IF NOT EXISTS detalles_pedido (
                id_detalle INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,
                cantidad INTEGER NOT NULL CHECK (cantidad > 0),
                precio_unitario REAL NOT NULL CHECK (precio_unitario >= 0),
                FOREIGN KEY (pedido_id)
                    REFERENCES pedidos(id_pedido),
                FOREIGN KEY (producto_id)
                    REFERENCES productos(id_producto),
                UNIQUE (pedido_id, producto_id)
            );
        """)

        conexion.commit()
    finally:
        conexion.close()
    
def guardar_usuario(nombre, mail, contrasena, tipo):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            INSERT INTO usuarios (nombre, mail, contrasena, tipo)
            VALUES (?, ?, ?, ?)
            """,
            (nombre, mail, contrasena, tipo),
        )
        conexion.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conexion.close()


def buscar_usuario_por_mail(mail):

    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            SELECT id_usuario, nombre, mail, contrasena, tipo
            FROM usuarios
            WHERE mail = ?
            """,
            (mail,),
        )
        return cursor.fetchone()
    finally:
        conexion.close()

def listar_usuarios():
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            SELECT id_usuario, nombre, mail, contrasena, tipo
            FROM usuarios
            ORDER BY id_usuario
            """
        )
        return cursor.fetchall()
    finally:
        conexion.close()

def guardar_producto(nombrep, precio, stock):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            INSERT INTO productos (nombrep, precio, stock)
            VALUES (?, ?, ?)
            """,
            (nombrep, precio, stock),
        )
        conexion.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conexion.close()


def listar_productos():
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            SELECT id_producto, nombrep, precio, stock
            FROM productos
            ORDER BY id_producto
            """
        )
        return cursor.fetchall()
    finally:
        conexion.close()

def asegurar_administrador_inicial():

    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            SELECT id_usuario
            FROM usuarios
            WHERE tipo = 'administrador'
            LIMIT 1
            """
        )

        if cursor.fetchone() is None:
            conexion.execute(
                """
                INSERT INTO usuarios (nombre, mail, contrasena, tipo)
                VALUES (?, ?, ?, ?)
                """,
                (
                    "Administrador",
                    "admin@poo.com",
                    "admin1234",
                    "administrador",
                ),
            )

        conexion.commit()
    finally:
        conexion.close()

def actualizar_producto(id_producto, precio, stock):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            UPDATE productos
            SET precio = ?, stock = ?
            WHERE id_producto = ?
            """,
            (precio, stock, id_producto),
        )
        conexion.commit()
        return cursor.rowcount > 0
    finally:
        conexion.close()

def guardar_pedido(
        
    cliente_id,
    fecha,
    estado,
    total,
    detalles,
    stocks,
):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            INSERT INTO pedidos (cliente_id, fecha, estado, total)
            VALUES (?, ?, ?, ?)
            """,
            (cliente_id, fecha, estado, total),
        )
        id_pedido = cursor.lastrowid

        for producto_id, cantidad, precio_unitario in detalles:
            conexion.execute(
                """
                INSERT INTO detalles_pedido
                    (pedido_id, producto_id, cantidad, precio_unitario)
                VALUES (?, ?, ?, ?)
                """,
                (
                    id_pedido,
                    producto_id,
                    cantidad,
                    precio_unitario,
                ),
            )

        if estado == "Confirmado":
            for producto_id, stock in stocks:
                conexion.execute(
                    """
                    UPDATE productos
                    SET stock = ?
                    WHERE id_producto = ?
                    """,
                    (stock, producto_id),
                )

        conexion.commit()
        return id_pedido

    except sqlite3.Error:
        conexion.rollback()
        return None

    finally:
        conexion.close()

def actualizar_pedido_cancelado(id_pedido, stocks):
    conexion = conectar()

    try:
        cursor = conexion.execute(
            """
            UPDATE pedidos
            SET estado = 'Cancelado'
            WHERE id_pedido = ? AND estado = 'Confirmado'
            """,
            (id_pedido,),
        )

        if cursor.rowcount == 0:
            conexion.rollback()
            return False

        for producto_id, stock in stocks:
            cursor = conexion.execute(
                """
                UPDATE productos
                SET stock = ?
                WHERE id_producto = ?
                """,
                (stock, producto_id),
            )

            if cursor.rowcount == 0:
                raise sqlite3.IntegrityError(
                    "No se encontró un producto del pedido."
                )

        conexion.commit()
        return True

    except sqlite3.Error:
        conexion.rollback()
        return False

    finally:
        conexion.close()

def listar_pedidos():
    conexion = conectar()

    try:
        filas_pedidos = conexion.execute(
            """
            SELECT id_pedido, cliente_id, fecha, estado, total
            FROM pedidos
            ORDER BY id_pedido
            """
        ).fetchall()

        pedidos = []

        for id_pedido, cliente_id, fecha, estado, total in filas_pedidos:
            detalles = conexion.execute(
                """
                SELECT id_detalle, producto_id, cantidad, precio_unitario
                FROM detalles_pedido
                WHERE pedido_id = ?
                ORDER BY id_detalle
                """,
                (id_pedido,),
            ).fetchall()

            pedidos.append(
                (
                    id_pedido,
                    cliente_id,
                    fecha,
                    estado,
                    total,
                    detalles,
                )
            )

        return pedidos
    finally:
        conexion.close()



