from datetime import datetime
#agregamos clases sin print

class Producto:
    productos = [] #lista
    contador_id = 1 

    def __init__(self, nombrep, precio, stock):
        self.id_producto = Producto.contador_id #genera un contador automatizado
        Producto.contador_id += 1

        self.nombrep = nombrep
        self.precio = precio
        self.stock = stock

class Inventario:

    @classmethod
    def consultar_stock(cls, producto):
        return producto.stock
    
    @classmethod
    def aumentar_stock(cls, producto, cantidad):
        if cantidad <= 0:  
            return False

        producto.stock += cantidad
        return True
    
    @classmethod
    def descontar_stock(cls, producto, cantidad):
        if cantidad <= 0:
           
            return False

        if cantidad > producto.stock: #si no hay cantidad suficiente para descontar
           
            return False

        producto.stock -= cantidad
        return True


class Catalogo:

    @classmethod
    def mostrar_catalogo(cls):
        productos_disponibles = [
            producto for producto in Producto.productos #busca el objeto producto en la lista productos que pertenece a la clase Producto
            if producto.stock > 0
        ]
        return productos_disponibles

class DetallePedido:
    contador_D = 1

    def __init__(self, producto, cantidad):
        self.id_detalle = DetallePedido.contador_D
        DetallePedido.contador_D += 1

        self.producto = producto
        self.cantidad = cantidad
        # Se conserva el precio del momento en que se agrega al pedido.
        self.precio_unitario = producto.precio

    def calcular_subtotal(self):
        return self.cantidad * self.precio_unitario


class Pedido:
    contador_P = 1

    def __init__(self, cliente):
        self.id_pedido = Pedido.contador_P
        Pedido.contador_P += 1

        self.cliente = cliente
        self.fecha = datetime.now()
        self.estado = "Pendiente"
        self.detalles = []
        self.total = 0.0

    def agregar_producto(self, producto, cantidad):
        if self.estado != "Pendiente":
            return False

        if cantidad <= 0:
            return False

        cantidad_actual = sum(
            detalle.cantidad
            for detalle in self.detalles
            if detalle.producto.id_producto == producto.id_producto
        )

        if cantidad_actual + cantidad > producto.stock:
            return False

        for detalle in self.detalles:
            if detalle.producto.id_producto == producto.id_producto:
                detalle.cantidad += cantidad
                self.calcular_total()
                return True

        nuevo_detalle = DetallePedido(producto, cantidad)
        self.detalles.append(nuevo_detalle)
        self.calcular_total()

        return True

    def calcular_total(self):
        self.total = sum(
            detalle.calcular_subtotal()
            for detalle in self.detalles
        )
        return self.total

    def confirmar_pedido(self):
        if self.estado != "Pendiente":
            return False

        if not self.detalles:
            return False

        for detalle in self.detalles:
            if detalle.cantidad > detalle.producto.stock:
                return False

        descontados = []

        for detalle in self.detalles:
            resultado = Inventario.descontar_stock(
                detalle.producto,
                detalle.cantidad
            )

            if not resultado:
                for detalle_revertir in descontados:
                    Inventario.aumentar_stock(
                        detalle_revertir.producto,
                        detalle_revertir.cantidad
                    )

                return False

            descontados.append(detalle)

        self.estado = "Confirmado"
        self.calcular_total()

        return True

    def cancelar_pedido(self):
        if self.estado == "Cancelado":
            return False

        if self.estado == "Pendiente":
            self.estado = "Cancelado"
            return True

        if self.estado == "Confirmado":
            for detalle in self.detalles:
                Inventario.aumentar_stock(
                    detalle.producto,
                    detalle.cantidad
                )

            self.estado = "Cancelado"
            return True

        return False


class Usuario:
    usuarios = []
    usuario_actual = None
    contador_usuarios = 1

    def __init__(self, nombre, mail, contraseña):
        self.id_usuario = Usuario.contador_usuarios
        Usuario.contador_usuarios += 1

        self.nombre = nombre
        self.mail = mail
        self.contrasena = contraseña


class Cliente(Usuario):

    def __init__(self, nombre, mail, contrasena):
        super().__init__(nombre, mail, contrasena)
        self.pedidos = []

   

class Administrador(Usuario):
    pass #no necesita agregar nada porque hereda los atributos 

