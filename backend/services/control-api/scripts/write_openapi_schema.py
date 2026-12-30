"""Write the OpenAPI schema of the Control API to a file, for the generator of the front-end client.

'make generate-api-client' and 'make check-api-client' run it. It starts no server and needs no setting.
"""

import json
import sys
from pathlib import Path

from control_api.application import create_application


# Only the Control API has a generated client so far. With a second API, such as the Jobs API, move this script to
# 'backend/scripts/' and make it write the schema of every API.
def write_openapi_schema(output_path: Path) -> None:
    """Write the schema, and create the folder of the file when it is missing.

    Args:
        output_path: The JSON file to write.
    """
    app = create_application(
        is_production=True,
        access_log_excluded_path_prefixes=(),
    )
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )
    output_path.write_text(
        json.dumps(
            app.openapi(),
            indent=2,
        ),
    )


if __name__ == "__main__":
    write_openapi_schema(output_path=Path(sys.argv[1]))
