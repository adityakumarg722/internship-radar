
from repositories.skill_repository import SkillRepository
from repositories.internship_repository import InternshipRepository


class MatchingService:

    def __init__(self):

        self.skill_repo = SkillRepository()
        self.internship_repo = InternshipRepository()

        # Proficiency multipliers
        self.proficiency_weights = {
            "beginner": 0.50,
            "intermediate": 0.75,
            "advanced": 1.00
        }

    def calculate_match(self, user_id, internship_id):

        user_skills = self.skill_repo.get_user_skills(user_id)

        required_skills = self.internship_repo.get_internship_skills(
            internship_id
        )

        # Create a dictionary of skill names and proficiency levels
        user_skill_map = {
            skill["skill_name"].strip().casefold():
            skill["proficiency"].strip().casefold()
            for skill in user_skills
        }

        matched_skills = []
        missing_skills = []

        earned_points = 0
        maximum_points = 0

        for skill in required_skills:

            skill_name = skill["skill_name"]
            importance = skill["importance"]

            # Determine importance weight
            if importance == "Required":
                base_points = 2
            else:
                base_points = 1

            maximum_points += base_points

            normalized_name = skill_name.strip().casefold()

            if normalized_name in user_skill_map:

                proficiency = user_skill_map[normalized_name]

                multiplier = self.proficiency_weights.get(
                    proficiency, 0
                )

                points_earned = base_points * multiplier

                earned_points += points_earned

                matched_skills.append({
                    "skill_name": skill_name,
                    "proficiency": proficiency,
                    "importance": importance,
                    "points_earned": points_earned
                })

            else:

                missing_skills.append({
                    "skill_name": skill_name,
                    "importance": importance
                })

        if maximum_points == 0:

            match_score = 0

        else:

            match_score = round(
                (earned_points / maximum_points) * 100,
                2
            )

        return {
            "user_id": user_id,
            "internship_id": internship_id,
            "match_score": match_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills
        }
