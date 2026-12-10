#esto va a ser lo que conecte todo entre si
from modelo.entidades import (
    Usuario,
    Cliente,
    Administrador,
    Producto,
    Catalogo,
    Pedido,
    DetallePedido,
    Inventario,
)
from persistencia import base_datos
from datetime import datetime
from vista import pantallas

def menu_principal():
    while True:
        opcion = pantallas.menu_principal()

        if opcion == "1":
            registrarse()

        elif opcion == "2":
            iniciar_sesion()

        elif opcion == "3":
            pantallas.mostrar_mensaje(
                "Gracias por utilizar el sistema."
            )
            break

        else:
            pantallas.mostrar_mensaje(
                "Opción inválida. Intente nuevamente."
            )


def registrarse():
    nombre, mail, contrasena = pantallas.pedir_datos_registro()

    if not nombre or not mail:
        pantallas.mostrar_mensaje(
            "El nombre y el mail no pueden estar vacíos."
        )
        return

    for usuario in Usuario.usuarios:
        if usuario.mail.lower() == mail.lower():
            pantallas.mostrar_mensaje(
                "Este mail ya está registrado."
            )
            return

    if len(contrasena) < 8:
        pantallas.mostrar_mensaje(
            "La contraseña debe tener al menos 8 caracteres."
        )
        return

    id_usuario = base_datos.guardar_usuario(
        nombre,
        mail,
        contrasena,
        "cliente",
    )

    if id_usuario is None:
        pantallas.mostrar_mensaje(
            "Ese mail ya está registrado."
        )
        return

    nuevo_cliente = Cliente(nombre, mail, contrasena)
    nuevo_cliente.id_usuario = id_usuario
    Usuario.usuarios.append(nuevo_cliente)

    pantallas.mostrar_mensaje(
        "¡Cliente registrado correctamente!"
    )

def iniciar_sesion():
    if Usuario.usuario_actual is not None:
        pantallas.mostrar_mensaje(
            f"Ya hay una sesión activa "
            f"({Usuario.usuario_actual.nombre})."
        )
        return

    mail, contrasena = pantallas.pedir_credenciales()

    for usuario in Usuario.usuarios:
        if (
            usuario.mail.lower() == mail.lower()
            and usuario.contrasena == contrasena
        ):
            Usuario.usuario_actual = usuario

            pantallas.mostrar_mensaje(
                f"¡Bienvenido/a {usuario.nombre}! "
                "Sesión iniciada correctamente."
            )

            if isinstance(usuario, Administrador):
                menu_administrador()
            else:
                menu_cliente()

            return

    pantallas.mostrar_mensaje(
        "Mail o contraseña incorrectos."
    )


def cerrar_sesion():
    if Usuario.usuario_actual is None:
        pantallas.mostrar_mensaje(
            "No hay ninguna sesión activa."
        )
        return

    pantallas.mostrar_mensaje(
        f"Hasta luego, {Usuario.usuario_actual.nombre}."
    )

    Usuario.usuario_actual = None


def menu_cliente():
    cliente = Usuario.usuario_actual

    while True:
        opcion = pantallas.menu_cliente(cliente.nombre)

        if opcion == "1":
            productos = Catalogo.mostrar_catalogo()
            pantallas.mostrar_catalogo(productos)

        elif opcion == "2":
            crear_pedido(cliente)

        elif opcion == "3":
            pantallas.mostrar_historial(cliente.pedidos)

        elif opcion == "4":
            pedido = seleccionar_pedido(cliente)

            if pedido is not None:
                pantallas.mostrar_detalle_pedido(pedido)
        elif opcion == "5":
         pedido = seleccionar_pedido(cliente)

         if pedido is not None:
          estado_anterior = pedido.estado
          stocks_anteriores = {
            detalle.producto.id_producto: detalle.producto.stock
            for detalle in pedido.detalles
            }

         if pedido.cancelar_pedido():
              stocks_actuales = [
                (
                    detalle.producto.id_producto,
                    detalle.producto.stock,
                )
                for detalle in pedido.detalles
            ]

              guardado = base_datos.actualizar_pedido_cancelado(
                pedido.id_pedido,
                stocks_actuales,
            )

              if guardado:
                pantallas.mostrar_mensaje(
                    "Pedido cancelado correctamente."
                )
              else:
                pedido.estado = estado_anterior

                for detalle in pedido.detalles:
                    detalle.producto.stock = stocks_anteriores[
                        detalle.producto.id_producto
                    ]

                pantallas.mostrar_mensaje(
                    "No se pudo guardar la cancelación. "
                    "Se restauraron los datos en memoria."
                )
         else:
            pantallas.mostrar_mensaje(
                "No se pudo cancelar el pedido."
            )
       
        elif opcion == "6":
            cerrar_sesion()
            break

        else:
            pantallas.mostrar_mensaje(
                "Opción inválida. Intente nuevamente."
            )

def crear_pedido(cliente):
    nuevo_pedido = Pedido(cliente)
    cliente.pedidos.append(nuevo_pedido)

    pantallas.mostrar_mensaje(
        f"\nSe creó el pedido pendiente N° {nuevo_pedido.id_pedido}."
    )

    while True:
        productos = Catalogo.mostrar_catalogo()
        pantallas.mostrar_catalogo(productos)

        if not productos:
            nuevo_pedido.cancelar_pedido()

            if not persistir_pedido(nuevo_pedido):
                cliente.pedidos.remove(nuevo_pedido)
                pantallas.mostrar_mensaje(
                    "No se pudo guardar el pedido en la base."
                )

            pantallas.mostrar_mensaje(
                "No hay productos para agregar."
            )
            return

        entrada_id = pantallas.pedir_id_producto(
            "Ingrese el ID del producto (0 para terminar): "
        )

        if entrada_id == "0":
            break

        try:
            id_producto = int(entrada_id)
        except ValueError:
            pantallas.mostrar_mensaje(
                "Debe ingresar un ID numérico."
            )
            continue

        producto_encontrado = None

        for producto in Producto.productos:
            if producto.id_producto == id_producto:
                producto_encontrado = producto
                break

        if producto_encontrado is None:
            pantallas.mostrar_mensaje(
                "No se encontró un producto con ese ID."
            )
            continue

        entrada_cantidad = pantallas.pedir_cantidad(
            "Ingrese la cantidad: "
        )

        try:
            cantidad = int(entrada_cantidad)
        except ValueError:
            pantallas.mostrar_mensaje(
                "La cantidad debe ser un número entero."
            )
            continue

        resultado = nuevo_pedido.agregar_producto(
            producto_encontrado,
            cantidad,
        )

        if resultado:
            pantallas.mostrar_mensaje(
                "Producto agregado o cantidad actualizada."
            )
        else:
            pantallas.mostrar_mensaje(
                "No se pudo agregar el producto. "
                "Verifique la cantidad y el stock."
            )

    if not nuevo_pedido.detalles:
        nuevo_pedido.cancelar_pedido()

        if not persistir_pedido(nuevo_pedido):
            cliente.pedidos.remove(nuevo_pedido)
            pantallas.mostrar_mensaje(
                "No se pudo guardar el pedido en la base."
            )

        pantallas.mostrar_mensaje(
            "No se realizó ningún pedido."
        )
        return

    pantallas.mostrar_detalle_pedido(nuevo_pedido)
    confirmar = pantallas.pedir_confirmacion_pedido()

    if confirmar == "si":
        if nuevo_pedido.confirmar_pedido():
            if not persistir_pedido(nuevo_pedido):
                nuevo_pedido.cancelar_pedido()
                cliente.pedidos.remove(nuevo_pedido)
                pantallas.mostrar_mensaje(
                    "No se pudo guardar el pedido. "
                    "Se restauró el stock."
                )
                return

            pantallas.mostrar_mensaje(
                f"\nPedido {nuevo_pedido.id_pedido} "
                "confirmado correctamente."
            )
            pantallas.mostrar_mensaje(
                f"Total: ${nuevo_pedido.total:.2f}"
            )
        else:
            nuevo_pedido.cancelar_pedido()

            if not persistir_pedido(nuevo_pedido):
                cliente.pedidos.remove(nuevo_pedido)
                pantallas.mostrar_mensaje(
                    "No se pudo guardar el pedido en la base."
                )
                return

            pantallas.mostrar_mensaje(
                "No se pudo confirmar el pedido. "
                "El pedido fue cancelado."
            )
    else:
        nuevo_pedido.cancelar_pedido()

        if not persistir_pedido(nuevo_pedido):
            cliente.pedidos.remove(nuevo_pedido)
            pantallas.mostrar_mensaje(
                "No se pudo guardar el pedido en la base."
            )
            return

        pantallas.mostrar_mensaje(
            "El pedido fue cancelado."
        )


def seleccionar_pedido(cliente):
    if not cliente.pedidos:
        pantallas.mostrar_mensaje(
            "No tiene pedidos registrados."
        )
        return None

    pantallas.mostrar_historial(cliente.pedidos)

    entrada_id = pantallas.pedir_id_pedido()

    try:
        id_buscado = int(entrada_id)

    except ValueError:
        pantallas.mostrar_mensaje(
            "Debe ingresar un número válido."
        )
        return None

    for pedido in cliente.pedidos:
        if pedido.id_pedido == id_buscado:
            return pedido

    pantallas.mostrar_mensaje(
        "No se encontró ese pedido en su historial."
    )

    return None

def menu_administrador():
    administrador = Usuario.usuario_actual

    while True:
        opcion = pantallas.menu_administrador(
            administrador.nombre
        )

        if opcion == "1":
            agregar_producto()

        elif opcion == "2":
            producto = buscar_producto()

            if producto is not None:
                actualizar_producto(producto)

        elif opcion == "3":
            pantallas.mostrar_inventario(Producto.productos)

        elif opcion == "4":
            cerrar_sesion()
            break

        else:
            pantallas.mostrar_mensaje(
                "Opción inválida. Intente nuevamente."
            )


def agregar_producto():
    nombrep = pantallas.pedir_nombre_producto()

    if not nombrep:
        pantallas.mostrar_mensaje(
            "El nombre no puede estar vacío."
        )
        return

    for producto in Producto.productos:
        if producto.nombrep.lower() == nombrep.lower():
            pantallas.mostrar_mensaje(
                "Este producto ya existe."
            )

            opcion = pantallas.pedir_opcion_actualizar_existente()

            if opcion == "si":
                actualizar_producto(producto)

            return

    precio_entrada, stock_entrada = pantallas.pedir_datos_producto()

    try:
        precio = float(precio_entrada)
        stock = int(stock_entrada)

        if precio < 0 or stock < 0:
            pantallas.mostrar_mensaje(
                "El precio y el stock no pueden ser negativos."
            )
            return

    except ValueError:
        pantallas.mostrar_mensaje(
            "Ingrese un precio y un stock válidos."
        )
        return

    id_producto = base_datos.guardar_producto(
        nombrep,
        precio,
        stock,
    )

    if id_producto is None:
        pantallas.mostrar_mensaje(
            "No se pudo guardar el producto. Puede que ya exista."
        )
        return

    nuevo_producto = Producto(nombrep, precio, stock)
    nuevo_producto.id_producto = id_producto
    Producto.productos.append(nuevo_producto)

    pantallas.mostrar_mensaje(
        "Producto agregado correctamente."
    )

def buscar_producto():
    if not Producto.productos:
        pantallas.mostrar_mensaje(
            "No hay productos registrados."
        )
        return None

    entrada_id = pantallas.pedir_id_producto()

    try:
        id_buscado = int(entrada_id)

    except ValueError:
        pantallas.mostrar_mensaje(
            "Debe ingresar un ID numérico."
        )
        return None

    for producto in Producto.productos:
        if producto.id_producto == id_buscado:
            return producto

    pantallas.mostrar_mensaje(
        "Producto no encontrado."
    )

    return None

def actualizar_producto(producto):
    opcion = pantallas.menu_actualizar_producto(producto)
    precio_anterior = producto.precio
    stock_anterior = producto.stock

    try:
        if opcion == "1":
            precio = float(pantallas.pedir_nuevo_precio())

            if precio < 0:
                pantallas.mostrar_mensaje(
                    "El precio no puede ser negativo."
                )
                return

            producto.precio = precio
            mensaje_exito = "Precio actualizado correctamente."

        elif opcion == "2":
            cantidad = int(
                pantallas.pedir_nuevo_stock(
                    "Cantidad que desea agregar: "
                )
            )

            if not Inventario.aumentar_stock(producto, cantidad):
                pantallas.mostrar_mensaje(
                    "La cantidad debe ser mayor que cero."
                )
                return

            mensaje_exito = "Stock actualizado correctamente."

        elif opcion == "3":
            cantidad = int(
                pantallas.pedir_nuevo_stock(
                    "Cantidad que desea descontar: "
                )
            )

            if not Inventario.descontar_stock(producto, cantidad):
                pantallas.mostrar_mensaje(
                    "No se pudo descontar el stock. "
                    "Verifique la cantidad y el stock disponible."
                )
                return

            mensaje_exito = "Stock actualizado correctamente."

        elif opcion == "4":
            stock = int(
                pantallas.pedir_nuevo_stock(
                    "Ingrese el nuevo stock total: "
                )
            )

            if stock < 0:
                pantallas.mostrar_mensaje(
                    "El stock no puede ser negativo."
                )
                return

            producto.stock = stock
            mensaje_exito = "Stock reemplazado correctamente."

        else:
            pantallas.mostrar_mensaje("Opción no válida.")
            return

        guardado = base_datos.actualizar_producto(
            producto.id_producto,
            producto.precio,
            producto.stock,
        )

        if not guardado:
            producto.precio = precio_anterior
            producto.stock = stock_anterior
            pantallas.mostrar_mensaje(
                "No se pudieron guardar los cambios en la base."
            )
            return

        pantallas.mostrar_mensaje(mensaje_exito)

    except ValueError:
        pantallas.mostrar_mensaje(
            "Debe ingresar un valor numérico válido."
        )

def cargar_usuarios():

    Usuario.usuarios.clear()
    Usuario.contador_usuarios = 1

    filas = base_datos.listar_usuarios()

    for id_usuario, nombre, mail, contrasena, tipo in filas:
        if tipo == "administrador":
            usuario = Administrador(nombre, mail, contrasena)
        else:
            usuario = Cliente(nombre, mail, contrasena)

        usuario.id_usuario = id_usuario
        Usuario.usuarios.append(usuario)

    if filas:
        Usuario.contador_usuarios = max(
            fila[0] for fila in filas
        ) + 1

def cargar_pedidos():
    for cliente in Usuario.usuarios:
        if isinstance(cliente, Cliente):
            cliente.pedidos.clear()

    Pedido.contador_P = 1
    DetallePedido.contador_D = 1

    filas = base_datos.listar_pedidos()
    ids_pedidos = []
    ids_detalles = []

    for (
        id_pedido,
        cliente_id,
        fecha,
        estado,
        total,
        detalles,
    ) in filas:
        cliente = next(
            (
                usuario
                for usuario in Usuario.usuarios
                if usuario.id_usuario == cliente_id
                and isinstance(usuario, Cliente)
            ),
            None,
        )

        if cliente is None:
            continue

        pedido = Pedido(cliente)
        pedido.id_pedido = id_pedido
        pedido.fecha = datetime.fromisoformat(fecha)
        pedido.estado = estado
        pedido.total = total

        for id_detalle, producto_id, cantidad, precio_unitario in detalles:
            producto = next(
                (
                    producto
                    for producto in Producto.productos
                    if producto.id_producto == producto_id
                ),
                None,
            )

            if producto is None:
                continue

            detalle = DetallePedido(producto, cantidad)
            detalle.id_detalle = id_detalle
            detalle.precio_unitario = precio_unitario
            pedido.detalles.append(detalle)
            ids_detalles.append(id_detalle)

        cliente.pedidos.append(pedido)
        ids_pedidos.append(id_pedido)

    if ids_pedidos:
        Pedido.contador_P = max(ids_pedidos) + 1

    if ids_detalles:
        DetallePedido.contador_D = max(ids_detalles) + 1

def cargar_productos():
    Producto.productos.clear()
    Producto.contador_id = 1

    filas = base_datos.listar_productos()

    for id_producto, nombrep, precio, stock in filas:
        producto = Producto(nombrep, precio, stock)
        producto.id_producto = id_producto
        Producto.productos.append(producto)

    if filas:
        Producto.contador_id = max(
            fila[0] for fila in filas
        ) + 1

def persistir_pedido(pedido):
    detalles = [
        (
            detalle.producto.id_producto,
            detalle.cantidad,
            detalle.precio_unitario,
        )
        for detalle in pedido.detalles
    ]

    stocks = [
        (detalle.producto.id_producto, detalle.producto.stock)
        for detalle in pedido.detalles
    ]

    id_pedido = base_datos.guardar_pedido(
        pedido.cliente.id_usuario,
        pedido.fecha.isoformat(sep=" ", timespec="seconds"),
        pedido.estado,
        pedido.total,
        detalles,
        stocks,
    )

    if id_pedido is None:
        return False

    pedido.id_pedido = id_pedido
    Pedido.contador_P = max(Pedido.contador_P, id_pedido + 1)
    return True
        
if not any( #comprueba si hay un admin en la lista
    isinstance(usuario, Administrador)
    for usuario in Usuario.usuarios #si no hay lo agrega a usuario.usuarios
):
    Usuario.usuarios.append(
        Administrador("Administrador", "admin@poo.com", "admin1234")
    )
