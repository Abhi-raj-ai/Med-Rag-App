
"""
This script checks whether Med AI can connect to PostgreSQL.
It also displays the connected database and user.
"""

import sys
from pathlib import Path

from sqlalchemy import text

# Direct execution adds scripts/ to the import path, so add the backend root
# to make the app package importable from this script as well as module mode.
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.db.session import engine


def main() -> None:
    # Open a connection to PostgreSQL.
    with engine.connect() as connection:

        # Ask PostgreSQL which database and user are connected.
        result = connection.execute(
            text(
                "SELECT current_database(), "
                "current_user, inet_server_port()"
            )
        )

        database, user, port = result.one()

    # Display the connection information.
    print("Database connection successful!")
    print("Database:", database)
    print("User:", user)
    print("Port:", port)


if __name__ == "__main__":
    main()
