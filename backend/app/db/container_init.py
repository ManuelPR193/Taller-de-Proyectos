import os
import shutil
import sys

from app.db.maintenance import initialize_database
from app.db.session import engine


def main():
    database_path = engine.url.database
    seed_database_path = "/seed/ecologistica.db"
    if (
        database_path
        and database_path.startswith("/app/data/")
        and not os.path.exists(database_path)
        and os.path.isfile(seed_database_path)
    ):
        shutil.copy2(seed_database_path, database_path)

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
