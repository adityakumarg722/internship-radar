
from repositories.bookmark_repository import BookmarkRepository


class BookmarkService:

    def __init__(self):

        self.bookmark_repo = BookmarkRepository()

    def bookmark_internship(self, user_id, internship_id):

        return self.bookmark_repo.add_bookmark(
            user_id,
            internship_id
        )

    def remove_bookmark(self, user_id, internship_id):

        return self.bookmark_repo.remove_bookmark(
            user_id,
            internship_id
        )

    def get_bookmarks(self, user_id):

        return self.bookmark_repo.get_user_bookmarks(user_id)
