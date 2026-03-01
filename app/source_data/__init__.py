"""Source data blueprint."""
from flask import Blueprint

bp = Blueprint('source_data', __name__)

from app.source_data import routes
