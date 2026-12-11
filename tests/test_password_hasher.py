
import unittest

from utils.password_hasher import PasswordHasher


class TestPasswordHasher(unittest.TestCase):

    def test_password_hashing(self):
        password = "Aditya@123"

        hashed = PasswordHasher.hash_password(password)

        self.assertNotEqual(password, hashed)
        self.assertTrue(
            PasswordHasher.verify_password(password, hashed)
        )

    def test_wrong_password(self):
        password = "Aditya@123"

        hashed = PasswordHasher.hash_password(password)

        self.assertFalse(
            PasswordHasher.verify_password("WrongPassword", hashed)
        )

    def test_different_salts(self):
        password = "Aditya@123"

        hash1 = PasswordHasher.hash_password(password)
        hash2 = PasswordHasher.hash_password(password)

        self.assertNotEqual(hash1, hash2)

    def test_empty_password(self):
        with self.assertRaises(ValueError):
            PasswordHasher.hash_password("")


if __name__ == "__main__":
    unittest.main()
