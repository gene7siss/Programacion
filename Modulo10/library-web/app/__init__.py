from flask import Flask
from config import Config
from app.routes.web import web_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(web_bp)
    return app