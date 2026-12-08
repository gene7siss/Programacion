from flask import Blueprint, jsonify, request
import requests
from app.services.world_bank_service import WorldBankService

vacunas_bp = Blueprint("vacunas", __name__)
service = WorldBankService()

METODOS_NO_PERMITIDOS = ["POST", "PUT", "PATCH", "DELETE"]


@vacunas_bp.route("/", methods=["GET"])
def index():
    return jsonify(
        {
            "api": "API de Vacunación contra el Sarampión en Panamá (SH.IMM.MEAS)",
            "modo": "solo_lectura (GET-only)",
            "endpoints": {
                "todos_los_registros": "GET /vacunas",
                "por_anio": "GET /vacunas/<anio>",
                "por_provincia": "GET /vacunas/provincia/<nombre>?anio=<opcional>",
            },
            "provincias_y_comarcas_soportadas": service.provincias_disponibles(),
        }
    ), 200


@vacunas_bp.route("/vacunas", methods=["GET"])
def listar_vacunas():
    try:
        datos = service.obtener_todos_los_registros()
        return jsonify(
            {
                "indicador": "SH.IMM.MEAS",
                "pais": "Panama",
                "total_registros": len(datos),
                "datos": datos,
            }
        ), 200
    except requests.RequestException as exc:
        return jsonify({"error": "Error al consultar la API del Banco Mundial", "detalle": str(exc)}), 502
    except ValueError as exc:
        return jsonify({"error": "Error al procesar los datos recibidos", "detalle": str(exc)}), 500


@vacunas_bp.route("/vacunas/<int:anio>", methods=["GET"])
def vacunas_por_anio(anio: int):
    try:
        registro = service.obtener_por_anio(anio)
        if registro is None:
            return jsonify({"error": f"No se encontraron datos para el año {anio}."}), 404
        return jsonify(registro), 200
    except requests.RequestException as exc:
        return jsonify({"error": "Error al consultar la API del Banco Mundial", "detalle": str(exc)}), 502


@vacunas_bp.route("/vacunas/provincia/<string:nombre>", methods=["GET"])
def vacunas_por_provincia(nombre: str):
    anio_param = request.args.get("anio", type=int)
    if request.args.get("anio") is not None and anio_param is None:
        return jsonify({"error": "El parámetro 'anio' debe ser un número entero válido."}), 400

    try:
        resultado = service.obtener_por_provincia(nombre, anio=anio_param)
        if resultado is None:
            return jsonify(
                {
                    "error": f"Provincia o región '{nombre}' no reconocida.",
                    "regiones_validas": service.provincias_disponibles(),
                }
            ), 404

        if resultado.get("error") == "anio_no_encontrado":
            return jsonify({"error": f"No se encontraron datos base para el año {anio_param}."}), 404

        return jsonify(resultado), 200
    except requests.RequestException as exc:
        return jsonify({"error": "Error al consultar la API del Banco Mundial", "detalle": str(exc)}), 502


@vacunas_bp.route("/vacunas", methods=METODOS_NO_PERMITIDOS)
@vacunas_bp.route("/vacunas/<path:_>", methods=METODOS_NO_PERMITIDOS)
def metodo_no_permitido(_=None):
    return jsonify(
        {
            "error": "Método no permitido. Esta API es estrictamente de solo lectura (GET-only)."
        }
    ), 405