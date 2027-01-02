"""SafeTube account transport. No library data is sent."""
import json
import urllib.request
import urllib.error
import urllib.parse
import re
import hashlib

URL = "https://gdecbgedgwddkpcewjiw.supabase.co"
KEY = "sb_publishable_9WPty2hXvPPnmcZa3C5ubQ_9Onrkvqj"

class AccountError(Exception):
    def __init__(self, message, status=0, code=""):
        super().__init__(message)
        self.status = status
        self.code = code

def request(path, data=None, token=None, method=None):
    headers = {"apikey": KEY, "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(URL + path, data=body, headers=headers,
                                 method=method or ("POST" if body is not None else "GET"))
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            raw = response.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read())
        except (ValueError, OSError):
            detail = {}
        raise AccountError(detail.get("msg") or detail.get("message") or
                           "Account request failed.", exc.code,
                           detail.get("error_code") or detail.get("code") or "") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise AccountError("Cannot reach SafeTube account service. Check your connection.") from None

def validate_identity(username, discriminator, display_name):
    if not re.fullmatch(r"[a-z0-9_]{3,24}", username):
        raise ValueError("Username must contain 3–24 lowercase letters, digits or underscores.")
    if not re.fullmatch(r"[0-9]{5}", discriminator):
        raise ValueError("Choose exactly five digits.")
    if not 1 <= len(display_name.strip()) <= 60:
        raise ValueError("Display name must contain 1–60 characters.")

def available(username, discriminator):
    return request("/rest/v1/rpc/check_id_available",
                   {"p_username": username, "p_discriminator": discriminator}) is True

def signup(email, password, invitation):
    if len(password) < 15:
        raise ValueError("Password must contain at least 15 characters.")
    return request("/auth/v1/signup", {"email": email.strip(), "password": password, "data": {"alpha_invite_proof": hashlib.sha256(normalize_invitation(invitation).encode("utf-8")).hexdigest()}})

def login(email, password):
    return request("/auth/v1/token?grant_type=password",
                   {"email": email.strip(), "password": password})

def verify(email, code, kind="signup"):
    if not re.fullmatch(r"[0-9]{8}", code):
        raise ValueError("Enter the eight-digit email code.")
    if kind not in ("signup", "recovery"):
        raise ValueError("Invalid verification type.")
    return request("/auth/v1/verify", {"email": email.strip(), "token": code, "type": kind})

def resend_signup(email):
    return request("/auth/v1/resend", {"email": email.strip(), "type": "signup"})

def recover(email):
    return request("/auth/v1/recover", {"email": email.strip()})

def reset_password(token, password):
    if len(password) < 15:
        raise ValueError("Password must contain at least 15 characters.")
    return request("/auth/v1/user", {"password": password}, token, "PUT")

def refresh(refresh_token):
    return request("/auth/v1/token?grant_type=refresh_token", {"refresh_token": refresh_token})

def profile(token, user_id):
    query = urllib.parse.urlencode({"id": "eq." + user_id, "select": "id,username,discriminator,display_name,safetube_id,bio,avatar_url"})
    rows = request("/rest/v1/profiles?" + query, token=token)
    return rows[0] if rows else None

def create_profile(token, user_id, username, discriminator, display_name):
    validate_identity(username, discriminator, display_name)
    request("/rest/v1/profiles", {"id": user_id, "username": username,
            "discriminator": discriminator, "display_name": display_name.strip()}, token)
    return profile(token, user_id)

def logout(token):
    return request("/auth/v1/logout?scope=local", {}, token)

def update_profile(token, uid, display_name, bio, avatar_url=None):
    if not 1 <= len(display_name.strip()) <= 60 or len(bio) > 500:
        raise ValueError("Display name: 1–60 characters. Biography: up to 500.")
    data = {"display_name": display_name.strip(), "bio": bio}
    if avatar_url is not None:
        data["avatar_url"] = avatar_url
    request("/rest/v1/profiles?" + urllib.parse.urlencode({"id": "eq." + uid}),
            data, token, "PATCH")
    return profile(token, uid)

def avatar_upload(token, uid, jpeg):
    path = uid + "/avatar.jpg"
    req = urllib.request.Request(URL + "/storage/v1/object/avatars/" + path,
        data=jpeg, headers={"apikey": KEY, "Authorization": "Bearer " + token,
        "Content-Type": "image/jpeg", "x-upsert": "true"}, method="POST")
    with urllib.request.urlopen(req, timeout=20) as response:
        response.read()
    return path

def avatar_download(token, uid):
    req = urllib.request.Request(URL + "/storage/v1/object/authenticated/avatars/" + uid + "/avatar.jpg",
        headers={"apikey": KEY, "Authorization": "Bearer " + token})
    with urllib.request.urlopen(req, timeout=20) as response:
        return response.read(2097153)

def social_lookup(token, safetube_id):
    identity = safetube_id.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,24}#[0-9]{5}", identity):
        raise ValueError("Enter an exact SafeTube ID, e.g. username#00000.")
    return request("/rest/v1/rpc/find_safetube_user", {"p_safetube_id": identity}, token) or []

def social_connections(token):
    return request("/rest/v1/rpc/get_social_connections", {}, token) or []

def social_action(token, target, action):
    return request("/rest/v1/rpc/friend_action", {"p_target": target, "p_action": action}, token)

def set_presence(token, online):
    return request("/rest/v1/rpc/set_presence", {"p_online": bool(online)}, token)

def friends_presence(token):
    return request("/rest/v1/rpc/get_friends_presence", {}, token) or []

def social_rpc(token, name, data=None):
    return request("/rest/v1/rpc/" + name, data or {}, token)

def find_user(token, identity):
    identity = identity.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,24}#[0-9]{5}", identity):
        raise ValueError("Enter a SafeTube ID, for example username#12345.")
    rows = social_rpc(token, "find_safetube_user", {"p_safetube_id": identity})
    return rows[0] if rows else None

def connections(token):
    return social_rpc(token, "get_social_connections") or []

def friend_action(token, uid, action):
    return social_rpc(token, "friend_action", {"p_target": uid, "p_action": action})

def presence(token, online):
    return social_rpc(token, "set_presence", {"p_online": bool(online)})

def friends_presence(token):
    return {p["user_id"]: p["is_online"] for p in social_rpc(token, "get_friends_presence") or []}

def shelf_request(token, table, filters=None, data=None, method="GET"):
    path = "/rest/v1/" + table
    if filters:
        path += "?" + urllib.parse.urlencode(filters)
    return request(path, data, token, method)

def get_shelves(token, owner):
    return shelf_request(token, "video_shelves", {"owner_id":"eq."+owner,"select":"*,shelf_videos(*)","order":"position.asc,created_at.asc"}) or []

def create_shelf(token, owner, title, visibility="friends"):
    return shelf_request(token, "video_shelves", data={"owner_id":owner,"title":title,"visibility":visibility}, method="POST")

def edit_shelf(token, shelf, title, visibility):
    return shelf_request(token, "video_shelves", {"id":"eq."+shelf}, {"title":title,"visibility":visibility}, "PATCH")

def delete_shelf(token, shelf):
    return shelf_request(token, "video_shelves", {"id":"eq."+shelf}, method="DELETE")

def add_shelf_video(token, shelf, video, position):
    data={"shelf_id":shelf,"youtube_id":video["youtube_id"],"title":video["title"],"creator":video.get("creator",""),"duration":video.get("duration",""),"position":position}
    return shelf_request(token,"shelf_videos",data=data,method="POST")

def remove_shelf_video(token, item):
    return shelf_request(token,"shelf_videos",{"id":"eq."+item},method="DELETE")

def move_shelf_video(token, item, position):
    return shelf_request(token,"shelf_videos",{"id":"eq."+item},{"position":position},"PATCH")

def banner_upload(token, uid, jpeg):
    req = urllib.request.Request(URL + "/storage/v1/object/avatars/" + uid + "/banner.jpg",
        data=jpeg, headers={"apikey": KEY, "Authorization": "Bearer " + token,
        "Content-Type": "image/jpeg", "x-upsert": "true"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            response.read()
    except urllib.error.HTTPError as exc:
        raise AccountError("Banner upload failed (HTTP %s): %s" % (exc.code, exc.read().decode("utf-8", "replace")), exc.code) from None

def banner_download(token, uid):
    req = urllib.request.Request(URL + "/storage/v1/object/authenticated/avatars/" + uid + "/banner.jpg",
        headers={"apikey": KEY, "Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            return response.read(2097153)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        if exc.code == 404 or (exc.code == 400 and ("not found" in detail.lower() or "nosuchkey" in detail.lower())):
            return b""
        raise AccountError("Banner download failed (HTTP %s): %s" % (exc.code, detail), exc.code) from None

def banner_remove(token, uid):
    try:
        request("/storage/v1/object/avatars", {"prefixes": [uid + "/banner.jpg"]}, token, "DELETE")
    except AccountError as exc:
        if exc.status != 404:
            raise AccountError("Banner removal failed (HTTP %s): %s" % (exc.status, exc), exc.status) from None


def normalize_invitation(key):
    key = key.strip().upper()
    if not re.fullmatch(r"STCA-[0-9A-F]{32}", key):
        raise ValueError("Enter your complete Closed Alpha invitation key.")
    return key

def alpha_status(token):
    return social_rpc(token, "alpha_get_status")

def alpha_redeem(token, key):
    return social_rpc(token, "alpha_redeem_key", {"p_key": normalize_invitation(key)})
