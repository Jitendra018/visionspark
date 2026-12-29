import base64
import unittest

from app import create_app


class TaskApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({
            "TESTING": True,
            "USER_PASSWORDS": {"alice": "alice-test-pass", "bob": "bob-test-pass"},
        })
        self.client = self.app.test_client()
        self.alice = self._auth("alice", "alice-test-pass")
        self.bob = self._auth("bob", "bob-test-pass")

    @staticmethod
    def _auth(username, password):
        token = base64.b64encode(f"{username}:{password}".encode()).decode()
        return {"Authorization": f"Basic {token}"}

    def test_create_list_patch_and_delete(self):
        created = self.client.post("/tasks", json={"title": "Revise SQL"}, headers=self.alice)
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.headers["Location"], "/tasks/1")
        self.assertEqual(created.json["title"], "Revise SQL")

        self.assertEqual(self.client.get("/tasks", headers=self.alice).json[0]["id"], 1)
        updated = self.client.patch("/tasks/1", json={"done": True}, headers=self.alice)
        self.assertEqual((updated.status_code, updated.json["done"]), (200, True))
        repeated = self.client.patch("/tasks/1", json={"done": True}, headers=self.alice)
        self.assertEqual(repeated.json["done"], True)

        deleted = self.client.delete("/tasks/1", headers=self.alice)
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(self.client.get("/tasks/1", headers=self.alice).status_code, 404)

    def test_authentication_precedes_body_validation(self):
        response = self.client.post("/tasks", data="not-json", content_type="application/json")
        self.assertEqual(response.status_code, 401)
        self.assertIn("WWW-Authenticate", response.headers)
        self.assertEqual(response.json["error"], "authentication_required")

    def test_non_object_json_and_empty_title_are_rejected(self):
        for body in ([], "text", None):
            response = self.client.post("/tasks", json=body, headers=self.alice)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json["error"], "invalid_body")
        for title in ("", "  ", 12, None):
            response = self.client.post("/tasks", json={"title": title}, headers=self.alice)
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.json["error"], "title_required")

    def test_invalid_patch_values_and_fields_are_rejected(self):
        self.client.post("/tasks", json={"title": "Read"}, headers=self.alice)
        for body in ({"done": 1}, {"done": "true"}, {"extra": "x"}, {}, []):
            response = self.client.patch("/tasks/1", json=body, headers=self.alice)
            self.assertEqual(response.status_code, 400)

    def test_second_user_cannot_read_update_or_delete_first_users_task(self):
        self.client.post("/tasks", json={"title": "Private task"}, headers=self.alice)
        self.assertEqual(self.client.get("/tasks/1", headers=self.bob).status_code, 404)
        self.assertEqual(self.client.patch("/tasks/1", json={"done": True}, headers=self.bob).status_code, 404)
        self.assertEqual(self.client.delete("/tasks/1", headers=self.bob).status_code, 404)
        self.assertEqual(self.client.get("/tasks", headers=self.bob).json, [])

    def test_list_filters_and_caps_page_size(self):
        for title in ("one", "two"):
            self.client.post("/tasks", json={"title": title}, headers=self.alice)
        self.client.patch("/tasks/1", json={"done": True}, headers=self.alice)
        self.assertEqual(len(self.client.get("/tasks?done=true", headers=self.alice).json), 1)
        self.assertEqual(len(self.client.get("/tasks?limit=1", headers=self.alice).json), 1)
        self.assertEqual(self.client.get("/tasks?limit=0", headers=self.alice).status_code, 400)

    def test_public_status_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Task API is running", response.data)


if __name__ == "__main__":
    unittest.main()
