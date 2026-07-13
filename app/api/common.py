import logging

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db.database import engine, get_db
from app.db.models import User

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(filename)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def get_current_user(api_key: str = Header(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.api_key == api_key).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return user


def create_demo_users():
    logger.info("Adding sample users for demo.")
    with Session(engine) as session:
        users = [
            User(name="Test_1", email="Test_1@example1.com", api_key="test"),
            User(name="Test_2", email="Test_2@example2.com", api_key="test2"),
            User(name="Test_3", email="Test_3@example3.com", api_key="test3"),
        ]
        session.add_all(users)
        session.commit()
        logger.info(f"Users added successfully: \n{users}")
