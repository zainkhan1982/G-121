from flask import Blueprint

bp = Blueprint('doctors', __name__)

from app.doctors import routes