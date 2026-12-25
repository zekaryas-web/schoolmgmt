"""School Gate (Python + MySQL). Run:  flask --app app run   or   gunicorn app:app"""
from sg.web import app                       # noqa: F401  (creates the Flask app)
from sg.views import core_pages, people, admin, finance, academic, public, staff_modules, community, classroom, ops, academic2, ai, menu_map, finance_admin, campus_ops, comm, exports   # noqa: F401  (registers the pages)
from sg.views.modkit import register_modules
from sg import api                           # noqa: F401  (registers the v2 REST API, /api/v2)
register_modules()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
