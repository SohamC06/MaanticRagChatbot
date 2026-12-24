from fastapi import HTTPException


def current_principals() -> list[str]:
    # TODO: validate the Entra ID token and return user id + group ids
    raise HTTPException(501, "Authentication not wired up yet")
