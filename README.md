# Sistema de Gestión de Tienda

Aplicación de consola en Python para administrar productos, inventario y pedidos. Los datos se guardan en SQLite. El proyecto aplica conceptos de Programación Orientada a Objetos (POO) y organiza las responsabilidades en modelo, controlador, vista y persistencia.

## 1. Cómo ponerlo en marcha

### Requisitos

- Python 3
- No requiere instalar paquetes externos: utiliza módulos incluidos en Python (`sqlite3`, `datetime` y `pathlib`).

Desde la carpeta principal del proyecto, iniciar la aplicación con:

```bash
python main.py
```

Al iniciarse, el programa crea las tablas necesarias en `tienda.db` si todavía no existen y carga los usuarios, productos y pedidos guardados. Si la base de datos aún no tiene un administrador, crea uno con estas credenciales:

| Campo | Credencial |
|---|---|
| Correo | `admin@poo.com` |
| Contraseña | `admin1234` |

Desde el menú de administración se pueden cargar productos. Los clientes pueden registrarse desde el menú principal.

## 2. Qué hace el programa

El menú principal permite registrarse como cliente, iniciar sesión o salir. Después del inicio de sesión, las opciones disponibles dependen del tipo de usuario.

| Perfil | Opciones |
|---|---|
| Cliente | Consultar el catálogo, realizar pedidos, consultar el historial y el detalle de un pedido, cancelar pedidos y cerrar sesión. |
| Administrador | Agregar productos, modificar precio o stock, consultar el inventario y cerrar sesión. |

### Reglas principales

- El correo de cada usuario y el nombre de cada producto deben ser únicos.
- El registro exige nombre, correo y una contraseña de al menos ocho caracteres.
- El precio y el stock no pueden ser negativos.
- Solo se muestran en el catálogo los productos con stock disponible.
- Un pedido acepta cantidades positivas y no permite superar el stock disponible.
- El total se calcula con el precio unitario guardado en cada detalle del pedido.
- Al confirmar un pedido, se descuenta el stock. Al cancelar un pedido confirmado, se restituye.
- Un pedido pendiente puede cancelarse sin modificar el inventario.

## 3. Estructura del proyecto

```text
proyecto POO/
├── main.py                    # Inicialización y arranque
├── modelo/
│   └── entidades.py           # Entidades y reglas del negocio
├── controlador/
│   └── sistemas.py            # Registro, sesiones, catálogo y pedidos
├── vista/
│   └── pantallas.py           # Menús, entradas y mensajes por consola
├── persistencia/
│   └── base_datos.py          # Creación y operaciones de SQLite
└── tienda.db                  # Base de datos local
```

La vista presenta opciones y recoge datos; el controlador coordina las acciones; el modelo representa el dominio de la tienda; y persistencia guarda y recupera la información.

## 4. Base de datos

La base SQLite se inicializa automáticamente. Sus tablas principales son:

| Tabla | Contenido |
|---|---|
| `usuarios` | Clientes y administradores, con su tipo de perfil. |
| `productos` | Nombre, precio y stock de cada producto. |
| `pedidos` | Cliente asociado, fecha, estado y total. |
| `detalles_pedido` | Productos, cantidades y precio unitario de cada pedido. |

Las tablas relacionadas utilizan claves foráneas. La base también aplica restricciones de unicidad y validaciones para cantidades, precios y stock.

## 5. Conceptos de POO aplicados

### Clases, objetos e instanciación

Las clases definen los datos y comportamientos que necesita el sistema. Por ejemplo, cada producto cargado desde la base se representa como una instancia de `Producto`; cada compra se representa como un `Pedido` con una lista de objetos `DetallePedido`.

```python
pedido = Pedido(cliente)
pedido.agregar_producto(producto, cantidad)
pedido.confirmar_pedido()
```

### Herencia

`Cliente` y `Administrador` heredan de `Usuario`. Comparten atributos como nombre, correo y contraseña; `Cliente` agrega su colección de pedidos.

```python
class Cliente(Usuario):
    def __init__(self, nombre, mail, contrasena):
        super().__init__(nombre, mail, contrasena)
        self.pedidos = []
```

### Estado y comportamiento

Los objetos mantienen estado mediante sus atributos. Un pedido, por ejemplo, tiene cliente, fecha, estado, detalles y total. Sus métodos controlan transiciones y operaciones: `agregar_producto()`, `calcular_total()`, `confirmar_pedido()` y `cancelar_pedido()`.

### Colaboración entre objetos

Un `Pedido` utiliza `DetallePedido` para representar sus líneas, consulta el stock del `Producto` y delega en `Inventario` el descuento o la reposición. La relación entre cliente y pedido también aparece en el historial del cliente.

### Responsabilidades separadas

- `modelo/entidades.py` contiene las entidades y reglas del dominio.
- `controlador/sistemas.py` lleva adelante los casos de uso y conecta el modelo con la persistencia y la vista.
- `vista/pantallas.py` contiene la interacción de consola.
- `persistencia/base_datos.py` concentra las consultas y modificaciones de SQLite.

## 6. Tecnologías

- Python 3
- SQLite (`sqlite3`)
- Consola de texto

Proyecto académico para practicar modelado de clases, herencia, colaboración entre objetos, validaciones y persistencia de datos.

