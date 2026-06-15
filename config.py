import os

basedir = os.path.abspath(os.path.dirname(__file__))

CSRF_ENABLED = False
SECRET_KEY = "this-is-a-secret-key"

SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or ("sqlite:///" + os.path.join(basedir, "app.db"))
SQLALCHEMY_TRACK_MODIFICATIONS = False
APP_NAME = "Booktokex Polska Sp. z o.o. Sp. K."
APP_THEME = "cyborg.css"

AUTH_TYPE = 1  # Database Authentication
AUTH_USER_REGISTRATION = False
AUTH_USER_REGISTRATION_ROLE = "Public"
RECAPTCHA_ENABLED = False

#Translations 
BABEL_DEFAULT_LOCALE = "pl"

LANGUAGES = {
    "pl": {"flag": "pl", "name": "Polish"},
    "en": {"flag": "gb", "name": "English"},
}

