"""Entry module of the Control API: the server imports it to find 'app'.

It is the one module that works when it is imported: it reads the settings, configures the logging and builds
the application. So nothing else imports it. A test builds its own application with 'create_application'.

Start the server with the import string 'control_api.main:app', never with a file path. 'configure_logging'
explains why.
"""

from caradoc_core.logging.configuration import configure_logging
from caradoc_core.settings.core import CoreSettings

from control_api.application import create_application

settings = CoreSettings()

configure_logging(
    service_name="control-api",
    is_production=settings.is_production,
    level=settings.log_level,
)

app = create_application(
    is_production=settings.is_production,
    access_log_excluded_path_prefixes=settings.access_log_excluded_path_prefixes,
)
