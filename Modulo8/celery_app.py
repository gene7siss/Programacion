import os
from celery import Celery
from dotenv import load_dotenv
from flask import Flask
from flask_mail import Mail, Message
from smtplib import SMTPException

load_dotenv()


def make_celery_app():
    flask_app = Flask(__name__)
    flask_app.config["MAIL_SERVER"] = os.getenv("MAIL_SERVER", "smtp.example.com")
    flask_app.config["MAIL_PORT"] = int(os.getenv("MAIL_PORT", "587"))
    flask_app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME", "")
    flask_app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD", "")
    flask_app.config["MAIL_USE_TLS"] = os.getenv("MAIL_USE_TLS", "True").lower() == "true"
    flask_app.config["MAIL_USE_SSL"] = os.getenv("MAIL_USE_SSL", "False").lower() == "true"
    flask_app.config["MAIL_DEFAULT_SENDER"] = (
        os.getenv("MAIL_DEFAULT_SENDER")
        or os.getenv("MAIL_USERNAME")
        or "noreply@biblioteca.local"
    )

    mail_ext = Mail(flask_app)

    celery_instance = Celery(
        flask_app.import_name,
        broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
        backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0"),
    )
    celery_instance.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        broker_connection_retry_on_startup=True,
    )

    class FlaskContextTask(celery_instance.Task):
        def __call__(self, *args, **kwargs):
            with flask_app.app_context():
                return self.run(*args, **kwargs)

    celery_instance.Task = FlaskContextTask
    return celery_instance, mail_ext


celery, mail = make_celery_app()


@celery.task(
    name="celery_app.enviar_correo_evento_libro",
    bind=True,
    max_retries=3,
    default_retry_delay=10,
)
def enviar_correo_evento_libro(self, accion, destinatario, libro_datos):
    """
    Envia un correo de confirmacion cuando se agrega o elimina un libro.
    accion: 'agregado' o 'eliminado'
    """
    if not destinatario:
        return {"status": "error", "detalle": "No se configuro correo destinatario."}

    titulo = libro_datos.get("titulo") or "Sin titulo"
    autor = libro_datos.get("autor") or "No especificado"
    genero = libro_datos.get("genero") or "No especificado"
    estado = libro_datos.get("estado") or "No especificado"
    libro_id = libro_datos.get("id") or "N/A"

    if accion == "agregado":
        asunto = f"Confirmacion: Libro agregado - {titulo}"
        cuerpo = (
            "Se ha registrado un nuevo libro en tu biblioteca personal.\n\n"
            f"ID: {libro_id}\n"
            f"Titulo: {titulo}\n"
            f"Autor: {autor}\n"
            f"Genero: {genero}\n"
            f"Estado: {estado}\n"
        )
    elif accion == "eliminado":
        asunto = f"Confirmacion: Libro eliminado - {titulo}"
        cuerpo = (
            "Se ha eliminado un libro de tu biblioteca personal.\n\n"
            f"ID: {libro_id}\n"
            f"Titulo: {titulo}\n"
            f"Autor: {autor}\n"
            f"Genero: {genero}\n"
            f"Estado: {estado}\n"
        )
    else:
        return {"status": "error", "detalle": f"Accion no reconocida: {accion}"}

    try:
        mensaje = Message(
            subject=asunto,
            recipients=[destinatario],
            body=cuerpo,
        )
        mail.send(mensaje)
        return {"status": "enviado", "accion": accion, "titulo": titulo}
    except SMTPException as exc:
        try:
            raise self.retry(exc=exc)
        except self.MaxRetriesExceededError:
            return {"status": "error_smtp", "detalle": str(exc)}
    except Exception as exc:
        return {"status": "error_inesperado", "detalle": str(exc)}
    