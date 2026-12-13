import sys
import unittest
from pathlib import Path
from unittest.mock import call, patch

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from models import LoginRequest, RegisterRequest
from routes.login import login
from routes.register import register
from routes.users import get_users
from security import auth_response, current_user, hash_password
from storage import create_user


class RegisterTests(unittest.TestCase):
    @patch("routes.register.create_user", return_value=True)
    @patch("routes.register.hash_password", return_value=b"password-hash")
    def test_register_persists_normalized_email(self, hash_password_mock, create_user_mock):
        request = RegisterRequest(
            name="Test User",
            email="Test.User@example.com",
            password="correct-horse",
        )

        result = register(request)

        saved_user = create_user_mock.call_args.args[0]
        self.assertEqual(saved_user["email"], "test.user@example.com")
        self.assertEqual(saved_user["password"], b"password-hash")
        hash_password_mock.assert_called_once_with("correct-horse")
        self.assertEqual(result["message"], "Registration successful")

    @patch("routes.register.create_user", return_value=False)
    @patch("routes.register.hash_password", return_value=b"password-hash")
    def test_register_rejects_duplicate_email(self, _, create_user_mock):
        request = RegisterRequest(
            name="Test User",
            email="test@example.com",
            password="correct-horse",
        )

        with self.assertRaises(HTTPException) as error:
            register(request)

        self.assertEqual(error.exception.status_code, 409)
        create_user_mock.assert_called_once()


class DualStorageTests(unittest.TestCase):
    @patch("storage._insert_user", return_value=True)
    @patch("storage.NEON_DATABASE_URL", None)
    @patch("storage.DATABASE_URL", "docker-db")
    def test_create_user_uses_primary_database_when_neon_not_configured(
        self, insert_user_mock
    ):
        user = {"id": "user-1", "email": "test@example.com"}

        self.assertTrue(create_user(user))

        insert_user_mock.assert_called_once_with("docker-db", user)

    @patch("storage._insert_user", side_effect=[True, True])
    @patch("storage.NEON_DATABASE_URL", "neon-db")
    @patch("storage.DATABASE_URL", "docker-db")
    def test_create_user_writes_to_docker_and_neon(self, insert_user_mock):
        user = {"id": "user-1", "email": "test@example.com"}

        self.assertTrue(create_user(user))

        self.assertEqual(
            insert_user_mock.call_args_list,
            [
                call("docker-db", user),
                call("neon-db", user),
            ],
        )

    @patch("storage._delete_user")
    @patch("storage._insert_user", side_effect=[True, False])
    @patch("storage.NEON_DATABASE_URL", "neon-db")
    @patch("storage.DATABASE_URL", "docker-db")
    def test_neon_duplicate_rolls_back_docker_insert(
        self, insert_user_mock, delete_user_mock
    ):
        user = {"id": "user-1", "email": "test@example.com"}

        self.assertFalse(create_user(user))

        delete_user_mock.assert_called_once_with("docker-db", "user-1")

    @patch("storage._delete_user")
    @patch(
        "storage._insert_user",
        side_effect=[True, psycopg.Error("Neon unavailable")],
    )
    @patch("storage.NEON_DATABASE_URL", "neon-db")
    @patch("storage.DATABASE_URL", "docker-db")
    def test_neon_failure_rolls_back_docker_and_surfaces_error(
        self, insert_user_mock, delete_user_mock
    ):
        user = {"id": "user-1", "email": "test@example.com"}

        with self.assertRaises(psycopg.Error):
            create_user(user)

        delete_user_mock.assert_called_once_with("docker-db", "user-1")


class LoginTests(unittest.TestCase):
    @patch("routes.login.get_user_by_email")
    def test_login_accepts_valid_credentials(self, get_user_mock):
        user = {
            "id": "user-1",
            "name": "Test User",
            "email": "test@example.com",
            "password": hash_password("correct-horse"),
        }
        get_user_mock.return_value = user

        result = login(
            LoginRequest(email="TEST@example.com", password="correct-horse")
        )

        get_user_mock.assert_called_once_with("test@example.com")
        self.assertEqual(result["message"], "Login successful")
        self.assertEqual(result["user"]["id"], "user-1")

    @patch("routes.login.get_user_by_email", return_value=None)
    def test_login_rejects_unknown_email(self, get_user_mock):
        with self.assertRaises(HTTPException) as error:
            login(LoginRequest(email="missing@example.com", password="password"))

        self.assertEqual(error.exception.status_code, 401)
        self.assertEqual(error.exception.detail, "Invalid email or password")
        get_user_mock.assert_called_once_with("missing@example.com")


class CurrentUserTests(unittest.TestCase):
    @patch("security.get_user_by_id")
    def test_current_user_loads_user_from_storage(self, get_user_mock):
        user = {
            "id": "user-1",
            "name": "Test User",
            "email": "test@example.com",
            "password": b"password-hash",
        }
        token = auth_response(user, "Login successful")["token"]
        get_user_mock.return_value = user

        result = current_user(
            HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)
        )

        get_user_mock.assert_called_once_with("user-1")
        self.assertEqual(result, {
            "id": "user-1",
            "name": "Test User",
            "email": "test@example.com",
        })

    def test_current_user_requires_credentials(self):
        with self.assertRaises(HTTPException) as error:
            current_user(None)

        self.assertEqual(error.exception.status_code, 401)


class UserListingTests(unittest.TestCase):
    @patch("routes.users.list_users")
    def test_user_listing_omits_password_hashes(self, list_users_mock):
        list_users_mock.return_value = [
            {
                "id": "user-1",
                "name": "Test User",
                "email": "test@example.com",
                "password": b"password-hash",
            }
        ]

        result = get_users()

        self.assertEqual(result["total_users"], 1)
        self.assertEqual(result["users"], [{
            "id": "user-1",
            "name": "Test User",
            "email": "test@example.com",
        }])
        list_users_mock.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
