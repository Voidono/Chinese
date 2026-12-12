import os
import secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from fastapi import HTTPException, Request

hasher = PasswordHasher(time_cost=2, memory_cost=32768, parallelism=2)

def hash_password(raw):
    return hasher.hash(raw)

def verify_password(saved, raw):
    try:
        return hasher.verify(saved, raw)
    except (VerifyMismatchError, VerificationError):
        return False

def require_user(request: Request):
    uid = request.session.get('uid')
    if not isinstance(uid, int):
        raise HTTPException(status_code=401, detail='Vui lòng đăng nhập.')
    return uid

def check_csrf(request: Request):
    if request.method in ('POST', 'PATCH', 'PUT', 'DELETE'):
        expected = request.session.get('csrf')
        received = request.headers.get('x-csrf-token', '')
        if not expected or not secrets.compare_digest(expected, received):
            raise HTTPException(status_code=403, detail='Phiên làm việc không hợp lệ. Hãy tải lại trang.')

def login_session(request: Request, user_id: int):
    request.session.clear()
    request.session['uid'] = user_id
    request.session['csrf'] = secrets.token_urlsafe(30)
