
import unittest

from services.matching_service import MatchingService


# Fake repository for student skills
class FakeSkillRepository:

    def get_user_skills(self, user_id):

        return [
            {
                "skill_name": "Python",
                "proficiency": "Intermediate"
            },
            {
                "skill_name": "SQL",
                "proficiency": "Advanced"
            }
        ]


# Fake repository for internship requirements
class FakeInternshipRepository:

    def get_internship_skills(self, internship_id):

        return [
            {
                "skill_name": "Python",
                "importance": "Required"
            },
            {
                "skill_name": "SQL",
                "importance": "Preferred"
            },
            {
                "skill_name": "Machine Learning",
                "importance": "Required"
            }
        ]


class TestMatchingService(unittest.TestCase):

    def setUp(self):

        self.matching_service = MatchingService()

        # Replace real repositories with fake repositories
        self.matching_service.skill_repo = FakeSkillRepository()

        self.matching_service.internship_repo = (
            FakeInternshipRepository()
        )

    def test_match_score(self):

        result = self.matching_service.calculate_match(2, 2)

        # Python: 2 * 0.75 = 1.5
        # SQL: 1 * 1.00 = 1
        # Machine Learning: 0
        # Maximum: 2 + 1 + 2 = 5

        self.assertEqual(result["match_score"], 50.0)

    def test_matched_skills(self):

        result = self.matching_service.calculate_match(2, 2)

        matched_names = [
            skill["skill_name"]
            for skill in result["matched_skills"]
        ]

        self.assertIn("Python", matched_names)
        self.assertIn("SQL", matched_names)

    def test_missing_skills(self):

        result = self.matching_service.calculate_match(2, 2)

        missing_names = [
            skill["skill_name"]
            for skill in result["missing_skills"]
        ]

        self.assertIn("Machine Learning", missing_names)

    def test_empty_requirements(self):

        self.matching_service.internship_repo = (
            EmptyInternshipRepository()
        )

        result = self.matching_service.calculate_match(2, 2)

        self.assertEqual(result["match_score"], 0)


class EmptyInternshipRepository:

    def get_internship_skills(self, internship_id):

        return []


if __name__ == "__main__":
    unittest.main()
