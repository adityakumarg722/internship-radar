
import unittest
from unittest.mock import Mock

from services.authorization_service import AuthorizationService


class TestAuthorizationService(unittest.TestCase):

    def setUp(self):
        self.repository = Mock()
        self.service = AuthorizationService(self.repository)

    def test_get_student(self):
        self.repository.get_user_by_id.return_value = {
            "user_id": 1,
            "full_name": "Test Student",
            "role": "Student"
        }

        user = self.service.get_current_user(1)

        self.assertEqual(user["role"], "Student")
        self.assertTrue(self.service.is_student(user))
        self.assertFalse(self.service.is_admin(user))

    def test_get_admin(self):
        self.repository.get_user_by_id.return_value = {
            "user_id": 2,
            "full_name": "Test Admin",
            "role": "Admin"
        }

        user = self.service.get_current_user(2)

        self.assertEqual(user["role"], "Admin")
        self.assertTrue(self.service.is_admin(user))
        self.assertFalse(self.service.is_student(user))

    def test_missing_role_defaults_to_student(self):
        self.repository.get_user_by_id.return_value = {
            "user_id": 3,
            "full_name": "Legacy User"
        }

        user = self.service.get_current_user(3)

        self.assertEqual(user["role"], "Student")

    def test_missing_user(self):
        self.repository.get_user_by_id.return_value = None

        user = self.service.get_current_user(99)

        self.assertIsNone(user)

    def test_missing_user_id(self):
        user = self.service.get_current_user(None)

        self.assertIsNone(user)
        self.repository.get_user_by_id.assert_not_called()

    def test_invalid_role(self):
        self.repository.get_user_by_id.return_value = {
            "user_id": 4,
            "role": "SuperAdmin"
        }

        user = self.service.get_current_user(4)

        self.assertIsNone(user)

    def test_database_error(self):
        self.repository.get_user_by_id.side_effect = Exception(
            "Database unavailable"
        )

        user = self.service.get_current_user(1)

        self.assertIsNone(user)


if __name__ == "__main__":
    unittest.main()
