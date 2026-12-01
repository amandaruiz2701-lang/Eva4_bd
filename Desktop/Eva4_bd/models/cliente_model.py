from dataclasses import dataclass, asdict
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from bson import ObjectId
from bson.errors import InvalidId

@dataclass
class Direccion:
    calle: str
    numero: str
    comuna: str


@dataclass
class Cliente:
    nombre: str
    correo: str
    telefono: str
    direccion: Direccion

    def to_dict(self) -> dict:
        return asdict(self)


class ClienteRepository:
    def __init__(self, uri: str = "mongodb://localhost:27017/", db_name: str = "mercado"):
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[db_name]
        self.coleccion = self.db["cliente"]

    def probar_conexion(self) -> bool:
        try:
            self.client.admin.command("ping")
            return True
        except PyMongoError:
            return False
        
    def buscar_por_correo(self,correo:str) ->dict |None:
        return self.coleccion.find_one({"correo": correo.strip().lower()})

    def buscar_por_id(self, id_str: str) -> dict | None:
        try:
            oid = ObjectId(id_str.strip())
        except InvalidId:
            return None
        return self.coleccion.find_one({"_id": oid})

    def crear_cliente(self, cliente: Cliente) -> str:
        documento = cliente.to_dict()
        documento["correo"] = documento["correo"].strip().lower()
        resultado = self.coleccion.insert_one(documento)
        return str(resultado.inserted_id)

    def listar_clientes(self) -> list[dict]:
        clientes = []
        for doc in self.coleccion.find():
            doc["_id"] = str(doc["_id"])
            clientes.append(doc)
        return clientes
    def actualizar_cliente(self, id_str: str, nuevos_datos: dict) -> bool:
        try:
            oid = ObjectId(id_str.strip())
        except InvalidId:
            return False

        update_doc = {}
        if "nombre" in nuevos_datos:
            update_doc["nombre"] = nuevos_datos["nombre"]
        if "correo" in nuevos_datos:
            update_doc["correo"] = nuevos_datos["correo"].strip().lower()
        if "telefono" in nuevos_datos:
            update_doc["telefono"] = nuevos_datos["telefono"]

        for campo_dir in ("calle", "numero", "comuna"):
            if campo_dir in nuevos_datos:
                update_doc[f"direccion.{campo_dir}"] = nuevos_datos[campo_dir]

        if not update_doc:
            return False

        resultado = self.coleccion.update_one({"_id": oid}, {"$set": update_doc})
        return resultado.matched_count > 0

    def eliminar_cliente(self, id_str: str) -> bool:
        try:
            oid = ObjectId(id_str.strip())
        except InvalidId:
            return False

        resultado = self.coleccion.delete_one({"_id": oid})
        return resultado.deleted_count > 0