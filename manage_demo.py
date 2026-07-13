import argparse
import logging

from sqlalchemy.orm import Session

from app.db.database import Base, engine
from app.db.models import User

parser = argparse.ArgumentParser(description="A simple CLI tool template.")

parser.add_argument(
    "-d", "--drop_db", action="store_true", help="Recreate database tables"
)
parser.add_argument("-u", "--add_users", action="store_true", help="Add sample users")

args = parser.parse_args()

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(filename)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def recreate_db() -> None:
    try:
        logger.info("Database tables recreation.")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables recreated successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")


def create_users() -> None:
    logger.info("Adding users.")
    with Session(engine) as session:
        users = [
            User(name="Test_1", email="Test_1@example1.com", api_key="test"),
            User(name="Test_2", email="Test_2@example2.com", api_key="test2"),
            User(name="Test_3", email="Test_3@example3.com", api_key="test3"),
        ]
        session.add_all(users)
        session.commit()
        logger.info("Users added successfully.")


if __name__ == "__main__":
    if args.drop_db:
        recreate_db()
    if args.add_users:
        create_users()
