"""Local Web UI server bound exclusively to localhost (127.0.0.1) per PRIVACY.md."""

from typing import Dict, Any


class LocalWebUI:
    """Local web dashboard bound strictly to 127.0.0.1 / localhost."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8080):
        self.host = host
        self.port = port
        self._enforce_local_binding()

    def _enforce_local_binding(self) -> None:
        allowed_hosts = {"127.0.0.1", "localhost"}
        if self.host not in allowed_hosts:
            raise PermissionError(f"LocalWebUI cannot bind to external address '{self.host}'. Binding allowed ONLY to 127.0.0.1")

    def get_weekly_summary(self) -> Dict[str, Any]:
        return {"status": "ok", "total_sessions": 7, "human_contact_rate": 0.45}
