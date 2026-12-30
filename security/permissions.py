def require_role(user, allowed_roles):
    if not user or user.get("role") not in allowed_roles:
        raise PermissionError("Bạn không có quyền thực hiện thao tác này.")
