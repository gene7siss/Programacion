API de Vacunación contra el Sarampión en Panamá (SH.IMM.MEAS)

API RESTful de solo lectura (GET-only) desarrollada con Flask para consultar datos históricos de la cobertura de vacunación contra el sarampión en niños de 12 a 23 meses en Panamá, utilizando la información oficial provista por el Banco Mundial a través del indicador SH.IMM.MEAS.

¿Cuál es la función de esta API?

El propósito de esta aplicación es exponer de manera estructurada, reutilizable y segura (únicamente lectura) los datos históricos de vacunación contra el sarampión en Panamá en formato JSON.

Entre sus funciones principales se encuentran:

Consultar la serie histórica completa: Obtener todos los registros disponibles del indicador SH.IMM.MEAS para Panamá.

Filtrar por año específico: Consultar la cobertura correspondiente a un año en particular (por ejemplo, 2001).

Consultar estimaciones por provincia o comarca: Dado que el indicador del Banco Mundial se reporta a nivel nacional, este endpoint calcula y devuelve una estimación regional simulada para provincias y comarcas de Panamá a partir del dato nacional (del año más reciente disponible o del año indicado en ?anio=AAAA), aclarando explícitamente que se trata de un dato estimado con fines académicos.

Garantizar el modo de solo lectura (GET-only): Rechazar métodos que intenten crear, modificar o eliminar información (POST, PUT, PATCH, DELETE) devolviendo un código de estado 405 Method Not Allowed.

Estructura del proyecto

vacunas_sarampion/
├── app/
│   ├── routes/
│   │   └── vacunas_routes.py
│   ├── services/
│   │   └── world_bank_service.py
│   ├── __init__.py
│   └── config.py
├── tests/
│   └── test_vacunas.py
├── README.md
├── requirements.txt
└── run.py


Instalación

Ubícate en la carpeta del proyecto desde tu terminal o PowerShell:

cd vacunas_sarampion


(Opcional pero recomendado) Crea y activa un entorno virtual:

python -m venv .venv


En Windows (PowerShell):

.\.venv\Scripts\Activate.ps1


En macOS / Linux:

source .venv/bin/activate


Instala las dependencias listadas en requirements.txt:

pip install -r requirements.txt


(Si pip no apunta al mismo intérprete de Python, usa python -m pip install -r requirements.txt).

Cómo correr el proyecto

1. Ejecutar las pruebas unitarias

Desde la carpeta vacunas_sarampion, ejecuta:

python -m pytest


2. Iniciar el servidor de la API

Desde la carpeta vacunas_sarampion, ejecuta:

python run.py


Una vez iniciado, la API quedará disponible localmente en:

http://127.0.0.1:5000


Endpoints disponibles

GET / — Información general de la API, rutas disponibles y provincias/comarcas soportadas.

GET /vacunas — Devuelve todos los registros históricos disponibles en formato JSON.

GET /vacunas/<anio> — Devuelve el registro de un año específico (ejemplo: GET /vacunas/2001).

GET /vacunas/provincia/<nombre> — Devuelve una estimación regional simulada para la provincia o comarca indicada (acepta el parámetro opcional ?anio=AAAA, ejemplo: GET /vacunas/provincia/chiriqui?anio=2020).