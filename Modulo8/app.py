import json
import os
import uuid
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from kombu.exceptions import OperationalError as KombuOperationalError
import redis
from redis.exceptions import RedisError

from celery_app import enviar_correo_evento_libro

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "clave_secreta_biblioteca_personal")
DESTINATARIO_CORREO = os.getenv("NOTIFICACION_EMAIL_DESTINO") or os.getenv("MAIL_USERNAME", "")

KEY_HASH_LIBROS = "biblioteca:libros"

db_keydb = redis.Redis(
    host=os.getenv("KEYDB_HOST", "localhost"),
    port=int(os.getenv("KEYDB_PORT", "6379")),
    db=int(os.getenv("KEYDB_DB_LIBROS", "1")),
    decode_responses=True,
)


def _sembrar_libros_iniciales():
    try:
        if not db_keydb.exists(KEY_HASH_LIBROS):
            iniciales = []
            pipe = db_keydb.pipeline()
            for libro in iniciales:
                pipe.hset(KEY_HASH_LIBROS, libro["id"], json.dumps(libro))
            pipe.execute()
    except (RedisError, OSError):
        pass


_sembrar_libros_iniciales()


def db_obtener_todos():
    try:
        datos = db_keydb.hvals(KEY_HASH_LIBROS)
        libros = [json.loads(item) for item in datos]
        libros.sort(key=lambda x: str(x.get("id", "")))
        return libros
    except (RedisError, OSError, json.JSONDecodeError):
        flash("No se pudieron cargar los libros desde KeyDB.", "error")
        return []


def db_obtener_por_id(libro_id):
    try:
        raw = db_keydb.hget(KEY_HASH_LIBROS, str(libro_id))
        return json.loads(raw) if raw else None
    except (RedisError, OSError, json.JSONDecodeError):
        return None


def db_agregar(titulo, autor, genero, estado):
    nuevo_libro = {
        "id": str(uuid.uuid4())[:8],
        "titulo": titulo,
        "autor": autor,
        "genero": genero,
        "estado": estado,
    }
    try:
        db_keydb.hset(KEY_HASH_LIBROS, nuevo_libro["id"], json.dumps(nuevo_libro))
        return nuevo_libro
    except (RedisError, OSError):
        flash("Error al guardar el libro en KeyDB.", "error")
        return None


def db_actualizar(libro_id, titulo, autor, genero, estado):
    libro = db_obtener_por_id(libro_id)
    if not libro:
        return False
    libro["titulo"] = titulo
    libro["autor"] = autor
    libro["genero"] = genero
    libro["estado"] = estado
    try:
        db_keydb.hset(KEY_HASH_LIBROS, str(libro_id), json.dumps(libro))
        return True
    except (RedisError, OSError):
        flash("Error al actualizar el libro en KeyDB.", "error")
        return False


def db_eliminar(libro_id):
    libro = db_obtener_por_id(libro_id)
    if not libro:
        return None
    try:
        eliminados = db_keydb.hdel(KEY_HASH_LIBROS, str(libro_id))
        return libro if eliminados > 0 else None
    except (RedisError, OSError):
        flash("Error al eliminar el libro en KeyDB.", "error")
        return None


def db_buscar(termino, criterio):
    termino = termino.lower().strip()
    libros = db_obtener_todos()
    resultados = []
    for libro in libros:
        if criterio == "titulo" and termino in libro.get("titulo", "").lower():
            resultados.append(libro)
        elif criterio == "autor" and termino in libro.get("autor", "").lower():
            resultados.append(libro)
        elif criterio == "genero" and termino in libro.get("genero", "").lower():
            resultados.append(libro)
    return resultados


def despachar_notificacion_correo(accion, libro):
    if not DESTINATARIO_CORREO:
        flash("No hay correo configurado en .env para enviar la notificacion.", "error")
        return

    try:
        enviar_correo_evento_libro.delay(accion, DESTINATARIO_CORREO, libro)
        flash("Tarea de envio de correo enviada a Celery.", "exito")
    except (KombuOperationalError, RedisError, OSError):
        flash(
            "La accion se realizo, pero no fue posible conectar con el broker (KeyDB) para encolar el correo.",
            "error",
        )


@app.route("/")
def index():
    libros = db_obtener_todos()
    return render_template("index.html", libros=libros)


@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        autor = request.form.get("autor", "").strip()
        genero = request.form.get("genero", "").strip()
        estado = request.form.get("estado", "Pendiente").strip()

        libro_creado = db_agregar(titulo, autor, genero, estado)
        if libro_creado:
            flash("Libro agregado correctamente a la biblioteca.", "exito")
            despachar_notificacion_correo("agregado", libro_creado)
        return redirect(url_for("index"))

    return render_template("agregar.html")


@app.route("/editar/<libro_id>", methods=["GET", "POST"])
def editar(libro_id):
    libro = db_obtener_por_id(libro_id)
    if not libro:
        flash("El libro solicitado no existe.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        autor = request.form.get("autor", "").strip()
        genero = request.form.get("genero", "").strip()
        estado = request.form.get("estado", "Pendiente").strip()

        if db_actualizar(libro_id, titulo, autor, genero, estado):
            flash("Informacion del libro actualizada correctamente.", "exito")
        return redirect(url_for("index"))

    return render_template("editar.html", libro=libro)


@app.route("/eliminar/<libro_id>", methods=["GET", "POST"])
def eliminar(libro_id):
    libro = db_obtener_por_id(libro_id)
    if not libro:
        flash("El libro que intentas eliminar no existe.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        libro_eliminado = db_eliminar(libro_id)
        if libro_eliminado:
            flash("El libro fue eliminado permanentemente.", "exito")
            despachar_notificacion_correo("eliminado", libro_eliminado)
        return redirect(url_for("index"))

    return render_template("eliminar.html", libro=libro)


@app.route("/buscar", methods=["GET"])
def buscar():
    termino = request.args.get("q", "").strip()
    criterio = request.args.get("criterio", "titulo")
    resultados = []
    busqueda_realizada = False

    if termino:
        busqueda_realizada = True
        resultados = db_buscar(termino, criterio)

    return render_template(
        "buscar.html",
        resultados=resultados,
        termino=termino,
        criterio=criterio,
        busqueda_realizada=busqueda_realizada,
    )


if __name__ == "__main__":
    app.run(debug=True)