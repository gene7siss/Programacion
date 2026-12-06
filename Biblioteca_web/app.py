import json
import uuid
import redis
from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Conexión a KeyDB usando redis-py
db = redis.Redis(
    host=app.config["KEYDB_HOST"],
    port=app.config["KEYDB_PORT"],
    db=app.config["KEYDB_DB"],
    password=app.config["KEYDB_PASSWORD"],
    decode_responses=True
)

ESTADOS_LECTURA = ["Pendiente", "Leyendo", "Leído"]


def obtener_todos_los_libros():
    """Recupera todos los libros almacenados en KeyDB con el prefijo 'libro:'."""
    libros = []
    for clave in db.scan_iter("libro:*"):
        datos_raw = db.get(clave)
        if datos_raw:
            libro = json.loads(datos_raw)
            libros.append(libro)
    # Ordenar alfabéticamente por título
    libros.sort(key=lambda x: x["titulo"].lower())
    return libros


def existe_duplicado(titulo, autor, excluir_id=None):
    """Verifica si ya existe un libro con el mismo título y autor."""
    for libro in obtener_todos_los_libros():
        if excluir_id and libro["id"] == excluir_id:
            continue
        if (
            libro["titulo"].strip().lower() == titulo.strip().lower()
            and libro["autor"].strip().lower() == autor.strip().lower()
        ):
            return True
    return False


# 1. VER LISTADO Y BUSCAR LIBROS
@app.route("/", methods=["GET"])
def index():
    try:
        libros = obtener_todos_los_libros()
    except redis.ConnectionError:
        flash("Error: No se pudo conectar con el servidor de KeyDB.", "danger")
        return render_template("index.html", libros=[], busqueda="", criterio="titulo")

    busqueda = request.args.get("q", "").strip().lower()
    criterio = request.args.get("criterio", "titulo")

    if busqueda:
        if criterio == "autor":
            libros = [l for l in libros if busqueda in l["autor"].lower()]
        elif criterio == "genero":
            libros = [l for l in libros if busqueda in l["genero"].lower()]
        else:  # Por defecto busca por título
            libros = [l for l in libros if busqueda in l["titulo"].lower()]

    return render_template(
        "index.html",
        libros=libros,
        busqueda=request.args.get("q", ""),
        criterio=criterio
    )


# 2. AGREGAR NUEVO LIBRO
@app.route("/agregar", methods=["GET", "POST"])
def agregar_libro():
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        autor = request.form.get("autor", "").strip()
        genero = request.form.get("genero", "").strip()
        estado = request.form.get("estado", "").strip()

        # Validaciones
        if not titulo or not autor or not genero or not estado:
            flash("Todos los campos son obligatorios. Por favor complétalos.", "warning")
            return render_template(
                "form.html",
                accion="Agregar",
                estados=ESTADOS_LECTURA,
                libro={"titulo": titulo, "autor": autor, "genero": genero, "estado": estado}
            )

        if existe_duplicado(titulo, autor):
            flash(f"El libro '{titulo}' de {autor} ya está registrado en tu biblioteca.", "danger")
            return render_template(
                "form.html",
                accion="Agregar",
                estados=ESTADOS_LECTURA,
                libro={"titulo": titulo, "autor": autor, "genero": genero, "estado": estado}
            )

        nuevo_id = str(uuid.uuid4())[:8]
        nuevo_libro = {
            "id": nuevo_id,
            "titulo": titulo,
            "autor": autor,
            "genero": genero,
            "estado": estado
        }

        db.set(f"libro:{nuevo_id}", json.dumps(nuevo_libro))
        flash(f"Libro '{titulo}' agregado exitosamente.", "success")
        return redirect(url_for("index"))

    return render_template("form.html", accion="Agregar", estados=ESTADOS_LECTURA, libro=None)


# 3. ACTUALIZAR INFORMACIÓN DE UN LIBRO
@app.route("/editar/<libro_id>", methods=["GET", "POST"])
def editar_libro(libro_id):
    clave = f"libro:{libro_id}"
    datos_raw = db.get(clave)

    if not datos_raw:
        flash("El libro solicitado no existe.", "danger")
        return redirect(url_for("index"))

    libro_actual = json.loads(datos_raw)

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        autor = request.form.get("autor", "").strip()
        genero = request.form.get("genero", "").strip()
        estado = request.form.get("estado", "").strip()

        if not titulo or not autor or not genero or not estado:
            flash("Ningún campo puede quedar vacío.", "warning")
            return render_template(
                "form.html",
                accion="Editar",
                estados=ESTADOS_LECTURA,
                libro={"id": libro_id, "titulo": titulo, "autor": autor, "genero": genero, "estado": estado}
            )

        if existe_duplicado(titulo, autor, excluir_id=libro_id):
            flash(f"Ya existe otro libro con el título '{titulo}' y autor '{autor}'.", "danger")
            return render_template(
                "form.html",
                accion="Editar",
                estados=ESTADOS_LECTURA,
                libro={"id": libro_id, "titulo": titulo, "autor": autor, "genero": genero, "estado": estado}
            )

        libro_actualizado = {
            "id": libro_id,
            "titulo": titulo,
            "autor": autor,
            "genero": genero,
            "estado": estado
        }

        db.set(clave, json.dumps(libro_actualizado))
        flash(f"Libro '{titulo}' actualizado correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("form.html", accion="Editar", estados=ESTADOS_LECTURA, libro=libro_actual)


# 4. ELIMINAR LIBRO EXISTENTE
@app.route("/eliminar/<libro_id>", methods=["POST"])
def eliminar_libro(libro_id):
    clave = f"libro:{libro_id}"
    datos_raw = db.get(clave)

    if datos_raw:
        libro = json.loads(datos_raw)
        db.delete(clave)
        flash(f"Libro '{libro['titulo']}' eliminado de la biblioteca.", "info")
    else:
        flash("No se encontró el libro que intentas eliminar.", "warning")

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)