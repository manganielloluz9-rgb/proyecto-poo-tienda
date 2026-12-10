from controlador.sistemas import cargar_usuarios, menu_principal
from persistencia.base_datos import (
    inicializar_base_datos,
    asegurar_administrador_inicial,
)
from controlador.sistemas import (
    cargar_usuarios,
    cargar_productos,
    menu_principal,
    cargar_pedidos
)

if __name__ == "__main__":
    inicializar_base_datos()
    asegurar_administrador_inicial()
    cargar_usuarios()
    cargar_productos()
    cargar_pedidos()
    menu_principal()

#python main.py
