from flask import Flask

from .config import Config

__version__ = "1.0.0"


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    from .main import bp as main_bp
    app.register_blueprint(main_bp)

    return app
