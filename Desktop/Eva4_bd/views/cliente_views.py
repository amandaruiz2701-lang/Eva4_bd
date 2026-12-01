class ClienteView:
    def mostrar_menu(self) -> str:
        print("\n=== MENÚ CLIENTES ===")
        print("1. Agregar cliente")
        print("2. Listar clientes")
        print("3. Modificar cliente")
        print("4. Eliminar cliente")
        print("5. Importar clientes desde CSV")
        print("6. Salir")
        return input("Seleccione una opción: ").strip()

    def pedir_datos_cliente(self) -> dict:
        nombre = input("Nombre: ").strip()
        correo = input("Correo: ").strip()
        telefono = input("Teléfono: ").strip()
        calle = input("Calle: ").strip()
        numero = input("Número: ").strip()
        comuna = input("Comuna: ").strip()
        return {
            "nombre": nombre,
            "correo": correo,
            "telefono": telefono,
            "calle": calle,
            "numero": numero,
            "comuna": comuna,
        }

    def mostrar_cliente(self, cliente: dict) -> None:
        direccion = cliente.get("direccion", {})
        calle = direccion.get("calle", "")
        numero = direccion.get("numero", "")
        comuna = direccion.get("comuna", "")
        print(f"ID: {cliente.get('_id')}")
        print(f"Nombre: {cliente.get('nombre')}")
        print(f"Correo: {cliente.get('correo')}")
        print(f"Teléfono: {cliente.get('telefono')}")
        print(f"Dirección: {calle} #{numero}, {comuna}")
        print("-" * 35)

    def mostrar_lista_clientes(self, clientes: list[dict]) -> None:
        if not clientes:
            print("No hay clientes registrados.")
            return
        print("\n--- LISTADO DE CLIENTES ---")
        for cliente in clientes:
            self.mostrar_cliente(cliente)

    def mostrar_mensaje(self, mensaje: str) -> None:
        print(mensaje)
    def pedir_id(self, accion: str) -> str:
        return input(f"Ingrese el ID del cliente a {accion}: ").strip()

    def pedir_campo_modificar(self) -> str:
        print("\n¿Qué campo desea modificar?")
        print("1. Nombre")
        print("2. Correo")
        print("3. Teléfono")
        print("4. Calle")
        print("5. Número")
        print("6. Comuna")
        print("7. Cancelar")
        return input("Seleccione una opción: ").strip()

    def pedir_nuevo_valor(self, etiqueta_campo: str) -> str:
        return input(f"Ingrese nuevo valor para {etiqueta_campo}: ").strip()

    def confirmar_accion(self, pregunta: str) -> bool:
        respuesta = input(f"{pregunta} (s/n): ").strip().lower()
        return respuesta == "s"

    def pedir_ruta_csv(self) -> str:
        return input("Ruta al archivo CSV: ").strip()