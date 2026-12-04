import os
import sys

from app.db.maintenance import initialize_database
from app.db.session import engine


def main():
    # create_all and maintenance are additive; existing rows are left intact.
    initialize_database(engine)
    os.execv(
        sys.executable,
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "0.0.0.0",
            "--port",
            "8000",
            "--proxy-headers",
        ],
    )


if __name__ == "__main__":
    main()