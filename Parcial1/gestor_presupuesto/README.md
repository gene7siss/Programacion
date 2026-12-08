# Sistema de Registro de Presupuesto

Aplicación de escritorio desarrollada en Python mediante Tkinter y SQLite, que permite registrar, buscar, editar y eliminar artículos de un presupuesto.

## Ejecución del programa

Para ejecutar el programa, abre una terminal en la carpeta donde se encuentra el archivo Python y ejecuta:

```bash
python nombre_archivo.py
```

Al iniciar la aplicación, se crea automáticamente la base de datos `presupuesto.db` y la tabla `articulos`, si todavía no existen.

## Uso del sistema

### Registrar artículos

Completa los siguientes campos:

- Nombre.
- Categoría.
- Cantidad.
- Precio unitario.
- Descripción.

Presiona **Registrar artículo** para guardar la información.

### Buscar artículos

Selecciona el criterio de búsqueda:

- Nombre.
- Categoría.

Escribe el término que deseas buscar y presiona **Buscar**.

Para visualizar todos los registros nuevamente, utiliza el botón **Ver todos**.

### Editar artículos

Selecciona un artículo de la tabla y presiona **Editar seleccionado**.

Los datos aparecerán en el formulario. Realiza las modificaciones necesarias y presiona **Guardar cambios**.

### Eliminar artículos

Selecciona un artículo de la tabla y presiona **Eliminar**.

El sistema solicitará confirmación antes de eliminar el registro.

### Limpiar campos

Presiona **Limpiar campos** para vaciar el formulario.

## Cálculo del presupuesto

El sistema calcula automáticamente:

- El subtotal de cada artículo, multiplicando la cantidad por el precio unitario.
- El total general del presupuesto, sumando los subtotales de los artículos registrados.

## Base de datos

El sistema utiliza SQLite mediante el archivo:

`presupuesto.db`

La tabla utilizada es `articulos` y contiene los siguientes campos:

| Campo | Tipo |
|---|---|
| id | INTEGER |
| nombre | TEXT |
| categoria | TEXT |
| cantidad | INTEGER |
| precio_unitario | REAL |
| descripcion | TEXT |

## Validaciones

- El nombre, la categoría y la descripción son obligatorios.
- La cantidad debe ser un número entero mayor que cero.
- El precio unitario debe ser un número mayor o igual a cero.
- Se solicita confirmación antes de eliminar un artículo.
- Se muestran mensajes de advertencia cuando los datos introducidos no son válidos.