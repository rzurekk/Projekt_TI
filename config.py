import os

basedir = os.path.abspath(os.path.dirname(__file__))

CSRF_ENABLED = False
SECRET_KEY = "this-is-a-secret-key"

SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "app.db")
SQLALCHEMY_TRACK_MODIFICATIONS = False

FAB_APP_NAME = "BookVerse"
FAB_APP_THEME = "flatly.css"

AUTH_TYPE = 1  # Database Authentication
AUTH_USER_REGISTRATION = True
AUTH_USER_REGISTRATION_ROLE = "Public"
RECAPTCHA_ENABLED = False

#Translations 
BABEL_DEFAULT_LOCALE = "pl"

LANGUAGES = {
    "pl": {"flag": "pl", "name": "Polish"},
    "en": {"flag": "us", "name": "English"},
}

