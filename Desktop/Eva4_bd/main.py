from pymongo.errors import PyMongoError
from controllers.cliente_controller import ClienteController
from models.cliente_model import ClienteRepository
from views.cliente_views import ClienteView


def main() -> None:
    try:
        repo = ClienteRepository()
        if not repo.probar_conexion():
            print("No se pudo conectar a MongoDB en localhost:27017. Verifica que el servicio esté activo.")
            return
    except PyMongoError as e:
        print(f"Error inicializando la conexión a MongoDB: {e}")
        return

    view = ClienteView()
    controller = ClienteController(repo, view)

    acciones = {
        "1": controller.agregar_cliente,
        "2": controller.listar_clientes,
        "3": controller.modificar_cliente,
        "4": controller.eliminar_cliente,
        "5": controller.importar_clientes_csv,
    }

    while True:
        opcion = view.mostrar_menu()
        if opcion == "6":
            view.mostrar_mensaje("Saliendo del sistema...")
            break

        accion = acciones.get(opcion)
        if accion:
            accion()
        else:
            view.mostrar_mensaje("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    main()