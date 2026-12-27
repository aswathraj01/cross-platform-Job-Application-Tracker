"""Offline regression tests for partial job updates through the FastAPI router."""

import unittest
from unittest.mock import MagicMock, patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.middleware.auth_middleware import get_current_user
from app.routers.jobs import router
from app.services import firebase_service


class JobUpdateTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(router, prefix="/api")
        app.dependency_overrides[get_current_user] = lambda: {"uid": "test-user"}
        self.client = TestClient(app)
        self.record = {
            "company": "Example Co",
            "role": "Developer",
            "status": "Applied",
            "skills": ["Python"],
            "location": "Kochi",
            "notes": "Synthetic notes",
            "application_link": "https://example.com/job",
            "applied_date": "2026-01-01",
            "domain": "example.com",
            "source": "manual",
            "user_id": "test-user",
            "created_at": "2026-01-01T00:00:00",
        }
        self.db = MagicMock()
        self.doc = self.db.collection.return_value.document.return_value.collection.return_value.document.return_value
        self.doc.id = "test-job"
        self.doc.get.return_value.exists = True
        self.doc.get.return_value.to_dict.side_effect = lambda: dict(self.record)
        self.doc.update.side_effect = self.record.update
        self.patcher = patch.object(firebase_service, "get_firestore_client", return_value=self.db)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def update(self, body):
        response = self.client.put("/api/jobs/test-job", json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_explicit_null_clears_optional_fields(self):
        keys = ["location", "notes", "applied_date", "application_link", "domain", "source"]
        result = self.update(dict.fromkeys(keys))
        for key in keys:
            with self.subTest(key=key):
                self.assertIsNone(result[key])
                self.assertIsNone(self.record[key])

    def test_omitted_fields_remain_unchanged(self):
        result = self.update({"status": "Interview"})
        self.assertEqual(result["status"], "Interview")
        self.assertEqual(result["notes"], "Synthetic notes")
        self.assertEqual(result["skills"], ["Python"])
        self.assertNotIn("notes", self.doc.update.call_args.args[0])

    def test_required_fields_cannot_be_cleared(self):
        result = self.update(dict.fromkeys(["company", "role", "status", "skills"]))
        self.assertEqual(result["company"], "Example Co")
        self.assertEqual(result["role"], "Developer")
        self.assertEqual(result["status"], "Applied")
        self.assertEqual(result["skills"], ["Python"])

    def test_empty_skills_and_notes_can_be_saved(self):
        result = self.update({"skills": [], "notes": ""})
        self.assertEqual(result["skills"], [])
        self.assertEqual(result["notes"], "")

    def test_missing_document_returns_404(self):
        self.doc.get.return_value.exists = False
        response = self.client.put("/api/jobs/test-job", json={"notes": None})
        self.assertEqual(response.status_code, 404)
        self.doc.update.assert_not_called()


if __name__ == "__main__":
    unittest.main()
