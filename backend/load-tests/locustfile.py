from locust import HttpUser, between, task


class PolicyholderUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.token = None
        unique = self.environment.runner.user_count if self.environment.runner else 1
        email = f"loadtest{unique}@example.com"
        payload = {
            "email": email,
            "password": "Password123",
            "full_name": "Load Tester",
            "phone": "9876543210",
        }
        register = self.client.post("/api/auth/register", json=payload)
        if register.status_code == 409:
            register = self.client.post("/api/auth/login", json={"email": email, "password": "Password123"})
        if register.status_code in (200, 201):
            self.token = register.json()["access_token"]

    def _headers(self):
        if not self.token:
            return {}
        return {"Authorization": f"Bearer {self.token}"}

    @task(3)
    def list_notifications(self):
        self.client.get("/api/notifications", headers=self._headers())

    @task(2)
    def list_claims(self):
        self.client.get("/api/claims", headers=self._headers())

    @task(1)
    def health(self):
        self.client.get("/health")
