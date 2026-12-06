# Mi Biblioteca Personal (Flask + KeyDB)

Aplicación web desarrollada en Python con **Flask** y **KeyDB** (`redis-py`) que permite administrar una biblioteca personal desde el navegador mediante formularios y vistas web.

## Puesta en marcha rápida

1. **Iniciar el servidor de KeyDB** (en el puerto `6379`, por ejemplo con Docker):
   ```bash
   docker run -d --name keydb-server -p 6379:6379 eqalpha/keydb:latest
   ```

2. **Crear entorno virtual e instalar dependencias:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configurar variables de entorno:**
   Crea un archivo `.env` en la raíz tomando como base `.env.example` (con `SECRET_KEY`, `KEYDB_HOST=localhost`, `KEYDB_PORT=6379`, `KEYDB_DB=0` y `KEYDB_PASSWORD=`).

4. **Ejecutar la aplicación:**
   ```bash
   python app.py
   ```
   Abre tu navegador en `http://127.0.0.1:5000`.

---

## Guía de uso de la aplicación

Una vez que ingresas a `http://127.0.0.1:5000`, toda la gestión de los libros se realiza desde la interfaz web:

### 1. Consultar el listado de libros
- En la página principal se muestra la tabla **Libros Registrados** con el contador total de ejemplares almacenados en KeyDB.
- Cada fila presenta el **Título**, **Autor**, **Género** y una etiqueta visual con el **Estado** de lectura (`Pendiente`, `Leyendo` o `Leído`).
- Si aún no hay libros guardados, la pantalla muestra un acceso directo para registrar el primero.

### 2. Agregar un nuevo libro
1. Haz clic en el botón **Nuevo Libro** en la barra superior (o en **Agregar el primer libro** si la lista está vacía).
2. Completa los cuatro campos del formulario:
   - **Título del libro**
   - **Autor**
   - **Género**
   - **Estado de lectura** (`Pendiente`, `Leyendo` o `Leído`)
3. Haz clic en **Guardar Cambios**.
4. El sistema validará que no haya campos vacíos ni un libro duplicado con el mismo título y autor. Si todo es correcto, redirige al listado principal y muestra una alerta verde de confirmación.

### 3. Buscar y filtrar libros
1. En la sección superior **Buscar en la biblioteca**, elige el criterio en el menú desplegable:
   - **Por Título**
   - **Por Autor**
   - **Por Género**
2. Escribe la palabra o frase que deseas buscar en el cuadro de texto y haz clic en **Filtrar**.
3. La tabla mostrará únicamente las coincidencias encontradas. Para volver a ver toda la colección, haz clic en **Limpiar**.

### 4. Editar la información de un libro
1. En la tabla principal, ubica el libro que deseas modificar y haz clic en el botón **Editar** en su columna de acciones.
2. Se abrirá el formulario con los datos actuales del libro cargados automáticamente.
3. Modifica los campos necesarios (por ejemplo, cambiar el estado de `Leyendo` a `Leído` o corregir el título/autor) y presiona **Guardar Cambios**.
4. La aplicación actualizará el registro en KeyDB y notificará el cambio en pantalla.

### 5. Eliminar un libro
1. En la tabla principal, haz clic en el botón **Eliminar** correspondiente al libro que deseas borrar.
2. Confirma la acción en el cuadro de diálogo del navegador.
3. El registro se eliminará de la base de datos y aparecerá una notificación informando que el libro fue retirado de la biblioteca.

### 6. Mensajes y alertas del sistema
En la parte superior de la pantalla aparecerán notificaciones visuales automáticas según cada acción:
- **Confirmación (verde/azul):** cuando se agrega, actualiza o elimina un libro correctamente.
- **Advertencia (amarilla):** si intentas enviar un formulario con campos vacíos.
- **Error (roja):** si intentas registrar un libro duplicado o si el servidor de KeyDB no está encendido.