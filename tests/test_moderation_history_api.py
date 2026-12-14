
import unittest

from unittest.mock import Mock

from fastapi import HTTPException
from starlette.requests import Request

from api.admin_moderation import create_admin_moderation_router

def make_request():
    return Request({
        "type": "http",
        "method": "GET",
        "path": "/api/admin/moderation-history",
        "headers": [],
        "session": {
            "user_id": 10
        }
    })

class TestModerationHistoryAPI(unittest.TestCase):

    def setUp(self):
        self.internship_repository = Mock()
        self.moderation_repository = Mock()

        self.require_admin = Mock(
            return_value={
                "user_id": 10,
                "role": "Admin"
            }
        )

        self.verify_csrf = Mock()

        router = create_admin_moderation_router(
            internship_repository=self.internship_repository,
            require_admin=self.require_admin,
            verify_csrf_token=self.verify_csrf,
            moderation_repository=self.moderation_repository
        )

        self.endpoint = next(
            route.endpoint
            for route in router.routes
            if route.path == "/api/admin/moderation-history"
        )

        self.request = make_request()

    def test_admin_can_get_moderation_history(self):
        self.moderation_repository.get_moderation_history.return_value = [
            {
                "log_id": 1,
                "internship_id": 1,
                "previous_status": "Demo",
                "new_status": "Unverified"
            }
        ]

        result = self.endpoint(
            self.request,
            internship_id=None,
            limit=100
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["count"], 1)
        self.assertEqual(
            result["history"][0]["new_status"],
            "Unverified"
        )

        self.require_admin.assert_called_once_with(self.request)

        self.moderation_repository.get_moderation_history.assert_called_once_with(
            internship_id=None,
            limit=100
        )

    def test_history_can_be_filtered_by_internship(self):
        self.moderation_repository.get_moderation_history.return_value = []

        result = self.endpoint(
            self.request,
            internship_id=5,
            limit=50
        )

        self.assertTrue(result["success"])

        self.moderation_repository.get_moderation_history.assert_called_once_with(
            internship_id=5,
            limit=50
        )

    def test_invalid_internship_id_is_rejected(self):
        with self.assertRaises(HTTPException) as context:
            self.endpoint(
                self.request,
                internship_id=0,
                limit=100
            )

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.get_moderation_history.assert_not_called()

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(HTTPException) as context:
            self.endpoint(
                self.request,
                internship_id=None,
                limit=500
            )

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.get_moderation_history.assert_not_called()

    def test_database_failure_returns_503(self):
        self.moderation_repository.get_moderation_history.return_value = None

        with self.assertRaises(HTTPException) as context:
            self.endpoint(
                self.request,
                internship_id=None,
                limit=100
            )

        self.assertEqual(context.exception.status_code, 503)

    def test_non_admin_is_rejected(self):
        self.require_admin.side_effect = HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

        with self.assertRaises(HTTPException) as context:
            self.endpoint(
                self.request,
                internship_id=None,
                limit=100
            )

        self.assertEqual(context.exception.status_code, 403)
        self.moderation_repository.get_moderation_history.assert_not_called()

if __name__ == "__main__":
    unittest.main()