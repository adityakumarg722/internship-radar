
import unittest
from unittest.mock import patch

from services.auth_service import AuthService
from repositories.auth_repository import AuthRepositoryError


class TestAuthService(unittest.TestCase):

    def setUp(self):
        self.service = AuthService()

    @patch("services.auth_service.PasswordHasher.hash_password")
    @patch("services.auth_service.AuthRepository.create_user")
    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_successful_registration(
        self, mock_get_user, mock_create, mock_hash
    ):
        mock_get_user.return_value = None
        mock_create.return_value = 5
        mock_hash.return_value = "fake_password_hash"

        result = self.service.register_student(
            "Test Student",
            "test@example.com",
            "Password123",
            "B.Tech CSE",
            2029
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["user_id"], 5)
        mock_create.assert_called_once()

    def test_invalid_email(self):
        result = self.service.register_student(
            "Test Student",
            "invalid-email",
            "Password123",
            "B.Tech CSE",
            2029
        )

        self.assertFalse(result["success"])

    def test_short_password(self):
        result = self.service.register_student(
            "Test Student",
            "test@example.com",
            "123",
            "B.Tech CSE",
            2029
        )

        self.assertFalse(result["success"])

    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_duplicate_email(self, mock_get_user):

        mock_get_user.return_value = {
            "user_id": 2,
            "password_hash": "existing_hash"
        }

        result = self.service.register_student(
            "Test Student",
            "aditya@example.com",
            "Password123",
            "B.Tech CST",
            2029
        )

        self.assertFalse(result["success"])

    @patch("services.auth_service.PasswordHasher.verify_password")
    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_successful_login(self, mock_get_user, mock_verify):

        mock_get_user.return_value = {
            "user_id": 5,
            "full_name": "Test Student",
            "email": "test@example.com",
            "password_hash": "fake_hash",
            "degree": "B.Tech CSE",
            "graduation_year": 2029
        }

        mock_verify.return_value = True

        result = self.service.login(
            "test@example.com",
            "Password123"
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["user"]["user_id"], 5)
        self.assertNotIn("password_hash", result["user"])

    @patch("services.auth_service.PasswordHasher.verify_password")
    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_wrong_password(self, mock_get_user, mock_verify):

        mock_get_user.return_value = {
            "user_id": 5,
            "full_name": "Test Student",
            "email": "test@example.com",
            "password_hash": "fake_hash",
            "degree": "B.Tech CSE",
            "graduation_year": 2029
        }

        mock_verify.return_value = False

        result = self.service.login(
            "test@example.com",
            "WrongPassword"
        )

        self.assertFalse(result["success"])

    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_registration_database_failure(self, mock_get_user):

        mock_get_user.side_effect = AuthRepositoryError(
            "Database unavailable"
        )

        result = self.service.register_student(
            "Test Student",
            "test@example.com",
            "Password123",
            "B.Tech CSE",
            2029
        )

        self.assertFalse(result["success"])
        self.assertIn("database", result["message"].lower())

    @patch("services.auth_service.AuthRepository.get_user_by_email")
    def test_login_database_failure(self, mock_get_user):

        mock_get_user.side_effect = AuthRepositoryError(
            "Database unavailable"
        )

        result = self.service.login(
            "test@example.com",
            "Password123"
        )

        self.assertFalse(result["success"])
        self.assertIn("database", result["message"].lower())


if __name__ == "__main__":
    unittest.main()
