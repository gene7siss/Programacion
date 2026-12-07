import uuid
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "clave_secreta_biblioteca_personal"

libros_db = []


def db_obtener_todos():
    return libros_db


def db_obtener_por_id(libro_id):
    for libro in libros_db:
        if str(libro["id"]) == str(libro_id):
            return libro
    return None


def db_agregar(titulo, autor, genero, estado):
    nuevo_libro = {
        "id": str(uuid.uuid4())[:8],
        "titulo": titulo,
        "autor": autor,
        "genero": genero,
        "estado": estado
    }
    libros_db.append(nuevo_libro)


def db_actualizar(libro_id, titulo, autor, genero, estado):
    libro = db_obtener_por_id(libro_id)
    if libro:
        libro["titulo"] = titulo
        libro["autor"] = autor
        libro["genero"] = genero
        libro["estado"] = estado
        return True
    return False


def db_eliminar(libro_id):
    global libros_db
    inicial = len(libros_db)
    libros_db = [l for l in libros_db if str(l["id"]) != str(libro_id)]
    return len(libros_db) < inicial


def db_buscar(termino, criterio):
    termino = termino.lower().strip()
    resultados = []
    for libro in libros_db:
        if criterio == "titulo" and termino in libro["titulo"].lower():
            resultados.append(libro)
        elif criterio == "autor" and termino in libro["autor"].lower():
            resultados.append(libro)
        elif criterio == "genero" and termino in libro["genero"].lower():
            resultados.append(libro)
    return resultados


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

        db_agregar(titulo, autor, genero, estado)
        flash("Libro agregado correctamente a la biblioteca.", "exito")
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

        db_actualizar(libro_id, titulo, autor, genero, estado)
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
        db_eliminar(libro_id)
        flash("El libro fue eliminado permanentemente.", "exito")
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
        busqueda_realizada=busqueda_realizada
    )


if __name__ == "__main__":
    app.run(debug=True)