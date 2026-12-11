
import unittest
from unittest.mock import patch

from services.bookmark_service import BookmarkService

class TestBookmarkService(unittest.TestCase):

    @patch("services.bookmark_service.BookmarkRepository")
    def setUp(self, mock_repository):

        self.mock_repository = mock_repository.return_value
        self.service = BookmarkService()

    def test_bookmark_internship(self):

        self.mock_repository.add_bookmark.return_value = True

        result = self.service.bookmark_internship(2, 1)

        self.assertTrue(result)

        self.mock_repository.add_bookmark.assert_called_once_with(
            2, 1
        )

    def test_remove_bookmark(self):

        self.mock_repository.remove_bookmark.return_value = True

        result = self.service.remove_bookmark(2, 1)

        self.assertTrue(result)

    def test_get_bookmarks(self):

        sample_bookmarks = [
            {"internship_id": 1, "company_name": "Google"}
        ]

        self.mock_repository.get_user_bookmarks.return_value = (
            sample_bookmarks
        )

        result = self.service.get_bookmarks(2)

        self.assertEqual(result, sample_bookmarks)

if __name__ == "__main__":
    unittest.main()