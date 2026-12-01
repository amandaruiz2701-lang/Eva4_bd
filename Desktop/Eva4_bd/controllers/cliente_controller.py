from pymongo.errors import PyMongoError
from models.cliente_model import Cliente, ClienteRepository, Direccion
from views.cliente_views import ClienteView
import csv
from pathlib import Path


class ClienteController:
    def __init__(self, repo: ClienteRepository, view: ClienteView):
        self.repo = repo
        self.view = view

    def agregar_cliente(self) -> None:
        datos = self.view.pedir_datos_cliente()

        if not all(datos.values()):
            self.view.mostrar_mensaje("Todos los campos son obligatorios.")
            return

        correo_normalizado = datos["correo"].lower()

        try:
            if self.repo.buscar_por_correo(correo_normalizado):
                self.view.mostrar_mensaje("Ya existe un cliente con ese correo.")
                return

            direccion = Direccion(
                calle=datos["calle"],
                numero=datos["numero"],
                comuna=datos["comuna"],
            )
            nuevo_cliente = Cliente(
                nombre=datos["nombre"],
                correo=correo_normalizado,
                telefono=datos["telefono"],
                direccion=direccion,
            )
            self.repo.crear_cliente(nuevo_cliente)
            self.view.mostrar_mensaje("Cliente agregado exitosamente.")
        except PyMongoError as e:
            self.view.mostrar_mensaje(f"Error al guardar en la base de datos: {e}")

    def listar_clientes(self) -> None:
        try:
            clientes = self.repo.listar_clientes()
            self.view.mostrar_lista_clientes(clientes)
        except PyMongoError as e:
            self.view.mostrar_mensaje(f"Error al consultar clientes: {e}")

    def modificar_cliente(self) -> None:
        try:
            clientes = self.repo.listar_clientes()
            if not clientes:
                self.view.mostrar_mensaje("No hay clientes registrados para modificar.")
                return

            self.view.mostrar_lista_clientes(clientes)
            id_cliente = self.view.pedir_id("modificar")
            cliente_actual = self.repo.buscar_por_id(id_cliente)

            if not cliente_actual:
                self.view.mostrar_mensaje("Cliente no encontrado o ID inválido.")
                return

            self.view.mostrar_mensaje("\nDatos actuales del cliente:")
            self.view.mostrar_cliente(cliente_actual)

            opcion = self.view.pedir_campo_modificar()
            mapa_campos = {
                "1": ("nombre", "Nombre"),
                "2": ("correo", "Correo"),
                "3": ("telefono", "Teléfono"),
                "4": ("calle", "Calle"),
                "5": ("numero", "Número"),
                "6": ("comuna", "Comuna"),
            }

            if opcion == "7":
                self.view.mostrar_mensaje("Modificación cancelada.")
                return

            if opcion not in mapa_campos:
                self.view.mostrar_mensaje("Opción inválida.")
                return

            clave_campo, etiqueta = mapa_campos[opcion]
            nuevo_valor = self.view.pedir_nuevo_valor(etiqueta)

            if not nuevo_valor:
                self.view.mostrar_mensaje("El nuevo valor no puede estar vacío.")
                return

            if clave_campo == "correo":
                nuevo_valor = nuevo_valor.lower()
                existente = self.repo.buscar_por_correo(nuevo_valor)
                if existente and existente["_id"] != cliente_actual["_id"]:
                    self.view.mostrar_mensaje("Ya existe otro cliente con ese correo.")
                    return

            # Construimos una copia en memoria solo para mostrar la previsualización
            vista_previa = {
                "_id": cliente_actual["_id"],
                "nombre": cliente_actual.get("nombre"),
                "correo": cliente_actual.get("correo"),
                "telefono": cliente_actual.get("telefono"),
                "direccion": dict(cliente_actual.get("direccion", {})),
            }

            if clave_campo in ("nombre", "correo", "telefono"):
                vista_previa[clave_campo] = nuevo_valor
            else:
                vista_previa["direccion"][clave_campo] = nuevo_valor

            self.view.mostrar_mensaje("\nPrevisualización con el cambio:")
            self.view.mostrar_cliente(vista_previa)

            if not self.view.confirmar_accion("¿Desea guardar los cambios?"):
                self.view.mostrar_mensaje("Cambios descartados.")
                return

            actualizado = self.repo.actualizar_cliente(id_cliente, {clave_campo: nuevo_valor})
            if actualizado:
                self.view.mostrar_mensaje("Cliente actualizado exitosamente.")
            else:
                self.view.mostrar_mensaje("No se pudo actualizar el cliente.")
        except PyMongoError as e:
            self.view.mostrar_mensaje(f"Error al modificar cliente: {e}")

    def eliminar_cliente(self) -> None:
        try:
            clientes = self.repo.listar_clientes()
            if not clientes:
                self.view.mostrar_mensaje("No hay clientes registrados para eliminar.")
                return

            self.view.mostrar_lista_clientes(clientes)
            id_cliente = self.view.pedir_id("eliminar")
            cliente_actual = self.repo.buscar_por_id(id_cliente)

            if not cliente_actual:
                self.view.mostrar_mensaje("Cliente no encontrado o ID inválido.")
                return

            self.view.mostrar_mensaje("\nCliente a eliminar:")
            self.view.mostrar_cliente(cliente_actual)

            if not self.view.confirmar_accion("¿Está seguro que desea eliminar este cliente?"):
                self.view.mostrar_mensaje("Eliminación cancelada.")
                return

            eliminado = self.repo.eliminar_cliente(id_cliente)
            if eliminado:
                self.view.mostrar_mensaje("Cliente eliminado exitosamente.")
            else:
                self.view.mostrar_mensaje("No se pudo eliminar el cliente.")
        except PyMongoError as e:
            self.view.mostrar_mensaje(f"Error al eliminar cliente: {e}")
    def importar_clientes_csv(self) -> None:
        ruta_str = self.view.pedir_ruta_csv()
        ruta = Path(ruta_str)

        if not ruta_str or not ruta.exists() or not ruta.is_file():
            self.view.mostrar_mensaje("Archivo CSV no encontrado o ruta inválida.")
            return

        columnas_requeridas = ["nombre", "correo", "telefono", "calle", "numero", "comuna"]
        importados = 0
        omitidos_duplicados = 0
        omitidos_incompletos = 0

        try:
            with ruta.open(mode="r", encoding="utf-8-sig", newline="") as archivo:
                lector = csv.DictReader(archivo)

                if not lector.fieldnames:
                    self.view.mostrar_mensaje("El archivo CSV está vacío o no tiene encabezados.")
                    return

                encabezados = [col.strip().lower() for col in lector.fieldnames]
                if encabezados != columnas_requeridas:
                    self.view.mostrar_mensaje(
                        f"Encabezados inválidos. Se esperaban: {columnas_requeridas}"
                    )
                    return

                for fila in lector:
                    fila_limpia = {
                        (k.strip().lower() if k else ""): (v.strip() if v else "")
                        for k, v in fila.items()
                    }

                    if not all(fila_limpia.get(col) for col in columnas_requeridas):
                        omitidos_incompletos += 1
                        continue

                    correo = fila_limpia["correo"].lower()

                    if self.repo.buscar_por_correo(correo):
                        omitidos_duplicados += 1
                        continue

                    cliente = Cliente(
                        nombre=fila_limpia["nombre"],
                        correo=correo,
                        telefono=fila_limpia["telefono"],
                        direccion=Direccion(
                            calle=fila_limpia["calle"],
                            numero=fila_limpia["numero"],
                            comuna=fila_limpia["comuna"],
                        ),
                    )
                    self.repo.crear_cliente(cliente)
                    importados += 1

            self.view.mostrar_mensaje(f"{importados} clientes importados exitosamente.")
            if omitidos_duplicados > 0:
                self.view.mostrar_mensaje(
                    f"Omitidos por correo ya existente: {omitidos_duplicados}"
                )
            if omitidos_incompletos > 0:
                self.view.mostrar_mensaje(
                    f"Omitidos por datos incompletos: {omitidos_incompletos}"
                )
        except OSError as e:
            self.view.mostrar_mensaje(f"Error al leer el archivo CSV: {e}")
        except csv.Error as e:
            self.view.mostrar_mensaje(f"Error en el formato del CSV: {e}")
        except PyMongoError as e:
            self.view.mostrar_mensaje(f"Error en la base de datos durante la importación: {e}")