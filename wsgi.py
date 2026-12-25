"""WSGI entry point: gunicorn wsgi:app   (also used by cPanel/Passenger as passenger_wsgi.py)."""
from app import app          # noqa: F401
application = app
