"""ECIES tối giản trên secp256k1, chỉ dùng thư viện chuẩn Python.

ECC tạo bí mật chung; SHA-256 sinh dòng khóa để mã hóa dữ liệu và HMAC
xác thực gói tin. Đây là mô hình mã hóa lai phù hợp cho dữ liệu văn bản.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from typing import Optional, Tuple


P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
Point = Optional[Tuple[int, int]]


def inverse(value: int) -> int:
    return pow(value % P, P - 2, P)


def add(left: Point, right: Point) -> Point:
    if left is None:
        return right
    if right is None:
        return left
    x1, y1 = left
    x2, y2 = right
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if left == right:
        slope = (3 * x1 * x1) * inverse(2 * y1) % P
    else:
        slope = (y2 - y1) * inverse(x2 - x1) % P
    x3 = (slope * slope - x1 - x2) % P
    return x3, (slope * (x1 - x3) - y1) % P


def multiply(scalar: int, point: Point = G) -> Point:
    if scalar % N == 0 or point is None:
        return None
    result = None
    addend = point
    while scalar:
        if scalar & 1:
            result = add(result, addend)
        addend = add(addend, addend)
        scalar >>= 1
    return result


def is_on_curve(point: Point) -> bool:
    if point is None:
        return False
    x, y = point
    return 0 <= x < P and 0 <= y < P and (y * y - x * x * x - 7) % P == 0


def encode_point(point: Point) -> str:
    if not is_on_curve(point):
        raise ValueError("Điểm khóa công khai không hợp lệ")
    x, y = point
    return f"{x:064x}{y:064x}"


def decode_point(value: str) -> Point:
    value = value.strip().lower()
    if len(value) != 128:
        raise ValueError("Khóa công khai phải gồm 128 ký tự hex")
    try:
        point = int(value[:64], 16), int(value[64:], 16)
    except ValueError as exc:
        raise ValueError("Khóa công khai không đúng định dạng hex") from exc
    if not is_on_curve(point):
        raise ValueError("Khóa công khai không nằm trên đường cong secp256k1")
    return point


def generate_keypair() -> tuple[str, str]:
    private = secrets.randbelow(N - 1) + 1
    return f"{private:064x}", encode_point(multiply(private))


def _private(value: str) -> int:
    try:
        number = int(value.strip(), 16)
    except ValueError as exc:
        raise ValueError("Khóa bí mật không đúng định dạng hex") from exc
    if not 1 <= number < N:
        raise ValueError("Khóa bí mật nằm ngoài miền hợp lệ")
    return number


def _stream(key: bytes, length: int) -> bytes:
    output = bytearray()
    counter = 0
    while len(output) < length:
        output.extend(hashlib.sha256(key + counter.to_bytes(4, "big")).digest())
        counter += 1
    return bytes(output[:length])


def _shared_key(point: Point, ephemeral: str) -> bytes:
    assert point is not None
    material = point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big")
    return hashlib.sha256(b"LAB06-ECIES-v1" + bytes.fromhex(ephemeral) + material).digest()


def encrypt(plaintext: str, public_key: str) -> str:
    recipient = decode_point(public_key)
    ephemeral_private = secrets.randbelow(N - 1) + 1
    ephemeral_point = multiply(ephemeral_private)
    ephemeral = encode_point(ephemeral_point)
    shared = multiply(ephemeral_private, recipient)
    key = _shared_key(shared, ephemeral)
    raw = plaintext.encode("utf-8")
    encrypted = bytes(a ^ b for a, b in zip(raw, _stream(key, len(raw))))
    tag = hmac.new(key, encrypted, hashlib.sha256).hexdigest()
    package = {"curve": "secp256k1", "ephemeral": ephemeral, "ciphertext": base64.b64encode(encrypted).decode(), "tag": tag}
    return json.dumps(package, separators=(",", ":"))


def decrypt(package_text: str, private_key: str) -> str:
    private = _private(private_key)
    try:
        package = json.loads(package_text)
        if package.get("curve") != "secp256k1":
            raise ValueError("Đường cong không được hỗ trợ")
        ephemeral_text = package["ephemeral"]
        ephemeral = decode_point(ephemeral_text)
        encrypted = base64.b64decode(package["ciphertext"], validate=True)
        supplied_tag = package["tag"]
    except (KeyError, TypeError, json.JSONDecodeError, ValueError) as exc:
        if isinstance(exc, ValueError) and str(exc) in {"Đường cong không được hỗ trợ"}:
            raise
        raise ValueError("Gói bản mã ECC không hợp lệ") from exc
    key = _shared_key(multiply(private, ephemeral), ephemeral_text)
    expected_tag = hmac.new(key, encrypted, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_tag, supplied_tag):
        raise ValueError("Xác thực thất bại: sai khóa hoặc bản mã đã bị thay đổi")
    raw = bytes(a ^ b for a, b in zip(encrypted, _stream(key, len(encrypted))))
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Dữ liệu sau giải mã không phải UTF-8 hợp lệ") from exc


def sign(message: str, private_key: str) -> str:
    """Tạo chữ ký ECDSA trên secp256k1 và trả về JSON chứa r, s."""
    private = _private(private_key)
    digest = int.from_bytes(hashlib.sha256(message.encode("utf-8")).digest(), "big")
    while True:
        nonce = secrets.randbelow(N - 1) + 1
        point = multiply(nonce)
        assert point is not None
        r = point[0] % N
        if r == 0:
            continue
        s = (pow(nonce, -1, N) * (digest + r * private)) % N
        if s != 0:
            return json.dumps({"curve": "secp256k1", "r": f"{r:064x}", "s": f"{s:064x}"}, separators=(",", ":"))


def verify(message: str, signature_text: str, public_key: str) -> bool:
    """Xác minh chữ ký ECDSA bằng khóa công khai."""
    public = decode_point(public_key)
    try:
        signature = json.loads(signature_text)
        if signature.get("curve") != "secp256k1":
            return False
        r = int(signature["r"], 16)
        s = int(signature["s"], 16)
    except (KeyError, TypeError, ValueError, json.JSONDecodeError):
        return False
    if not (1 <= r < N and 1 <= s < N):
        return False
    digest = int.from_bytes(hashlib.sha256(message.encode("utf-8")).digest(), "big")
    inverse_s = pow(s, -1, N)
    point = add(multiply((digest * inverse_s) % N), multiply((r * inverse_s) % N, public))
    return point is not None and point[0] % N == r
