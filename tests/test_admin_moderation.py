
import unittest

from datetime import date, timedelta
from unittest.mock import Mock

from fastapi import HTTPException
from starlette.requests import Request

from api.admin_moderation import (
    AdminListingModerationRequest,
    create_admin_moderation_router
)


def make_request():
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/admin/internships/1/verification",
        "headers": [
            (b"x-csrf-token", b"test-csrf-token")
        ],
        "session": {
            "user_id": 10
        }
    }

    return Request(scope)


class TestAdminModerationAPI(unittest.TestCase):

    def setUp(self):
        self.repository = Mock()
        self.moderation_repository = Mock()

        self.repository.get_internship_by_id.return_value = {
            "internship_id": 1,
            "role": "Python Developer Intern"
        }

        self.require_admin = Mock(
            return_value={
                "user_id": 10,
                "role": "Admin"
            }
        )

        self.verify_csrf = Mock()

        router = create_admin_moderation_router(
            internship_repository=self.repository,
            require_admin=self.require_admin,
            verify_csrf_token=self.verify_csrf,
            moderation_repository=self.moderation_repository
        )

        self.endpoint = next(
            route.endpoint
            for route in router.routes
            if route.path ==
            "/api/admin/internships/{internship_id}/verification"
        )

        self.request = make_request()

    def test_successful_verified_listing_update(self):
        payload = AdminListingModerationRequest(
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python-intern",
            expires_at=date.today() + timedelta(days=30),
            vacancy_confirmed=True
        )

        result = self.endpoint(1, payload, self.request)

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "Verified")
        self.assertEqual(result["updated_by"], 10)

        self.require_admin.assert_called_once()
        self.verify_csrf.assert_called_once()

        self.moderation_repository.update_listing_verification_with_audit.assert_called_once_with(
            internship_id=1,
            admin_user_id=10,
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python-intern",
            expires_at=payload.expires_at
        )

    def test_invalid_status_is_rejected(self):
        payload = AdminListingModerationRequest(status="Invalid")

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_verified_listing_requires_confirmation(self):
        payload = AdminListingModerationRequest(
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python"
        )

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_verified_listing_requires_source_details(self):
        payload = AdminListingModerationRequest(
            status="Verified",
            vacancy_confirmed=True
        )

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_invalid_source_url_is_rejected(self):
        payload = AdminListingModerationRequest(
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="javascript:alert(1)",
            vacancy_confirmed=True
        )

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_past_expiry_date_is_rejected(self):
        payload = AdminListingModerationRequest(
            status="Verified",
            source_type="Official Vacancy Page",
            source_url="https://example.com/jobs/python",
            expires_at=date.today() - timedelta(days=1),
            vacancy_confirmed=True
        )

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 400)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_missing_internship_is_rejected(self):
        self.repository.get_internship_by_id.return_value = None

        payload = AdminListingModerationRequest(status="Demo")

        with self.assertRaises(HTTPException) as context:
            self.endpoint(999, payload, self.request)

        self.assertEqual(context.exception.status_code, 404)
        self.moderation_repository.update_listing_verification_with_audit.assert_not_called()

    def test_database_update_failure_is_reported(self):
        self.moderation_repository.update_listing_verification_with_audit.return_value = False

        payload = AdminListingModerationRequest(status="Demo")

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 503)

    def test_non_admin_is_rejected(self):
        self.require_admin.side_effect = HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

        payload = AdminListingModerationRequest(status="Demo")

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 403)
        self.repository.get_internship_by_id.assert_not_called()

    def test_invalid_csrf_token_is_rejected(self):
        self.verify_csrf.side_effect = HTTPException(
            status_code=403,
            detail="Invalid or missing security token."
        )

        payload = AdminListingModerationRequest(status="Demo")

        with self.assertRaises(HTTPException) as context:
            self.endpoint(1, payload, self.request)

        self.assertEqual(context.exception.status_code, 403)
        self.require_admin.assert_not_called()
        self.repository.get_internship_by_id.assert_not_called()


if __name__ == "__main__":
    unittest.main()
