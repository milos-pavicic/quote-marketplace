class BusinessRuleError(Exception):
    """The request is valid but the current state doesn't allow it. Mapped to 409."""


class NotFoundError(Exception):
    """The record doesn't exist, or doesn't belong to the caller. Mapped to 404."""
