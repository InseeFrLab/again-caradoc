"""Structlog custom processors.

A processor receives three arguments: the wrapped logger, the name of the log method that was called,
ex: "info", and the event dict. It returns the event dict, which goes to the next processor.

Our processors change the event dict in place. This is the structlog convention, and it is safe:
structlog gives each processor chain its own copy of the event dict.
"""

from asgi_correlation_id import correlation_id
from structlog.typing import EventDict, Processor, WrappedLogger


def build_service_name_processor(service: str) -> Processor:
    """Build the processor that adds the service name.

    "Service" is the usual logging word for the program that writes the logs, whatever its kind: an API
    and a worker are both services. OpenTelemetry, for one, names this field 'service.name'.

    Args:
        service: The name of the program that writes the logs, ex: "control-api"

    Returns:
        A structlog processor that stamps the service name onto every event.
    """

    def processor(
        _logger: WrappedLogger,
        _method_name: str,
        event_dict: EventDict,
    ) -> EventDict:
        """Add the service name to the log event dict.

        Args:
            _logger: Unused. Required by the structlog processor signature.
            _method_name: Unused. Required by the structlog processor signature.
            event_dict: The current log event dictionary.

        Returns:
            The event dictionary with the service name added.
        """
        event_dict["service"] = service
        return event_dict

    return processor


def drop_uvicorn_color_message_processor(
    _logger: WrappedLogger,
    _method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Drop the 'color_message' key that uvicorn adds to some of its logs.

    It repeats the message with ANSI color codes, which are noise anywhere but in a terminal.

    Args:
        _logger: Unused. Required by the structlog processor signature.
        _method_name: Unused. Required by the structlog processor signature.
        event_dict: The current log event dictionary.

    Returns:
        The event dictionary without the 'color_message' key.
    """
    event_dict.pop("color_message", None)
    return event_dict


def add_request_id_processor(
    _logger: WrappedLogger,
    _method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Add the request ID to the log event dict.

    The ID comes from 'asgi_correlation_id', which calls it a correlation ID. We log it as 'request_id',
    the name the API error body uses, so one search finds both.

    Args:
        _logger: Unused. Required by the structlog processor signature.
        _method_name: Unused. Required by the structlog processor signature.
        event_dict: The current log event dictionary.

    Returns:
        The event dictionary, with the request ID added when there is one.
    """
    if request_id := correlation_id.get():
        event_dict["request_id"] = request_id
    return event_dict
