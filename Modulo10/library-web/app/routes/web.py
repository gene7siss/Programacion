from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.services.api_client import LibraryAPIClient

web_bp = Blueprint("web", __name__)


@web_bp.get("/")
def index():
    client = LibraryAPIClient()
    books, err = client.get_books()
    if err:
        flash(err, "danger")
    return render_template("index.html", books=books)


@web_bp.get("/books/<book_id>")
def book_detail(book_id):
    client = LibraryAPIClient()
    book, err = client.get_book(book_id)
    if err or not book:
        flash(err or "Libro no encontrado.", "danger")
        return redirect(url_for("web.index"))
    return render_template("detail.html", book=book)


@web_bp.route("/books/new", methods=["GET", "POST"])
def create_book():
    if request.method == "POST":
        payload = {
            "title": request.form.get("title", "").strip(),
            "author": request.form.get("author", "").strip(),
            "genre": request.form.get("genre", "").strip(),
        }
        client = LibraryAPIClient()
        created, err = client.create_book(payload)
        if err:
            flash(err, "danger")
            return render_template("form.html", book=payload, mode="create")

        flash(f"Libro '{created.get('title', payload['title'])}' agregado.", "success")
        return redirect(url_for("web.index"))

    return render_template("form.html", book={}, mode="create")


@web_bp.route("/books/<book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    client = LibraryAPIClient()

    if request.method == "POST":
        payload = {
            "title": request.form.get("title", "").strip(),
            "author": request.form.get("author", "").strip(),
            "genre": request.form.get("genre", "").strip(),
        }
        updated, err = client.update_book(book_id, payload)
        if err:
            flash(err, "danger")
            return render_template("form.html", book={**payload, "id": book_id}, mode="edit")

        flash("Libro actualizado correctamente.", "success")
        return redirect(url_for("web.index"))

    book, err = client.get_book(book_id)
    if err or not book:
        flash(err or "Libro no encontrado.", "danger")
        return redirect(url_for("web.index"))

    return render_template("form.html", book=book, mode="edit")


@web_bp.post("/books/<book_id>/delete")
def delete_book(book_id):
    client = LibraryAPIClient()
    ok, err = client.delete_book(book_id)
    if not ok:
        flash(err, "danger")
    else:
        flash("Libro eliminado.", "success")
    return redirect(url_for("web.index"))