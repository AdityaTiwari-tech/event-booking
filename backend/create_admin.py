"""Create an admin account, or promote an existing user."""
from getpass import getpass

from app.database import Base, SessionLocal, engine
from app.models import User
from app.routers.auth import find_user
from app.schemas import Credentials
from app.security import password_hasher


def main():
    data = Credentials(email=input("Admin email: "),
                       password=getpass("Password (8+ characters): "))
    Base.metadata.create_all(engine)

    with SessionLocal() as db:
        user = find_user(db, data.email)
        if not user:
            user = User(email=data.email.lower(),
                        password_hash=password_hasher.hash(data.password))
            db.add(user)
        user.role = "admin"
        db.commit()
    print("Admin ready:", data.email)


if __name__ == "__main__":
    main()