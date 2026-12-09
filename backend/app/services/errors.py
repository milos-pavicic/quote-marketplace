class BusinessRuleError(Exception):
    """The request is valid but the current state doesn't allow it. Mapped to 409."""
