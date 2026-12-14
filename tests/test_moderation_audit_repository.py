
import unittest

from unittest.mock import Mock, patch

from repositories.moderation_audit_repository import (
    ModerationAuditRepository
)


class TestModerationAuditRepository(unittest.TestCase):

    def setUp(self):
        self.repository = ModerationAuditRepository()

        self.connection = Mock()
        self.cursor = Mock()

        self.connection.cursor.return_value = self.cursor

        self.cursor.fetchone.return_value = {
            "listing_status": "Demo",
            "source_type": None,
            "source_url": None,
            "expires_at": None
        }

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_successful_update_and_audit(self, mock_get_connection):
        mock_get_connection.return_value = self.connection

        result = self.repository.update_listing_verification_with_audit(
            internship_id=1,
            admin_user_id=10,
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python",
            expires_at=None
        )

        self.assertTrue(result)
        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()

        self.assertEqual(self.cursor.execute.call_count, 3)

        audit_query = self.cursor.execute.call_args_list[2][0][0]
        audit_params = self.cursor.execute.call_args_list[2][0][1]

        self.assertIn("INSERT INTO internship_moderation_logs", audit_query)
        self.assertEqual(audit_params[0], 1)
        self.assertEqual(audit_params[1], 10)
        self.assertEqual(audit_params[2], "Demo")
        self.assertEqual(audit_params[3], "Verified")

        self.cursor.close.assert_called_once()
        self.connection.close.assert_called_once()

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_audit_failure_rolls_back_internship_update(
        self,
        mock_get_connection
    ):
        mock_get_connection.return_value = self.connection

        self.cursor.execute.side_effect = [
            None,
            None,
            Exception("Audit insert failed")
        ]

        result = self.repository.update_listing_verification_with_audit(
            internship_id=1,
            admin_user_id=10,
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python"
        )

        self.assertFalse(result)
        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_missing_internship_is_not_logged(self, mock_get_connection):
        mock_get_connection.return_value = self.connection
        self.cursor.fetchone.return_value = None

        result = self.repository.update_listing_verification_with_audit(
            internship_id=999,
            admin_user_id=10,
            status="Demo"
        )

        self.assertFalse(result)
        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()
        self.cursor.execute.assert_called_once()

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_database_connection_failure(self, mock_get_connection):
        mock_get_connection.return_value = None

        result = self.repository.update_listing_verification_with_audit(
            internship_id=1,
            admin_user_id=10,
            status="Demo"
        )

        self.assertFalse(result)

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_demo_status_clears_source_information(
        self,
        mock_get_connection
    ):
        mock_get_connection.return_value = self.connection

        result = self.repository.update_listing_verification_with_audit(
            internship_id=1,
            admin_user_id=10,
            status="Demo",
            source_type="Old Source",
            source_url="https://example.com/old",
            expires_at=None
        )

        self.assertTrue(result)

        update_query, update_params = (
            self.cursor.execute.call_args_list[1][0]
        )

        self.assertIn("source_type = NULL", update_query)
        self.assertIn("source_url = NULL", update_query)
        self.assertEqual(update_params, ("Demo", 1))

        audit_params = self.cursor.execute.call_args_list[2][0][1]

        self.assertEqual(audit_params[3], "Demo")
        self.assertIsNone(audit_params[5])
        self.assertIsNone(audit_params[7])


if __name__ == "__main__":
    unittest.main()
