"""Centralized logging configuration."""

import logging
import sys
from importlib.util import find_spec
from pathlib import Path

import structlog

from caradoc_core.logging.processors import (
    add_request_id_processor,
    build_service_name_processor,
    drop_uvicorn_color_message_processor,
)
from caradoc_core.types.log_level import LogLevel

# Libraries whose stack frames are folded in the dev console tracebacks: such a frame stays as one line,
# without its source code, so a traceback shows application code instead of framework internals.
# Dev only: the production transformer has no such option.
# This does not silence their logs, use 'loggers_log_level' for that.
_DEFAULT_DEV_TRACEBACK_FOLDED_LIBRARIES: tuple[str, ...] = (
    "uvicorn",
    "starlette",
    "fastapi",
    "logging",
    "structlog",
    "asgi_correlation_id",
    # The standard library module behind 'with' blocks, ex: '@asynccontextmanager'.
    # Its frames appear each time an error crosses such a block.
    "contextlib",
)

# Loggers limited by default to their warnings and errors. Either they duplicate what we already log,
# ex: uvicorn access logs repeat the request middleware entry, or they are simply too verbose to read,
# ex: every SQL statement.
_DEFAULT_LOGGERS_LOG_LEVEL: dict[str, LogLevel] = {
    "uvicorn.access": "WARNING",
    "sqlalchemy.engine": "WARNING",
}

# Loggers whose logs are forced to go up to the root logger, so that they come out through our handler,
# in our format, like every other log.
# A library can give its loggers a handler of their own and turn their propagation off: their logs then
# keep the format of the library and never reach our handler. 'configure_logging' removes the handlers of
# the loggers listed here, and turns their propagation back on.
# For example, uvicorn does this for 'uvicorn' and 'uvicorn.access'. 'uvicorn.error' needs no entry: it
# has no handler of its own, so its logs go up to 'uvicorn'.
_LOGGERS_FORCED_TO_PROPAGATE: tuple[str, ...] = (
    "uvicorn",
    "uvicorn.access",
)


def _find_library_paths(library_names: tuple[str, ...]) -> tuple[str, ...]:
    """Find where each library lives on disk.

    A library that is not installed is left out, so one list of names serves every service and worker.

    Args:
        library_names: Import names of the libraries, ex: ("uvicorn", "starlette")

    Returns:
        One path per installed library: its folder for a package, its file for a single-file module.
    """
    # The spec of a library says where it would be loaded from. It is None when the library is not installed.
    specs = [find_spec(library_name) for library_name in library_names]

    # 'origin' is the absolute path of the file a library is loaded from: for a package, its '__init__.py'.
    origins = [spec.origin for spec in specs if spec is not None]

    # A spec can have no file behind it, ex: a folder with no '__init__.py'. Such a library is left out too.
    origin_paths = [Path(origin) for origin in origins if origin is not None]

    # A package is its whole folder, so we return the folder. A single-file module keeps the path of its file.
    return tuple(
        str(origin_path.parent if origin_path.name == "__init__.py" else origin_path) for origin_path in origin_paths
    )


def configure_logging(
    service_name: str,
    is_production: bool,
    level: LogLevel = "INFO",
    loggers_log_level: dict[str, LogLevel] | None = None,
    dev_traceback_show_locals: bool = False,
    dev_traceback_width: int = 120,
    dev_traceback_folded_libraries: tuple[str, ...] = _DEFAULT_DEV_TRACEBACK_FOLDED_LIBRARIES,
) -> None:
    """Configure unified logging for a service or a worker.

    The configuration aligns logs originating from both structlog and python standard logging library.
    All logs go through a series of processors and are eventually formatted using a 'ProcessorFormatter',
    which is responsible for formatting all log entries (structlog and 3rd party ones) with structlog renderers.

    It also injects the request ID to the log entry being manipulated.

    The setup also accounts for the environment it is running on, providing nicely formatted output for dev,
    while efficient JSON structure for production.

    The three 'dev_traceback' arguments only act in dev: they tune how the dev console draws a traceback.

    Call it after the libraries listed in '_LOGGERS_FORCED_TO_PROPAGATE' have set up their loggers. Called
    before that, this function changes nothing for them: the library puts its handlers back, and its logs
    keep their own format.
    For example, in a service, uvicorn sets up its loggers when it starts. Two places are late enough:
    - The loading of the application module, when the server is started with an import string,
      ex: 'fastapi run --entrypoint control_api.main:app'. Not when the 'fastapi' command is given a file
      path, ex: 'fastapi run src/control_api/main.py': it then loads the module itself, before it starts
      uvicorn.
    - The application lifespan, whatever the command. The first two lines of uvicorn are then already
      written, in its own format.

    Args:
        service_name: The name of the program that writes the logs, an API or a worker, ex: "control-api".
            "Service" is the usual logging word for such a program, whatever its kind
        is_production: Whether the service is running on the production environment
        level: The logging level as string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        loggers_log_level: The log level of specific loggers, by logger name, merged over
            '_DEFAULT_LOGGERS_LOG_LEVEL' so a service only states what it wants to change,
            e.g., {"uvicorn.access": "WARNING"}
        dev_traceback_show_locals: Whether to display local variables for each error frame
        dev_traceback_width: Terminal print width
        dev_traceback_folded_libraries: Libraries to fold in tracebacks
            (keeping the focus on application code)
    """
    # ------------------------------------------------------------------------------------------------------------------
    # Defining shared processors ---------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # We start by defining a list of shared processors
    # Both structlog logs and standard library logs go through them, so both come out with the same fields
    # 'shared_processors' contains pure log enrichment processors: each one adds or removes a field,
    # none of them renders the log, and none of them depends on the environment
    shared_processors = [
        # We start by merging the context variables into the event dict: the values bound with
        # 'structlog.contextvars.bind_contextvars()', ex: a job ID bound once when a job starts.
        # Every log written afterwards in the same request or task carries them.
        structlog.contextvars.merge_contextvars,
        # We add the request ID, when the log is written while a request is being handled
        add_request_id_processor,
        # Let's insert the service name
        build_service_name_processor(service_name),
        # We'll add both the logger name and the level, under the 'logger' and 'level' keys
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        # We add the function name and the line number.
        # The module and the file name are left out because they repeat the logger name,
        # ex: the logger 'control_api.routes.sources' already says module 'sources' and file 'sources.py'.
        structlog.processors.CallsiteParameterAdder(
            [
                structlog.processors.CallsiteParameter.FUNC_NAME,
                structlog.processors.CallsiteParameter.LINENO,
            ]
        ),
        # We'll add the date of the log under the 'timestamp' key, in ISO 8601 format and in UTC
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        # For a log coming from the standard library, we copy into the event dict the values passed in
        # the 'extra' parameter of the log call, ex: logger.info("...", extra={"job_id": job_id}).
        # Without it, those values would not appear in the output.
        structlog.stdlib.ExtraAdder(),
        # uvicorn passes a 'color_message' value in the 'extra' of some of its logs: a duplicate of the
        # message with noisy ANSI color characters. 'ExtraAdder' has just copied it, so we drop it here.
        drop_uvicorn_color_message_processor,
    ]

    # ------------------------------------------------------------------------------------------------------------------
    # Defining renderer processors -------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # The following set of processors will be fed to 'ProcessorFormatter'
    # They run on every log, from structlog or from the standard library, once it carries all its fields
    # These processors are closely related to rendering, and they are the only ones that depend on the
    # environment
    # More specifically, the last processor of the list must be the one that consumes the event dict
    # and produces the final log string
    renderer_processors = [
        # 'ProcessorFormatter' adds two fields to the event dict before it runs these processors:
        # - '_from_structlog': indicating whether the log comes from structlog
        # - '_record': the 'logging.LogRecord' of the log, from which a processor can read more information
        # They are meant for the processors, not for the output: the convenient 'remove_processors_meta'
        # drops them
        structlog.stdlib.ProcessorFormatter.remove_processors_meta,
        # In production only, this replaces the 'exc_info' field with an 'exception' one holding a
        # structured traceback, which a JSON aggregator can read.
        # Not in dev: there, 'exc_info' must reach the console renderer untouched, because that renderer
        # draws the traceback itself.
        #
        # We build the transformer ourselves instead of using 'structlog.processors.dict_tracebacks':
        # that shortcut defaults to 'show_locals=True', which writes every frame local variable into the
        # log. For example, a failure anywhere in an auth flow would then publish the password, the raw
        # token and the email in plain text. So locals are always off here, whatever the service asks for:
        # 'dev_traceback_show_locals' is a dev only convenience and never reaches production.
        *(
            [
                structlog.processors.ExceptionRenderer(
                    structlog.tracebacks.ExceptionDictTransformer(
                        show_locals=False,
                    ),
                ),
            ]
            if is_production
            else []
        ),
        # In production, logs will be rendered as JSON, while in development, we'll rely on 'ConsoleRenderer'
        # 'default=str' says how to write a value JSON does not know, ex: a UUID or a date: as its plain text.
        # Without it, structlog writes the Python form of the value, "UUID('0193...')" and not "0193...",
        # so an exact search on an ID finds nothing.
        structlog.processors.JSONRenderer(default=str)
        if is_production
        else structlog.dev.ConsoleRenderer(
            exception_formatter=structlog.dev.RichTracebackFormatter(
                show_locals=dev_traceback_show_locals,
                width=dev_traceback_width,
                # Rich's 'suppress' option takes paths, so the library names are turned into paths first
                suppress=_find_library_paths(dev_traceback_folded_libraries),
            ),
        ),
    ]

    # ------------------------------------------------------------------------------------------------------------------
    # Configuring structlog --------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # We initialize 'structlog' globally at app startup via the 'configure' method,
    # so that every module can simply call 'structlog.get_logger()' with no further setup
    # and benefit from the configuration in place
    # The setup follows the structlog documentation:
    # doc section: 'Rendering using structlog-based formatters within logging'
    # https://www.structlog.org/en/stable/standard-library.html#rendering-using-structlog-based-formatters-within-logging
    structlog.configure(
        # All structlog logs will go through the following set of processors
        processors=[
            # A log below the level of its logger is dropped here, before any other processor runs.
            # Without it, a debug log would go through every processor, and only then be dropped by the
            # standard library.
            # It must stay out of 'shared_processors'. Those also run inside 'ProcessorFormatter', for the
            # logs coming from the standard library, and this processor cannot work there: it has no
            # logger to ask, and the structlog documentation warns that dropping a log inside a formatter
            # crashes the application. Such logs do not need it anyway: their own logger has already
            # filtered them.
            structlog.stdlib.filter_by_level,
            # A structlog log can be written the standard library way: logger.info("hello %s", name).
            # This merges such arguments into the message, as the standard library would.
            # It is not part of 'shared_processors' either: a log coming from the standard library
            # reaches the formatter with its message already merged.
            structlog.stdlib.PositionalArgumentsFormatter(),
            *shared_processors,
            # 'wrap_for_formatter' must be the last processor, as stated in the documentation.
            # It does not render anything: it wraps the event dict in the form 'ProcessorFormatter'
            # expects. The rendering happens later, in that formatter, which is how structlog logs and
            # standard library logs end up rendered the same way.
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        # 'wrapper_class' is the bound logger that you get back from
        # 'get_logger()'. This one imitates the API of 'logging.Logger':
        # same method names, so it can replace a standard library logger in existing code.
        wrapper_class=structlog.stdlib.BoundLogger,
        # The factory that creates the underlying logger, the one each bound logger wraps
        # It creates a 'logging.Logger' instance, which is what plugs structlog into the standard logging library
        # 'logger_factory' is used to create wrapped loggers that are used for
        # OUTPUT. This one returns a 'logging.Logger'. The final value from the
        # final processor (here the event dict wrapped by 'wrap_for_formatter')
        # will be passed to the method of the same name as that you've called on
        # the bound logger: 'info()' on the bound logger ends as 'info()' on the 'logging.Logger'.
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # ------------------------------------------------------------------------------------------------------------------
    # Formatting log entries -------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # All logs go through the 'ProcessorFormatter': structlog's own implementation of a 'logging.Formatter',
    # able to format log entries from both structlog and logging
    formatter = structlog.stdlib.ProcessorFormatter(
        # 'foreign_pre_chain' acts as a catch-up: it runs only on the logs that do not come from structlog,
        # to give them the fields that structlog logs already have
        foreign_pre_chain=shared_processors,
        # These run on every log, after that
        processors=renderer_processors,
    )

    # ------------------------------------------------------------------------------------------------------------------
    # Standard logging wiring ------------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # We create a handler that will write log messages to stdout.
    handler = logging.StreamHandler(sys.stdout)

    # We tie the formatter to the handler
    handler.setFormatter(formatter)

    # We take the root logger of Python's standard logging: the logs of every other logger go up to it,
    # except those of a logger that turned its propagation off
    root_logger = logging.getLogger()

    # We clear existing handlers, ours from an earlier call or anyone else's, so that each log is written
    # once, by our handler
    root_logger.handlers = []

    # We drop any log below the 'level' threshold. A logger that has its own level keeps it, see below.
    root_logger.setLevel(level)

    # We attach the handler to the root logger
    root_logger.addHandler(handler)

    # Some libraries give their loggers a handler of their own and turn their propagation off, ex: uvicorn.
    # For each such logger we list, we remove its handlers and turn its propagation back on, so that its
    # logs go up to the root logger and come out like every other log.
    # This only holds when it runs after the library has set up its loggers, otherwise the library puts
    # its handlers back: the docstring says where to call 'configure_logging'.
    for logger_name in _LOGGERS_FORCED_TO_PROPAGATE:
        logger_forced_to_propagate = logging.getLogger(logger_name)
        logger_forced_to_propagate.handlers = []
        logger_forced_to_propagate.propagate = True

    # ------------------------------------------------------------------------------------------------------------------
    # Setting the level of specific loggers ----------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------------------------------------

    # We can also set a specific log level for some loggers, each one found by its name
    # A logger name is often the module path of a library, but it can be one of ours too
    # For example, we can reduce the verbosity of the 'uvicorn.access' logger with the key-value pair
    # "uvicorn.access": "WARNING"
    # Service overrides win, but a service that passes nothing still gets the defaults
    logger_levels = {
        **_DEFAULT_LOGGERS_LOG_LEVEL,
        **(loggers_log_level or {}),
    }

    for logger_name, logger_level in logger_levels.items():
        logging.getLogger(logger_name).setLevel(logger_level)

    # Python warnings go to stderr unformatted by default, ex: a DeprecationWarning.
    # This routes them through the 'py.warnings' logger so they come out structured like everything else.
    logging.captureWarnings(True)

    # We are now ready to output a log and test out the configuration!
    # 'structlog.stdlib.get_logger' is the same call as 'structlog.get_logger', with type hints on top
    logger = structlog.stdlib.get_logger(__name__)
    logger.info("logging_configured")
