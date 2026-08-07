import os

from flask import Flask

from app.config import Config
from app.extensions import csrf, db, login_manager


def create_app(config_object=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.auth.routes import auth_bp
    from app.admin.routes import admin_bp
    from app.reports.routes import reports_bp
    from app.export.routes import export_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(export_bp)

    from flask import redirect, url_for

    @app.route("/")
    def index():
        return redirect(url_for("reports.list_entries"))

    @app.template_filter("dfmt")
    def date_format(value, fmt="%b %d, %Y"):
        if value is None:
            return ""
        return value.strftime(fmt)

    return app
