from DataAccessLayer.database import init_db, SessionLocal
from DataAccessLayer.models.user import User

def main():
    init_db()

    session = SessionLocal()

    user = User(username="amir", first_name="Amir", last_name="Z", password_hash="1234")
    session.add(user)
    session.commit()

    print("User added:", user)

if __name__ == "__main__":
    main()