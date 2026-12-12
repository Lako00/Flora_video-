import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from flora.api import create_app

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.client=TestClient(create_app(self.root, password="test-password-123", dist=self.root/"missing"))
        self.auth=("flora","test-password-123")
        self.headers={"X-Flora-Request":"1"}

    def test_auth_required(self):
        self.assertEqual(self.client.get("/api/projects").status_code,401)
        self.assertEqual(self.client.get("/api/health", auth=self.auth).status_code,200)

    def test_missing_password_fails_closed(self):
        client=TestClient(create_app(self.root,password=""))
        self.assertEqual(client.get("/api/health").status_code,503)

    def test_csrf_guard(self):
        self.assertEqual(self.client.delete("/api/projects/unknown",auth=self.auth).status_code,403)

    def test_consent_required(self):
        response=self.client.post("/api/projects",auth=self.auth,headers=self.headers,
                                  data={"title":"Teste","consent":"false"},files={"video":("a.mp4",b"abc")})
        self.assertEqual(response.status_code,400)

    def test_project_lifecycle(self):
        with patch("flora.core.probe", return_value={"width":640,"height":480}):
            response=self.client.post("/api/projects",auth=self.auth,headers=self.headers,
                                      data={"title":"Teste","consent":"true"},files={"video":("a.mp4",b"abc")})
        self.assertEqual(response.status_code,201,response.text)
        item=response.json()
        self.assertEqual(item["metadata"]["width"],640)
        self.assertEqual(self.client.get("/api/projects",auth=self.auth).json()[0]["id"],item["id"])
        self.assertEqual(self.client.get(item["video_url"],auth=self.auth).content,b"abc")
        self.assertEqual(self.client.delete("/api/projects/"+item["id"],auth=self.auth,headers=self.headers).status_code,200)
        self.assertEqual(self.client.get("/api/projects",auth=self.auth).json(),[])
