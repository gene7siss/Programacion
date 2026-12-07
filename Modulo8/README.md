# Biblioteca Personal con Flask, Celery y KeyDB

Aplicacion web en Python con Flask para gestionar una biblioteca personal (listar, agregar, editar, eliminar y buscar libros), con persistencia de datos en KeyDB y envio asincrono de notificaciones por correo electronico mediante Celery y Flask-Mail.

## Por que aparece el aviso de Celery y como funciona el correo

Cuando agregas o eliminas un libro en la aplicacion, veras el mensaje indicando que la tarea de envio de correo fue enviada a Celery. Eso ocurre porque el envio del correo no se hace dentro de la misma peticion HTTP de la pagina web, sino que se delega a un proceso en segundo plano (`celery_app.py`) a traves de KeyDB como broker de mensajes:

1. La vista en `app.py` guarda o elimina el libro en KeyDB (base `/1`, hash `biblioteca:libros`) y llama a `enviar_correo_evento_libro.delay(...)`.
2. KeyDB (base `/0`) guarda esa tarea en cola y responde de inmediato para que la pagina web cargue rapido sin quedarse esperando al servidor de correo.
3. El worker de Celery toma la tarea desde KeyDB y ejecuta el envio del correo con `Flask-Mail` usando los datos del libro (ID, titulo, autor, genero y estado). Si el servidor SMTP falla o tarda, Celery reintenta automaticamente en segundo plano sin trabar la aplicacion.

La aplicacion no tiene una cuenta de correo fija en el codigo ni pide un correo en los formularios porque todo se configura desde el archivo `.env`

## Como instalar, ejecutar y usar el programa

Asegurate de tener un archivo `.env` en la raiz del proyecto (puedes basarte en `env.example` y colocar datos SMTP reales si deseas recibir correos reales, o valores de ejemplo para probar el encolado). Luego ejecuta los siguientes pasos en orden:

### 1. Instalar las dependencias

Abre una terminal en la carpeta raiz del proyecto e instala las dependencias necesarias en Python:

```bash
python -m pip install -r requirements.txt

Si prefieres aislar el entorno en un virtual environment antes de instalar:

- En Windows (PowerShell):

**PowerShell**

```powershell
python -m venv venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## 2. Iniciar KeyDB (puerto 6379)

Levanta el contenedor de KeyDB en Docker (usa docker run la primera vez que lo creas, o docker start keydb si el contenedor ya existe):

**Bash**

```bash
docker run -d --name keydb -p 6379:6379 eqalpha/keydb:latest

docker start keydb
```

Puedes comprobar que esta activo con:

**Bash**

```bash
docker ps
```

## 3. Iniciar el worker de Celery

Abre una terminal en la carpeta raiz del proyecto y arranca el worker (dejala abierta para ver como procesa las tareas en segundo plano):

- En Windows:
- Bash
- \

```bash
python -m celery -A celery_app.celery worker --loglevel=info --pool=solo
```

## 4. Iniciar la aplicacion Flask

Abre una segunda terminal en la carpeta raiz del proyecto y ejecuta:

**Bash**

```bash
python app.py
```

## 5. Usar y probar el programa

1. Abre [http://127.0.0.1:5000](http://127.0.0.1:5000) en tu navegador.
2. Utiliza las vistas para listar, agregar, editar, eliminar y buscar libros (por titulo, autor o genero).
3. Los libros quedan almacenados en KeyDB (base /1, hash biblioteca:libros), por lo que no se borran al detener y volver a iniciar app.py mientras no elimines el contenedor keydb.
4. Al agregar o eliminar un libro:

   - En el navegador veras el mensaje de confirmacion de la accion y el aviso de que la tarea de envio de correo fue enviada a Celery.
   - En la terminal del worker de Celery veras la ejecucion de celery_app.enviar_correo_libro / enviar_correo_evento_libro con los datos del libro (o el error de conexion/autenticacion SMTP si dejaste credenciales de ejemplo en .env).
   - En la bandeja de entrada configurada en .env recibiras la notificacion si configuraste un servidor SMTP y credenciales validas.