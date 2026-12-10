#en esta carpeta solo vamos a agregar todo lo que el usuario pueda ver:
#input()
#print()
#return
def menu_principal():
    print("""
========== MENU PRINCIPAL ==========
1. Registrarse como cliente
2. Iniciar sesión
3. Salir
====================================
""")
    return input("Seleccione una opción: ").strip() #strip() elimina caracteres especificos a los extremos


def menu_cliente(nombre):
    print(f"""
========== MENU CLIENTE ==========
Bienvenido/a {nombre}

1. Ver catálogo
2. Realizar un pedido
3. Consultar historial de pedidos
4. Consultar detalle de un pedido
5. Cancelar un pedido
6. Cerrar sesión
==================================
""")
    return input("Ingrese una opción: ").strip()


def menu_administrador(nombre):
    print(f"""
========== MENU ADMINISTRADOR ==========
Bienvenido/a {nombre}

1. Agregar producto
2. Modificar producto
3. Consultar inventario
4. Cerrar sesión
========================================
""")
    return input("Ingrese una opción: ").strip()


def mostrar_catalogo(productos):
    if not productos:
        print("\nNo hay productos disponibles por el momento.")
        return

    print("\n========== CATALOGO ==========")

    for producto in productos:
        print(
            f"ID: {producto.id_producto} | "
            f"Nombre: {producto.nombrep} | "
            f"Precio: ${producto.precio:.2f} | "
            "Disponibilidad: Disponible"
        )


def mostrar_inventario(productos):
    if not productos:
        print("No hay productos registrados.")
        return

    print("\n========== INVENTARIO ==========")

    for producto in productos:
        print(
            f"ID: {producto.id_producto} | "
            f"Producto: {producto.nombrep} | "
            f"Precio: ${producto.precio:.2f} | "
            f"Stock: {producto.stock}"
        )


def mostrar_historial(pedidos):
    if not pedidos:
        print("\nTodavía no tiene pedidos registrados.")
        return

    print("\n========== HISTORIAL DE PEDIDOS ==========")

    for pedido in pedidos:
        print(
            f"Pedido N° {pedido.id_pedido} | "
            f"Fecha: {pedido.fecha.strftime('%d/%m/%Y %H:%M')} | "
            f"Estado: {pedido.estado} | "
            f"Total: ${pedido.total:.2f}"
        )


def mostrar_detalle_pedido(pedido):
    print(f"\n========== PEDIDO {pedido.id_pedido} ==========")
    print(f"Cliente: {pedido.cliente.nombre}")
    print(f"Fecha: {pedido.fecha.strftime('%d/%m/%Y %H:%M')}")
    print(f"Estado: {pedido.estado}")

    if not pedido.detalles:
        print("El pedido no tiene productos.")
    else:
        for detalle in pedido.detalles:
            print(
                f"{detalle.producto.nombrep} | "
                f"Cantidad: {detalle.cantidad} | "
                f"Precio unitario: ${detalle.precio_unitario:.2f} | "
                f"Subtotal: ${detalle.calcular_subtotal():.2f}"
            )

    print(f"Total: ${pedido.calcular_total():.2f}")

def pedir_datos_registro():
    print("\n========== REGISTRO DE CLIENTE ==========")

    nombre = input("Ingrese su nombre: ").strip()
    mail = input("Ingrese su mail: ").strip()
    contrasena = input(
        "Ingrese una contraseña (mínimo 8 caracteres): "
    )

    return nombre, mail, contrasena


def pedir_credenciales():
    print("\n========== INICIAR SESION ==========")

    mail = input("Ingrese el mail: ").strip()
    contrasena = input("Ingrese su contraseña: ")

    return mail, contrasena


def pedir_nombre_producto():
    return input("Ingrese el nombre del producto: ").strip()


def pedir_datos_producto():
    precio = input("Ingrese el precio: ")
    stock = input("Ingrese el stock inicial: ")

    return precio, stock

def pedir_id_producto(mensaje="Ingrese el ID del producto: "):
    return input(mensaje).strip()

def pedir_cantidad(mensaje):
    return input(mensaje).strip()


def pedir_confirmacion_pedido():
    return input(
        "\n¿Desea confirmar el pedido? (si/no): "
    ).strip().lower()


def menu_actualizar_producto(producto):
    print(f"""
Producto seleccionado: {producto.nombrep}

1. Actualizar precio
2. Aumentar stock
3. Descontar stock
4. Reemplazar stock
""")

    return input("Seleccione una opción: ").strip()


def pedir_nuevo_precio():
    return input("Ingrese el nuevo precio: ").strip()


def pedir_nuevo_stock(mensaje):
    return input(mensaje).strip()


def pedir_opcion_actualizar_existente():
    return input(
        "¿Desea actualizarlo? (si/no): "
    ).strip().lower()


def mostrar_mensaje(mensaje):
    print(mensaje)

def pedir_id_pedido():
    return input("\nIngrese el número de pedido: ").strip()
def mostrar_mensaje(mensaje):
    print(mensaje)
