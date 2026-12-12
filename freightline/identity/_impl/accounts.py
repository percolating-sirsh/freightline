"""Explicit demonstration accounts; password verifiers use independent salts."""
from dataclasses import dataclass
from hashlib import pbkdf2_hmac
from hmac import compare_digest
from secrets import token_bytes
from freightline.utilities.interface import Principal


@dataclass(frozen=True)
class Account:
    principal: Principal
    salt: bytes
    digest: bytes

    def matches(self, password: str) -> bool:
        if len(password) > 1024:
            return False
        candidate = pbkdf2_hmac("sha256", password.encode(), self.salt, 210000)
        return compare_digest(candidate, self.digest)


def accounts() -> dict[str, Account]:
    principals = (
        Principal(id="operator", name="Mara Voss", role="operator", tenant_id="north"),
        Principal(id="manager", name="Ivo Chen", role="manager", tenant_id="north"),
        Principal(id="viewer", name="Ada Bell", role="viewer", tenant_id="north"),
        Principal(id="outsider", name="Sana Reed", role="operator", tenant_id="south"),
    )
    result: dict[str, Account] = {}
    for principal in principals:
        salt = token_bytes(32)
        digest = pbkdf2_hmac("sha256", b"freightline", salt, 210000)
        result[principal.id] = Account(principal, salt, digest)
    return result
