"""Windows current-user encrypted account cache."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path

class Blob(ctypes.Structure):
    _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_ubyte))]

def transform(data, decrypt=False):
    if os.name != "nt":
        raise OSError("Account storage requires Windows.")
    buffer = (ctypes.c_ubyte * len(data)).from_buffer_copy(data)
    source = Blob(len(data), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)))
    target = Blob()
    crypt = ctypes.WinDLL("crypt32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.LocalFree.argtypes = [ctypes.c_void_p]
    kernel.LocalFree.restype = ctypes.c_void_p
    fn = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
    fn.argtypes = [ctypes.POINTER(Blob), ctypes.c_void_p, ctypes.c_void_p,
                   ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(Blob)]
    fn.restype = wintypes.BOOL
    if not fn(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(target)):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return ctypes.string_at(target.pbData, target.cbData)
    finally:
        kernel.LocalFree(ctypes.cast(target.pbData, ctypes.c_void_p))

class AccountStorage:
    def __init__(self, directory):
        self.path = Path(directory) / "account.dat"

    def load(self):
        if not self.path.exists():
            return None
        return json.loads(transform(self.path.read_bytes(), True).decode("utf-8"))

    def save(self, session, profile, online):
        record = {"refresh_token": session["refresh_token"],
                  "profile": profile, "online": bool(online)}
        encrypted = transform(json.dumps(record).encode("utf-8"))
        temporary = self.path.with_suffix(".tmp")
        temporary.write_bytes(encrypted)
        os.replace(temporary, self.path)

    def clear(self):
        self.path.unlink(missing_ok=True)
