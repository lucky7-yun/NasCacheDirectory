import os

# Package shim so top-level import 'app' resolves to backend/app when running from workspace root
HERE = os.path.dirname(__file__)
BACKEND_APP = os.path.abspath(os.path.join(HERE, '..', 'backend', 'app'))
if os.path.isdir(BACKEND_APP) and BACKEND_APP not in __path__:
    __path__.insert(0, BACKEND_APP)
