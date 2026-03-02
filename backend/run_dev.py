import os
import sys

# Ensure backend dir is on sys.path so 'app' package is importable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from uvicorn import run

from app.main import app as application


if __name__ == '__main__':
    # run uvicorn with the application object to avoid import issues in reloader
    # use reload=False to prevent uvicorn spawning subprocesses that re-import the module
    run(application, host='127.0.0.1', port=8002, reload=False, log_level='info')
