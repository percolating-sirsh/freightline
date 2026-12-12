"""Demo identity with server-owned roles and signed sessions."""
from freightline.identity.interface import Identity
from freightline.utilities.interface import Principal, Utilities
from .accounts import accounts
from .tokens import Tokens, denied


class Sessions:
    def __init__(self, secret: str, utilities: Utilities) -> None:
        self.tokens = Tokens(secret, utilities)
        self.accounts = accounts()

    def login(self, username: str, password: str) -> tuple[Principal, str]:
        account = self.accounts.get(username)
        verifier = account or self.accounts["viewer"]
        matched = verifier.matches(password)
        if account is None or not matched:
            raise denied()
        return account.principal, self.tokens.issue(username)

    def authenticate(self, token: str) -> Principal:
        account = self.accounts.get(self.tokens.subject(token))
        if account is None:
            raise denied()
        return account.principal


def build(secret: str, utilities: Utilities) -> Identity:
    return Sessions(secret, utilities)
