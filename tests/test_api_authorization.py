
import unittest
from unittest.mock import patch

from fastapi import HTTPException
from starlette.requests import Request

from api import main


def make_request(user_id=None):
    session = {}

    if user_id is not None:
        session["user_id"] = user_id

    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": [],
        "session": session
    }

    return Request(scope)


class TestAPIAuthorization(unittest.TestCase):

    def test_student_can_access_student_route(self):
        request = make_request(1)

        student = {
            "user_id": 1,
            "full_name": "Test Student",
            "role": "Student"
        }

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=student
        ):
            result = main.require_student(request)

        self.assertEqual(result["role"], "Student")

    def test_admin_is_blocked_from_student_route(self):
        request = make_request(2)

        admin = {
            "user_id": 2,
            "full_name": "Test Admin",
            "role": "Admin"
        }

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=admin
        ):
            with self.assertRaises(HTTPException) as context:
                main.require_student(request)

        self.assertEqual(context.exception.status_code, 403)

    def test_student_is_blocked_from_admin_route(self):
        request = make_request(1)

        student = {
            "user_id": 1,
            "full_name": "Test Student",
            "role": "Student"
        }

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=student
        ):
            with self.assertRaises(HTTPException) as context:
                main.require_admin(request)

        self.assertEqual(context.exception.status_code, 403)

    def test_admin_can_access_admin_route(self):
        request = make_request(2)

        admin = {
            "user_id": 2,
            "full_name": "Test Admin",
            "role": "Admin"
        }

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=admin
        ):
            result = main.require_admin(request)

        self.assertEqual(result["role"], "Admin")

    def test_unauthenticated_user_is_blocked_from_admin_route(self):
        request = make_request()

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=None
        ):
            with self.assertRaises(HTTPException) as context:
                main.require_admin(request)

        self.assertEqual(context.exception.status_code, 401)

    def test_unauthenticated_user_is_blocked_from_student_route(self):
        request = make_request()

        with patch.object(
            main.authorization_service,
            "get_current_user",
            return_value=None
        ):
            with self.assertRaises(HTTPException) as context:
                main.require_student(request)

        self.assertEqual(context.exception.status_code, 401)


if __name__ == "__main__":
    unittest.main()
