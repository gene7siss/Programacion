class BookService:
    def __init__(self):
        self._books = []
        self._next_id = 1

    def list_books(self):
        return list(self._books)

    def get_by_id(self, book_id):
        for book in self._books:
            if book["id"] == str(book_id):
                return book
        return None

    def create(self, payload):
        book = {
            "id": str(self._next_id),
            "title": str(payload.get("title", "")).strip(),
            "author": str(payload.get("author", "")).strip(),
            "genre": str(payload.get("genre", "")).strip(),
        }
        self._next_id += 1
        self._books.append(book)
        return book

    def update(self, book_id, payload):
        book = self.get_by_id(book_id)
        if not book:
            return None

        for field in ("title", "author", "genre"):
            if field in payload and payload[field] is not None:
                book[field] = str(payload[field]).strip()
        return book

    def delete(self, book_id):
        book = self.get_by_id(book_id)
        if not book:
            return False
        self._books.remove(book)
        return True