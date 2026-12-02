"""Start the OpenCall website on this computer.

    .venv\\Scripts\\python run.py

Then open http://127.0.0.1:5000 in a browser. Stop it with Ctrl+C.
"""

from opencall.web import app

if __name__ == "__main__":
    # 127.0.0.1 keeps the site private to this computer.
    app.run(host="127.0.0.1", port=5000, debug=False)
