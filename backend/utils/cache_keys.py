"""User-scoped cache key builder for fastapi-cache2 to prevent cross-user data leakage."""
from typing import Callable, Optional
from fastapi import Request, Response


def user_scoped_key_builder(
    func: Callable,
    namespace: str = "",
    request: Optional[Request] = None,
    response: Optional[Response] = None,
    *args,
    **kwargs,
) -> str:
    """Build a cache key scoped by user id, role, institution, route, and query params."""
    kw = kwargs.get("kwargs") or kwargs
    current_user = kw.get("current_user")
    user_scope = "anon"
    if current_user is not None:
        uid = getattr(current_user, "id", "unknown")
        role = getattr(current_user, "role", "unknown")
        inst = getattr(current_user, "institution_id", None)
        user_scope = f"u:{uid}:r:{role}:i:{inst}"

    path = request.url.path if request is not None else func.__name__
    query = str(sorted(request.query_params.multi_items())) if request is not None else ""
    return f"{namespace}:{func.__module__}:{func.__name__}:{user_scope}:{path}:{query}"
