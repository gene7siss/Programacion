from typing import Any, Dict, List, Optional
import requests
from app.config import Config

# Ajuste simulado en puntos porcentuales respecto al promedio nacional
# (limitado entre 0 y 100 al calcularse)
PROVINCIAS_AJUSTE: Dict[str, float] = {
    "bocas del toro": -2.5,
    "chiriqui": 1.2,
    "cocle": 0.5,
    "colon": -1.8,
    "darien": -4.0,
    "herrera": 1.5,
    "los santos": 1.8,
    "panama": 0.8,
    "panama oeste": 0.4,
    "veraguas": -0.6,
    "embera-wounaan": -3.5,
    "guna yala": -3.2,
    "ngabe-bugle": -4.5,
}


class WorldBankService:
    """Servicio encargado de obtener y procesar los datos del indicador SH.IMM.MEAS."""

    def __init__(self, base_url: str = Config.WORLD_BANK_URL, timeout: int = Config.REQUEST_TIMEOUT):
        self.base_url = base_url
        self.timeout = timeout

    def obtener_todos_los_registros(self) -> List[Dict[str, Any]]:
        """Obtiene la serie histórica de vacunación contra el sarampión en Panamá."""
        params = {
            "format": "json",
            "per_page": 100,
        }
        response = requests.get(self.base_url, params=params, timeout=self.timeout)
        response.raise_for_status()

        payload = response.json()
        if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
            raise ValueError("Estructura de respuesta inesperada del Banco Mundial.")

        registros: List[Dict[str, Any]] = []
        for item in payload[1]:
            valor = item.get("value")
            if valor is None:
                continue
            registros.append(
                {
                    "pais": item.get("country", {}).get("value", "Panama"),
                    "codigo_pais": item.get("countryiso3code", "PAN"),
                    "indicador": item.get("indicator", {}).get("id", "SH.IMM.MEAS"),
                    "descripcion_indicador": item.get("indicator", {}).get(
                        "value",
                        "Immunization, measles (% of children ages 12-23 months)",
                    ),
                    "anio": int(item["date"]),
                    "cobertura_porcentaje": round(float(valor), 2),
                    "fuente": "Banco Mundial (SH.IMM.MEAS)",
                    "tipo_dato": "oficial_nacional",
                }
            )

        registros.sort(key=lambda r: r["anio"], reverse=True)
        return registros

    def obtener_por_anio(self, anio: int) -> Optional[Dict[str, Any]]:
        """Devuelve el registro correspondiente a un año específico."""
        registros = self.obtener_todos_los_registros()
        for registro in registros:
            if registro["anio"] == anio:
                return registro
        return None

    def obtener_por_provincia(self, nombre_provincia: str, anio: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Simula la cobertura de vacunación para una provincia o comarca de Panamá
        a partir del dato nacional del año indicado (o del año más reciente disponible).
        """
        clave = nombre_provincia.strip().lower()
        if clave not in PROVINCIAS_AJUSTE:
            return None

        if anio is not None:
            base = self.obtener_por_anio(anio)
            if base is None:
                return {"error": "anio_no_encontrado", "anio": anio}
        else:
            registros = self.obtener_todos_los_registros()
            if not registros:
                return None
            base = registros[0]

        ajuste = PROVINCIAS_AJUSTE[clave]
        cobertura_simulada = max(0.0, min(100.0, round(base["cobertura_porcentaje"] + ajuste, 2)))

        return {
            "pais": base["pais"],
            "codigo_pais": base["codigo_pais"],
            "provincia_o_region": nombre_provincia.strip().title(),
            "anio": base["anio"],
            "cobertura_nacional_referencia": base["cobertura_porcentaje"],
            "cobertura_estimada_porcentaje": cobertura_simulada,
            "ajuste_simulado_puntos": ajuste,
            "fuente": base["fuente"],
            "tipo_dato": "simulado_regional_basado_en_dato_nacional",
            "nota": (
                "El indicador SH.IMM.MEAS del Banco Mundial es a nivel nacional; "
                "este valor es una estimación simulada para fines académicos."
            ),
        }

    @staticmethod
    def provincias_disponibles() -> List[str]:
        return [nombre.title() for nombre in PROVINCIAS_AJUSTE.keys()]