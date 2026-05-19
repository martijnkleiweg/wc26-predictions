import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app():
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
        "DATABASE_URL", "sqlite:///wc26.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Affiliate config
    app.config["DRAFTKINGS_AFFILIATE_URL"] = os.getenv(
        "DRAFTKINGS_AFFILIATE_URL",
        "https://sportsbook.draftkings.com/?ref=YOUR_ID",
    )
    app.config["FANDUEL_AFFILIATE_URL"] = os.getenv(
        "FANDUEL_AFFILIATE_URL",
        "https://www.fanduel.com/join?ref=YOUR_ID",
    )

    db.init_app(app)

    from . import routes

    app.register_blueprint(routes.bp)

    return app
