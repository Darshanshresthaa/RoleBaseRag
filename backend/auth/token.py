import os
import jwt

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECURE_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")
EXPIRATION_MINUTES = int(os.getenv("JWT_EXPIRATION_MINUTE"))


def create_access_token(user_id: int):

    current_time = datetime.now(timezone.utc)

    expire_time = current_time + timedelta(
        minutes=EXPIRATION_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": current_time,
        "exp": expire_time
    }

    token = jwt.encode(
        payload=payload,
        key=SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token



def decode_access_token(token: str):

    try:
        payload = jwt.decode(
            jwt=token,
            key=SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except jwt.ExpiredSignatureError:
        # token is too old
        return None

    except jwt.InvalidTokenError:
        # token is fake, broken, or has a wrong signature
        return None
