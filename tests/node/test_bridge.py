import pytest
from node.telephony.backend import MockTelephonyBackend


@pytest.mark.asyncio
async def test_call_bridge_connection_command():
    backend = MockTelephonyBackend()
    handle = await backend.place_call("+37100000000")

    # Command in dialogue triggering bridge
    target_contact_phone = "+37199999999"
    await backend.bridge(handle, target_contact_phone)

    # Acceptance criteria: real bridging of two numbers by command in dialogue
    assert len(backend.bridged_numbers) == 1
    assert backend.bridged_numbers[0] == target_contact_phone
