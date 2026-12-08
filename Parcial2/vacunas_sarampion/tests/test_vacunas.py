from unittest.mock import patch
import pytest
from app import create_app


DATOS_EJEMPLO = [
    {
        "pais": "Panama",
        "codigo_pais": "PAN",
        "indicador": "SH.IMM.MEAS",
        "descripcion_indicador": "Immunization, measles (% of children ages 12-23 months)",
        "anio": 2024,
        "cobertura_porcentaje": 93.0,
        "fuente": "Banco Mundial (SH.IMM.MEAS)",
        "tipo_dato": "oficial_nacional",
    },
    {
        "pais": "Panama",
        "codigo_pais": "PAN",
        "indicador": "SH.IMM.MEAS",
        "descripcion_indicador": "Immunization, measles (% of children ages 12-23 months)",
        "anio": 2001,
        "cobertura_porcentaje": 95.0,
        "fuente": "Banco Mundial (SH.IMM.MEAS)",
        "tipo_dato": "oficial_nacional",
    },
]


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


@patch("app.routes.vacunas_routes.service.obtener_todos_los_registros", return_value=DATOS_EJEMPLO)
def test_get_vacunas_retorna_todos_los_registros(mock_todos, client):
    response = client.get("/vacunas")
    assert response.status_code == 200
    data = response.get_json()
    assert data["total_registros"] == 2
    assert len(data["datos"]) == 2
    mock_todos.assert_called_once()


@patch("app.routes.vacunas_routes.service.obtener_todos_los_registros", return_value=DATOS_EJEMPLO)
def test_get_vacunas_por_anio_existente(mock_todos, client):
    response = client.get("/vacunas/2001")
    assert response.status_code == 200
    data = response.get_json()
    assert data["anio"] == 2001
    assert data["cobertura_porcentaje"] == 95.0


@patch("app.routes.vacunas_routes.service.obtener_todos_los_registros", return_value=DATOS_EJEMPLO)
def test_get_vacunas_por_anio_inexistente(mock_todos, client):
    response = client.get("/vacunas/1900")
    assert response.status_code == 404


def test_metodos_de_escritura_rechazados(client):
    assert client.post("/vacunas").status_code == 405
    assert client.put("/vacunas/2001").status_code == 405
    assert client.delete("/vacunas/2001").status_code == 405