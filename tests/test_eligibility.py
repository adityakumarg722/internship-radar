
import unittest
from datetime import date, timedelta

from services.eligibility_service import EligibilityService

class TestEligibilityService(unittest.TestCase):

    def setUp(self):
        self.service = EligibilityService()

        self.user = {
            "user_id": 2,
            "full_name": "Aditya Gupta",
            "graduation_year": 2029
        }

        self.internship = {
            "internship_id": 1,
            "role": "Python Developer Intern",
            "application_deadline": date.today() + timedelta(days=30)
        }

    def test_eligible_student(self):

        result = self.service.check_eligibility(
            self.user, self.internship
        )

        self.assertTrue(result["is_eligible"])
        self.assertEqual(result["reasons"], [])

    def test_missing_graduation_year(self):

        self.user["graduation_year"] = None

        result = self.service.check_eligibility(
            self.user, self.internship
        )

        self.assertFalse(result["is_eligible"])
        self.assertIn(
            "Graduation year is missing.",
            result["reasons"]
        )

    def test_expired_deadline(self):

        self.internship["application_deadline"] = (
            date.today() - timedelta(days=1)
        )

        result = self.service.check_eligibility(
            self.user, self.internship
        )

        self.assertFalse(result["is_eligible"])
        self.assertIn(
            "Application deadline has passed.",
            result["reasons"]
        )

    def test_missing_deadline(self):

        self.internship["application_deadline"] = None

        result = self.service.check_eligibility(
            self.user, self.internship
        )

        self.assertTrue(result["is_eligible"])

if __name__ == "__main__":
    unittest.main()