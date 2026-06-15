import logging

from flask import Flask
from flask_appbuilder import AppBuilder
from flask_appbuilder.models.sqla.base import SQLA
from flask_migrate import Migrate

from .index import MyIndexView

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
app.config.from_object("config")
db = SQLA(app)
migrate = Migrate(app, db, render_as_batch=True)
from sqlalchemy import text

with app.app_context():
    appbuilder = AppBuilder(app, db.session, indexview=MyIndexView)
    from . import models, views
