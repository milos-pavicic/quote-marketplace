from sqlalchemy.exc import IntegrityError


class BusinessRuleError(Exception):
    """The request is valid but the current state doesn't allow it. Mapped to 409."""


class NotFoundError(Exception):
    """The record doesn't exist, or doesn't belong to the caller. Mapped to 404."""


def get_violated_constraint(error: IntegrityError) -> str | None:
    """The name of the database constraint that refused the write."""
    return error.orig.diag.constraint_name  # type: ignore[union-attr, no-any-return]
