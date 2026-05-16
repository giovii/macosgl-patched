from __future__ import annotations


class LicenceValidator:
    """Compatibility shim for old imports.

    The recovered free build has no licence enforcement and performs no network
    activation. New code should not depend on this class.
    """

    def __init__(self, *_, **__):
        self.plan = "free"

    def is_valid(self) -> bool:
        return True

    def activate(self, key: str) -> tuple[bool, str]:
        return True, "Free build: activation is not required."

    def get_key(self) -> str:
        return ""

    def get_plan(self) -> str:
        return self.plan

