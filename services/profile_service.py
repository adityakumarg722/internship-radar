
from repositories.user_repository import UserRepository
from repositories.skill_repository import SkillRepository


class ProfileService:

    VALID_PROFICIENCIES = {
        "Beginner",
        "Intermediate",
        "Advanced"
    }

    def __init__(self):
        self.user_repo = UserRepository()
        self.skill_repo = SkillRepository()

    def get_profile(self, user_id):
        return self.user_repo.get_user_by_id(user_id)

    def get_skills(self, user_id):
        return self.skill_repo.get_user_skills(user_id)

    def get_available_skills(self):
        return self.skill_repo.get_all_skills()

    def add_skill(self, user_id, skill_id, proficiency):

        if proficiency not in self.VALID_PROFICIENCIES:
            return False

        return self.skill_repo.add_user_skill(
            user_id, skill_id, proficiency
        )

    def update_skill(self, user_id, skill_id, proficiency):

        if proficiency not in self.VALID_PROFICIENCIES:
            return False

        return self.skill_repo.update_user_skill(
            user_id, skill_id, proficiency
        )

    def remove_skill(self, user_id, skill_id):
        return self.skill_repo.remove_user_skill(user_id, skill_id)
