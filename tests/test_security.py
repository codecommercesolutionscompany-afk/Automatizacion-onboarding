import unittest

from fastapi import HTTPException

from app.core.security import validate_shared_secret


class SharedSecretTests(unittest.TestCase):
    def test_missing_configuration(self):
        for expected in (None, "", " ", "short"):
            with self.subTest(expected=expected), self.assertRaises(HTTPException) as exc:
                validate_shared_secret(expected, "supplied", minimum_bytes=32)
            self.assertEqual(exc.exception.status_code, 503)

    def test_missing_or_wrong_secret(self):
        for supplied in (None, "", "incorrect", "ñ"):
            with self.subTest(supplied=supplied), self.assertRaises(HTTPException) as exc:
                validate_shared_secret("x" * 32, supplied, minimum_bytes=32)
            self.assertEqual(exc.exception.status_code, 401)

    def test_valid_secret(self):
        self.assertIsNone(validate_shared_secret("x" * 32, "x" * 32, minimum_bytes=32))

    def test_legacy_cron_header(self):
        self.assertIsNone(validate_shared_secret("test-cron", "test-cron"))


if __name__ == "__main__":
    unittest.main()
