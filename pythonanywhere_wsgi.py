"""
Konfigurasi file WSGI siap pakai untuk deployment EventKita.id di PythonAnywhere.
Salin seluruh isi file ini ke WSGI configuration file pada tab Web di PythonAnywhere.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Otomatis mengarah ke /home/<username_pythonanywhere>/eventkita
PROJECT_PATH = Path.home() / 'eventkita'

if str(PROJECT_PATH) not in sys.path:
    sys.path.insert(0, str(PROJECT_PATH))

# Muat file .env production (DJANGO_DEBUG=False)
load_dotenv(PROJECT_PATH / '.env')

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eventkita.settings')

from django.core.wsgi import get_wsgi_application  # noqa: E402
application = get_wsgi_application()
