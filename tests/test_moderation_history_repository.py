
import unittest

from unittest.mock import Mock, patch

from repositories.moderation_audit_repository import (
    ModerationAuditRepository
)

class TestModerationHistoryRepository(unittest.TestCase):

    def setUp(self):
        self.repository = ModerationAuditRepository()
        self.connection = Mock()
        self.cursor = Mock()

        self.connection.cursor.return_value = self.cursor

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_get_all_moderation_history(self, mock_get_connection):
        mock_get_connection.return_value = self.connection

        expected = [
            {
                "log_id": 1,
                "internship_id": 1,
                "previous_status": "Demo",
                "new_status": "Unverified"
            }
        ]

        self.cursor.fetchall.return_value = expected

        result = self.repository.get_moderation_history()

        self.assertEqual(result, expected)

        query, params = self.cursor.execute.call_args[0]

        self.assertIn("internship_moderation_logs", query)
        self.assertIn("ORDER BY", query)
        self.assertEqual(params, (100,))

        self.connection.close.assert_called_once()
        self.cursor.close.assert_called_once()

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_filter_history_by_internship(self, mock_get_connection):
        mock_get_connection.return_value = self.connection
        self.cursor.fetchall.return_value = []

        result = self.repository.get_moderation_history(
            internship_id=5,
            limit=50
        )

        self.assertEqual(result, [])

        query, params = self.cursor.execute.call_args[0]

        self.assertIn("WHERE logs.internship_id = %s", query)
        self.assertEqual(params, (5, 50))

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_database_connection_failure(self, mock_get_connection):
        mock_get_connection.return_value = None

        result = self.repository.get_moderation_history()

        self.assertIsNone(result)

    @patch(
        "repositories.moderation_audit_repository.get_connection"
    )
    def test_query_failure_returns_none(self, mock_get_connection):
        mock_get_connection.return_value = self.connection

        self.cursor.execute.side_effect = Exception(
            "Database query failed"
        )

        result = self.repository.get_moderation_history()

        self.assertIsNone(result)
        self.cursor.close.assert_called_once()
        self.connection.close.assert_called_once()

    def test_invalid_limit_is_rejected(self):
        result = self.repository.get_moderation_history(limit=500)

        self.assertIsNone(result)

    def test_invalid_internship_id_is_rejected(self):
        result = self.repository.get_moderation_history(
            internship_id=-1
        )

        self.assertIsNone(result)

if __name__ == "__main__":
    unittest.main()