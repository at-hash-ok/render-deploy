import hashlib, time, jwt

SECRET_KEY = "super_secret_key"

# PASSWORD HASH
def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

def check_pw(p, h):
    return hashlib.sha256(p.encode()).hexdigest() == h

# JWT TOKEN
def generate_token(user_id, role):
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": time.time() + 3600
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

def verify_token(token):
    try:
        data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return data
    except:
        return None