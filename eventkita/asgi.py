"""ASGI config for EventKita.id project."""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventkita.settings')

application = get_asgi_application()
