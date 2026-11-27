from pwdlib import PasswordHash
from datetime import datetime, timezone, timedelta
from typing import Optional

import jwt
from jwt.exceptions import InvalidTokenError

import os
from dotenv import load_dotenv
import secrets

import hashlib
import os
import hmac
import base64


password_hash = PasswordHash.recommended()
load_dotenv()


def create_token(data: dict) -> str:
	data_copy = data.copy()

	deadline = datetime.now(timezone.utc) + timedelta(minutes=int(os.getenv('TOKEN_EXPIRE_MINUTES')))
	data_copy.update({'exp' : deadline})

	return jwt.encode(data_copy, os.getenv('SECRET_KEY'), algorithm=os.getenv('ALGORITHM'))


def open_token(token: str) -> Optional[dict]:
	try:
		return jwt.decode(token, os.getenv('SECRET_KEY'), algorithms=[os.getenv('ALGORITHM')])
	except InvalidTokenError:
		return None


def hash_password(password: str):
    return password_hash.hash(password)


def check_password(password: str, hashed_password: str) -> bool:
	return password_hash.verify(password, hashed_password)




