from errors import AppError
from security import create_access_token, hash_password, verify_password
from store import store


def register(name: str, email: str, password: str, phone: str = "") -> dict:
    email = email.strip().lower()
    if store.get_user_by_email(email):
        raise AppError("An account with that email already exists", 409)
    if len(password) < 6:
        raise AppError("Password must be at least 6 characters", 400)
    if not name.strip():
        raise AppError("Name is required", 400)
    user = store.create_user(
        {
            "id": f"user-{store.next_user_seq()}",
            "name": name.strip(),
            "email": email,
            "phone": phone.strip(),
            "password_hash": hash_password(password),
            "role": "customer",
        }
    )
    return {"access_token": create_access_token(user), "token_type": "bearer", "user": user}


def login(email: str, password: str) -> dict:
    user_row = store.get_user_by_email(email.strip().lower())
    if not user_row or not verify_password(password, user_row["password_hash"]):
        raise AppError("Wrong email or password", 401)
    public = {k: v for k, v in user_row.items() if k != "password_hash"}
    return {"access_token": create_access_token(public), "token_type": "bearer", "user": public}
