
class AuthorizationService:

    VALID_ROLES = {"Student", "Admin"}

    def __init__(self, user_repository):
        self.user_repository = user_repository

    def get_current_user(self, user_id):
        if user_id is None:
            return None

        try:
            user = self.user_repository.get_user_by_id(user_id)
        except Exception:
            return None

        if user is None:
            return None

        role = user.get("role") or "Student"

        if role not in self.VALID_ROLES:
            return None

        user["role"] = role

        return user

    def is_student(self, user):
        return (
            user is not None
            and user.get("role") == "Student"
        )

    def is_admin(self, user):
        return (
            user is not None
            and user.get("role") == "Admin"
        )
