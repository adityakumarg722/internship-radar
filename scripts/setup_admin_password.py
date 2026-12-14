
import getpass

from repositories.auth_repository import AuthRepository
from utils.password_hasher import PasswordHasher


def main():
    print("\n========== ADMIN PASSWORD SETUP ==========\n")

    email = input("Enter your Admin account email: ").strip().lower()

    if not email:
        print("Email cannot be empty.")
        return

    repository = AuthRepository()

    try:
        user = repository.get_user_by_email(email)
    except Exception:
        print("Unable to access the database.")
        return

    if user is None:
        print("No account found with this email.")
        return

    if user.get("role") != "Admin":
        print("This account does not have Admin privileges.")
        return

    if user.get("password_hash"):
        print("This account already has a password configured.")
        return

    print(f"\nAdmin account verified: {user['full_name']}")
    print("Choose a password with at least 8 characters.")

    password = getpass.getpass("New password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    confirmation = input(
        "\nType SET PASSWORD to continue: "
    ).strip()

    if confirmation != "SET PASSWORD":
        print("Password setup cancelled.")
        return

    try:
        password_hash = PasswordHasher.hash_password(password)

        success = repository.set_password_for_existing_user(
            user["user_id"],
            password_hash
        )

        if success:
            print("\nAdmin password configured successfully!")
            print("You can now log in through the website.")
        else:
            print("\nPassword setup failed.")
            print("The account may already have a password.")

    except Exception:
        print("\nAn unexpected error occurred during setup.")


if __name__ == "__main__":
    main()
