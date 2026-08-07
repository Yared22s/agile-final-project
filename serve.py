"""Run the app with waitress, a production-ready WSGI server.

Usage: python serve.py
Env vars: HOST (default 0.0.0.0), PORT (default 5000)
"""
import os

from waitress import serve

from app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    print(f"Serving on http://{host}:{port}")
    serve(app, host=host, port=port)
