# Biblioteca Personal — Arquitectura Desacoplada (API RESTful + Cliente Flask)

Este proyecto divide la aplicación de biblioteca personal en **dos servicios independientes** que se comunican por HTTP enviando y recibiendo **JSON**:

- **`library-api` (puerto `5001`)**: Es el **backend de datos** (API RESTful en Flask). Gestiona las operaciones CRUD de libros bajo `/books` y devuelve respuestas JSON con códigos de estado HTTP (`200`, `201`, `400`, `404`).
- **`library-web` (puerto `5000`)**: Es el **cliente web** en Flask. Renderiza las vistas HTML, utiliza la biblioteca `requests` para hablar con `library-api`, maneja errores de conexión/respuesta y muestra mensajes `flash` de éxito o error al usuario.

## Instalación de dependencias

1. Instala las dependencias de cada servicio:

**Bash**

```shell
cd Modulo10/library-api
pip install -r requirements.txt
```

**Bash**

```shell
cd ../library-web
pip install -r requirements.txt
```

## Cómo Ponerlo a Correr

Es obligatorio tener **ambos servicios encendidos al mismo tiempo**, ya que el cliente web (`5000`) depende de la API (`5001`) para leer, crear, editar o borrar libros.

### 1. En Desarrollo (Dos Terminales)

**Terminal 1 — Levantar la API RESTful (`library-api` en `:5001`):**

**PowerShell**

```powershell
cd C:\Users\7muim\Downloads\Modulo10\library-api
python run.py
```

**Terminal 2 — Levantar el Cliente Web (`library-web` en `:5000`):**

**PowerShell**

```powershell
cd C:\Users\7muim\Downloads\Modulo10\library-web
python run.py
```

Luego abre en tu navegador **`http://127.0.0.1:5000`** (o la dirección IP local mostrada en consola).

### 2. Flujo de Funcionamiento al Registrar un Libro

1. Entras al catálogo en `http://127.0.0.1:5000` (`library-web`).
2. Envías el formulario de nuevo libro (`title`, `author`, `genre`).
3. `library-web` hace una petición `POST` a `http://127.0.0.1:5001/books` usando `requests`.
4. `library-api` valida los datos, guarda el libro y responde con JSON y estado `201`.
5. `library-web` redirige a `/` y muestra el mensaje de éxito junto con el libro actualizado.

### 3. Levantar Nginx como proxy inverso (puerto `80` en Windows)

Asegúrate de tener extraído Nginx (por ejemplo en `C:\Users\7muim\Downloads\nginx-1.31.10\nginx-1.31.10`) y de haber colocado la configuración en `conf\nginx.conf`:

**Nginx**

```nginx
worker_processes  1;

events {
    worker_connections  1024;
}

http {
    include       mime.types;
    default_type  application/octet-stream;
    sendfile      on;

    server {
        listen       80;
        server_name  localhost;

        location / {
            proxy_pass http://127.0.0.1:5000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        location /api/ {
            proxy_pass http://127.0.0.1:5001/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

Valida e inicia Nginx desde la carpeta donde está `nginx.exe`:

**PowerShell**

```powershell
.\nginx.exe -t
start nginx
```

### Comandos útiles de Nginx en Windows

- Verificar procesos activos: `Get-Process nginx`
- Recargar configuración tras cambios: `.\nginx.exe -s reload`
- Detener Nginx: `.\nginx.exe -s quit`

## Verificación

- Interfaz web vía Nginx: `http://localhost` (o directa en `http://127.0.0.1:5000`)
- Endpoints de la API vía Nginx: `http://localhost/api/books` (o directa en `http://127.0.0.1:5001/books`)
- Prueba sugerida: crear un libro desde la interfaz web, comprobar que aparece en el listado y verificar que se refleja en `/api/books`.