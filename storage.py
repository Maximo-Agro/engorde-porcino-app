# storage.py

import json
import os
import uuid
from datetime import datetime

ARCHIVO = "lotes_v2.json"


def generar_id() -> str:
    """Genera un ID único e inmutable para cada lote."""
    return str(uuid.uuid4())


def migrar_lotes_sin_id(lotes: list) -> list:
    """
    Migración hacia adelante: si un lote cargado desde disco
    no tiene 'id', se le asigna uno. Así los datos viejos
    siguen funcionando sin romper nada.
    """
    modificado = False
    for lote in lotes:
        if "id" not in lote or not lote["id"]:
            lote["id"] = generar_id()
            modificado = True
    return lotes, modificado


def cargar_lotes() -> list:
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO, "r", encoding="utf-8") as f:
            lotes = json.load(f)
        lotes, modificado = migrar_lotes_sin_id(lotes)
        if modificado:
            # Persistir la migración inmediatamente
            guardar_lotes(lotes)
        return lotes
    return []


def guardar_lotes(lotes: list) -> None:
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(lotes, f, indent=4, ensure_ascii=False)


def nuevo_lote_base(nombre: str, fecha: str, cantidad_inicial: int,
                    observaciones: str, fases: list) -> dict:
    """
    Factory function: crea un dict lote con ID garantizado.
    Toda creación de lote debe pasar por aquí.
    """
    return {
        "id": generar_id(),
        "nombre": nombre,
        "fecha": fecha,
        "cantidad_inicial": cantidad_inicial,
        "observaciones_generales": observaciones,
        "fases": fases,
        "creado_en": datetime.utcnow().isoformat()
    }
