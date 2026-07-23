import pytest
from node.web_ui import LocalWebUI


def test_web_ui_inaccessible_from_external_address():
    # 1. Successful local binding
    local_ui = LocalWebUI(host="127.0.0.1", port=8080)
    summary = local_ui.get_weekly_summary()
    assert summary["status"] == "ok"

    # 2. Acceptance criteria: binding to external interface (e.g., 0.0.0.0 or external IP) is forbidden and raises error
    with pytest.raises(PermissionError) as exc_info:
        LocalWebUI(host="0.0.0.0", port=8080)

    assert "cannot bind to external address" in str(exc_info.value)
