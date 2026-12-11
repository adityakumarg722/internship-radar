
import unittest
from unittest.mock import patch

from services.profile_service import ProfileService

class TestProfileService(unittest.TestCase):

    @patch("services.profile_service.SkillRepository")
    @patch("services.profile_service.UserRepository")
    def setUp(self, mock_user_repository, mock_skill_repository):

        self.mock_user_repository = mock_user_repository.return_value
        self.mock_skill_repository = mock_skill_repository.return_value

        self.service = ProfileService()

    def test_get_profile(self):

        sample_profile = {
            "user_id": 2,
            "full_name": "Aditya Gupta"
        }

        self.mock_user_repository.get_user_by_id.return_value = (
            sample_profile
        )

        result = self.service.get_profile(2)

        self.assertEqual(result, sample_profile)

    def test_add_skill_with_valid_proficiency(self):

        self.mock_skill_repository.add_user_skill.return_value = True

        result = self.service.add_skill(2, 3, "Intermediate")

        self.assertTrue(result)

    def test_add_skill_with_invalid_proficiency(self):

        result = self.service.add_skill(2, 3, "Expert")

        self.assertFalse(result)

        self.mock_skill_repository.add_user_skill.assert_not_called()

    def test_update_skill(self):

        self.mock_skill_repository.update_user_skill.return_value = True

        result = self.service.update_skill(2, 3, "Advanced")

        self.assertTrue(result)

    def test_remove_skill(self):

        self.mock_skill_repository.remove_user_skill.return_value = True

        result = self.service.remove_skill(2, 3)

        self.assertTrue(result)

if __name__ == "__main__":
    unittest.main()