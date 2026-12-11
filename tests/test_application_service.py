
import unittest
from unittest.mock import patch

from services.application_service import ApplicationService

class TestApplicationService(unittest.TestCase):

    @patch("services.application_service.ApplicationRepository")
    def setUp(self, mock_repository):

        self.mock_repository = mock_repository.return_value
        self.service = ApplicationService()

    def test_save_application(self):

        self.mock_repository.add_application.return_value = 10

        result = self.service.save_application(
            2, 1, "Interested in this internship"
        )

        self.assertEqual(result, 10)

        self.mock_repository.add_application.assert_called_once_with(
            2, 1,
            status="Saved",
            notes="Interested in this internship"
        )

    def test_update_valid_status(self):

        self.mock_repository.update_status.return_value = True

        result = self.service.update_application_status(
            2, 1, "Applied"
        )

        self.assertTrue(result)

    def test_update_invalid_status(self):

        result = self.service.update_application_status(
            2, 1, "Pending"
        )

        self.assertFalse(result)

        self.mock_repository.update_status.assert_not_called()

    def test_get_application_tracker(self):

        sample_applications = [
            {"internship_id": 1, "status": "Applied"}
        ]

        self.mock_repository.get_user_applications.return_value = (
            sample_applications
        )

        result = self.service.get_application_tracker(2)

        self.assertEqual(result, sample_applications)

if __name__ == "__main__":
    unittest.main()