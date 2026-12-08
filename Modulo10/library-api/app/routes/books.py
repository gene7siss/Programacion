from flask import Blueprint, jsonify, request
from app.services.book_service import BookService

books_bp = Blueprint("books", __name__, url_prefix="/books")
service = BookService()


def validate_book_payload(data, partial=False):
    if not isinstance(data, dict):
        return "El cuerpo de la solicitud debe ser un objeto JSON válido."
    required_fields = ["title", "author"]
    if not partial:
        missing = [field for field in required_fields if not str(data.get(field, "")).strip()]
        if missing:
            return f"Faltan campos obligatorios: {', '.join(missing)}."
    return None


@books_bp.get("")
def get_books():
    books = service.list_books()
    return jsonify({"count": len(books), "data": books}), 200


@books_bp.get("/<book_id>")
def get_book(book_id):
    book = service.get_by_id(book_id)
    if not book:
        return jsonify({"error": "Libro no encontrado"}), 404
    return jsonify({"data": book}), 200


@books_bp.post("")
def create_book():
    payload = request.get_json(silent=True)
    error = validate_book_payload(payload, partial=False)
    if error:
        return jsonify({"error": error}), 400

    created = service.create(payload)
    return jsonify({"message": "Libro creado correctamente", "data": created}), 201


@books_bp.put("/<book_id>")
def update_book(book_id):
    payload = request.get_json(silent=True)
    error = validate_book_payload(payload, partial=True)
    if error:
        return jsonify({"error": error}), 400

    updated = service.update(book_id, payload)
    if not updated:
        return jsonify({"error": "Libro no encontrado para actualizar"}), 404

    return jsonify({"message": "Libro actualizado correctamente", "data": updated}), 200


@books_bp.delete("/<book_id>")
def delete_book(book_id):
    deleted = service.delete(book_id)
    if not deleted:
        return jsonify({"error": "Libro no encontrado para eliminar"}), 404

    return jsonify({"message": "Libro eliminado correctamente"}), 200