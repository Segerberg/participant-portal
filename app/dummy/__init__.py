"""
Dummy app blueprint
"""
from flask import Blueprint

bp = Blueprint('dummy', __name__)

from app.dummy import routes, api