
import hashlib
import secrets
import hmac


class PasswordHasher:

    ITERATIONS = 600000
    ALGORITHM = "pbkdf2_sha256"

    @staticmethod
    def hash_password(password):

        if not isinstance(password, str) or not password:
            raise ValueError("Password cannot be empty.")

        salt = secrets.token_hex(16)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            PasswordHasher.ITERATIONS
        ).hex()

        return (
            f"{PasswordHasher.ALGORITHM}$"
            f"{PasswordHasher.ITERATIONS}$"
            f"{salt}$"
            f"{password_hash}"
        )

    @staticmethod
    def verify_password(password, stored_hash):

        if not isinstance(password, str):
            return False

        if not isinstance(stored_hash, str):
            return False

        try:
            algorithm, iterations, salt, expected_hash = (
                stored_hash.split("$")
            )

            if algorithm != PasswordHasher.ALGORITHM:
                return False

            iterations = int(iterations)

            if iterations <= 0 or iterations > 2000000:
                return False

            actual_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                bytes.fromhex(salt),
                iterations
            ).hex()

            return hmac.compare_digest(
                actual_hash,
                expected_hash
            )

        except (ValueError, TypeError):
            return False
