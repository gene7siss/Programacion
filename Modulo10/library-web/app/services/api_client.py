import requests
from flask import current_app


class LibraryAPIClient:
    def __init__(self):
        self.base_url = current_app.config["API_BASE_URL"].rstrip("/")
        self.timeout = current_app.config.get("API_TIMEOUT", 5)

    def _request(self, method, path, json=None):
        url = f"{self.base_url}{path}"
        try:
            response = requests.request(
                method=method,
                url=url,
                json=json,
                timeout=self.timeout,
            )
        except requests.ConnectionError:
            return None, "No se pudo conectar con el servicio de la API."
        except requests.Timeout:
            return None, "La API tardó demasiado en responder (timeout)."
        except requests.RequestException as exc:
            return None, f"Error de red al consultar la API: {exc}"

        try:
            body = response.json()
        except ValueError:
            body = {}

        if response.status_code >= 400:
            error_msg = body.get("error") or f"Error HTTP {response.status_code} desde la API."
            return None, error_msg

        return body, None

    def get_books(self):
        body, err = self._request("GET", "/books")
        if err:
            return [], err
        return body.get("data", []), None

    def get_book(self, book_id):
        body, err = self._request("GET", f"/books/{book_id}")
        if err:
            return None, err
        return body.get("data"), None

    def create_book(self, payload):
        body, err = self._request("POST", "/books", json=payload)
        if err:
            return None, err
        return body.get("data"), None

    def update_book(self, book_id, payload):
        body, err = self._request("PUT", f"/books/{book_id}", json=payload)
        if err:
            return None, err
        return body.get("data"), None

    def delete_book(self, book_id):
        _, err = self._request("DELETE", f"/books/{book_id}")
        return err is None, err