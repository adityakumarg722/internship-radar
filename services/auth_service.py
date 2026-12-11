
import re

from repositories.auth_repository import (
    AuthRepository,
    AuthRepositoryError
)
from utils.password_hasher import PasswordHasher


class AuthService:

    MIN_PASSWORD_LENGTH = 8

    def __init__(self):
        self.auth_repo = AuthRepository()

    @staticmethod
    def validate_email(email):
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return bool(re.match(pattern, email))

    def register_student(
        self,
        full_name,
        email,
        password,
        degree,
        graduation_year
    ):

        full_name = full_name.strip() if isinstance(full_name, str) else ""
        email = email.strip().lower() if isinstance(email, str) else ""
        degree = degree.strip() if isinstance(degree, str) else ""

        if not full_name:
            return {
                "success": False,
                "message": "Full name cannot be empty."
            }

        if not self.validate_email(email):
            return {
                "success": False,
                "message": "Please enter a valid email address."
            }

        if not degree:
            return {
                "success": False,
                "message": "Degree cannot be empty."
            }

        if (
            not isinstance(password, str)
            or len(password) < self.MIN_PASSWORD_LENGTH
        ):
            return {
                "success": False,
                "message": "Password must contain at least 8 characters."
            }

        try:
            graduation_year = int(graduation_year)

            if not 2000 <= graduation_year <= 2100:
                raise ValueError

        except (ValueError, TypeError):
            return {
                "success": False,
                "message": "Please enter a valid graduation year."
            }

        # Check whether the email already exists.
        try:
            existing_user = self.auth_repo.get_user_by_email(email)

        except AuthRepositoryError:
            return {
                "success": False,
                "message": (
                    "Unable to access the database. "
                    "Please try again later."
                )
            }

        if existing_user:

            if existing_user.get("password_hash") is None:
                message = (
                    "An account already exists with this email. "
                    "Verified account setup is required."
                )
            else:
                message = "An account with this email already exists."

            return {
                "success": False,
                "message": message
            }

        # Hash the password before storing it.
        password_hash = PasswordHasher.hash_password(password)

        user_id = self.auth_repo.create_user(
            full_name,
            email,
            password_hash,
            degree,
            graduation_year
        )

        if not user_id:
            return {
                "success": False,
                "message": "Registration failed. Please try again."
            }

        return {
            "success": True,
            "message": "Student registered successfully!",
            "user_id": user_id
        }

    def login(self, email, password):

        email = email.strip().lower() if isinstance(email, str) else ""

        if not self.validate_email(email):
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        if not isinstance(password, str) or not password:
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        # Retrieve account while handling database failures.
        try:
            user = self.auth_repo.get_user_by_email(email)

        except AuthRepositoryError:
            return {
                "success": False,
                "message": (
                    "Unable to access the database. "
                    "Please try again later."
                )
            }

        if user is None:
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        stored_hash = user.get("password_hash")

        if not stored_hash:
            return {
                "success": False,
                "message": (
                    "This account needs verified password "
                    "setup before login."
                )
            }

        # Verify the submitted password.
        if not PasswordHasher.verify_password(password, stored_hash):
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        # Never expose the password hash to the application.
        safe_user = {
            "user_id": user["user_id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "degree": user["degree"],
            "graduation_year": user["graduation_year"]
        }

        return {
            "success": True,
            "message": "Login successful!",
            "user": safe_user
        }
