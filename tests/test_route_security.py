import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class RouteSecurityTests(unittest.TestCase):
    paths = [
        "/api/v1/automatizacion/onboarding",
        "/api/v1/automatizacion/onboarding/preview-schedule",
        "/api/v1/automatizacion/onboarding/send-email",
        "/api/v1/automatizacion/onboarding/voluntariado",
        "/api/v1/automatizacion/onboarding/voluntariado/preview-schedule",
        "/api/v1/automatizacion/masterclass/access",
        "/api/v1/automatizacion/masterclass/send-reminder",
    ]
    cron = "/api/v1/automatizacion/onboarding/process-scheduled-emails"

    def setUp(self):
        self.client = TestClient(app)
        for name in ("app.routes.onboarding._send_pdc_email",
                     "app.routes.masterclass.send_masterclass_access_email",
                     "app.routes.masterclass.send_masterclass_reminder_email",
                     "app.services.resend_service.resend.Emails.send",
                     "app.services.sheet_service.requests.post"):
            guard = patch(name, side_effect=AssertionError("External side effect attempted"))
            guard.start()
            self.addCleanup(guard.stop)

    def test_all_routes_reject_missing_or_incorrect_secret(self):
        with patch("app.core.security.settings", SimpleNamespace(onboarding_api_secret="x" * 32)):
            for path in self.paths:
                for headers in ({}, {"X-Onboarding-Secret": "wrong"}):
                    with self.subTest(path=path, headers=headers):
                        self.assertEqual(self.client.post(path, json={}, headers=headers).status_code, 401)

    def test_missing_config_fails_closed(self):
        with patch("app.core.security.settings", SimpleNamespace(onboarding_api_secret=None)):
            for path in self.paths:
                with self.subTest(path=path):
                    self.assertEqual(self.client.post(path, json={}).status_code, 503)

    def test_cron_requires_config_and_correct_header(self):
        with patch("app.routes.onboarding.settings", SimpleNamespace(pdc_cron_secret=None)):
            self.assertEqual(self.client.post(self.cron, json={}).status_code, 503)
        with patch("app.routes.onboarding.settings", SimpleNamespace(pdc_cron_secret="test-cron")):
            self.assertEqual(self.client.post(self.cron, json={}).status_code, 401)
            self.assertEqual(self.client.post(self.cron, json={}, headers={"X-Cron-Secret": "wrong"}).status_code, 401)

    def test_debug_route_removed(self):
        self.assertEqual(self.client.get("/debug/env").status_code, 404)
