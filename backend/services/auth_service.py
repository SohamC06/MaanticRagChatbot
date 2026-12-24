"""Placeholder authentication dependency used before Microsoft Entra authentication is added."""

def current_principals() -> list[str]:
    # This demo has no login, so every request is currently given the "sales" access role.
    return ["sales"]
