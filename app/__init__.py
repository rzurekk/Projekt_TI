import logging

from flask import Flask
from flask_appbuilder import AppBuilder
from flask_appbuilder.models.sqla.base import SQLA

from .index import MyIndexView

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
app.config.from_object("config")
db = SQLA(app)
with app.app_context():
    appbuilder = AppBuilder(app, db.session, indexview=MyIndexView)
    from . import models, views
