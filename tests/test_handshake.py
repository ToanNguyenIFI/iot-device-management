import json

from utilities import DEFAULT_COMMANDS
from ws_client import WebSocketManager


class DummyLogger:
    def log(self, _msg: str) -> None:
        return None


def test_default_commands_contains_handshake() -> None:
    handshake_entries = [c for c in DEFAULT_COMMANDS if c.get("name") == "Handshake"]
    assert handshake_entries, "Handshake command not found in DEFAULT_COMMANDS"
    payload = handshake_entries[0]["payload"]
    assert "action" in payload
    assert "clientId" in payload
    assert "token" in payload


def test_ws_send_json_sends_serialized_payload_when_connected() -> None:
    logger = DummyLogger()
    ws_manager = WebSocketManager(logger=logger)
    ws_manager.connected = True

    class DummyWS:
        def __init__(self) -> None:
            self.sent = []

        def send(self, s: str) -> None:
            self.sent.append(s)

    dummy = DummyWS()
    ws_manager.ws_app = dummy
    payload = {"action": "handshake", "clientId": "c1"}
    ws_manager.send_json(payload)

    assert dummy.sent, "No message sent"
    assert dummy.sent[0] == json.dumps(payload)
