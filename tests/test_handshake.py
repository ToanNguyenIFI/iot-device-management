import pytest
from unittest.mock import MagicMock
from utilities import DEFAULT_COMMANDS
from ws_client import WebSocketManager


def test_default_commands_contains_handshake():
    """Test that Handshake preset exists in DEFAULT_COMMANDS."""
    handshake_commands = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"]
    assert len(handshake_commands) == 1, "Handshake command not found in DEFAULT_COMMANDS"
    
    handshake = handshake_commands[0]
    payload = handshake["payload"]
    
    # Verify required fields
    assert "action" in payload
    assert payload["action"] == "handshake"
    assert "clientId" in payload
    assert "token" in payload


def test_handshake_payload_structure():
    """Test that Handshake payload has expected structure."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    payload = handshake["payload"]
    
    # Should be serializable to JSON
    import json
    json_str = json.dumps(payload)
    assert json_str is not None
    
    # Payload should be a dictionary
    assert isinstance(payload, dict)


def test_websocket_manager_send_json_when_connected():
    """Test that WebSocketManager.send_json sends the correct payload when connected."""
    # Create a mock logger
    mock_logger = MagicMock()
    
    # Create WebSocketManager instance
    ws_manager = WebSocketManager(logger=mock_logger)
    
    # Simulate connection state
    ws_manager.connected = True
    
    # Create a mock WebSocket app with a send method
    ws_manager.ws_app = MagicMock()
    sent_payloads = []
    
    def mock_send(payload_json):
        sent_payloads.append(payload_json)
    
    ws_manager.ws_app.send = mock_send
    
    # Send a handshake payload
    handshake_payload = {
        "action": "handshake",
        "clientId": "test-device-001",
        "token": "test-token-123",
    }
    
    ws_manager.send_json(handshake_payload)
    
    # Assert that send was called with the correct JSON
    import json
    assert len(sent_payloads) == 1
    sent_json = json.loads(sent_payloads[0])
    assert sent_json["action"] == "handshake"
    assert sent_json["clientId"] == "test-device-001"
    assert sent_json["token"] == "test-token-123"


def test_websocket_manager_send_json_not_connected():
    """Test that WebSocketManager.send_json does not send when not connected."""
    mock_logger = MagicMock()
    ws_manager = WebSocketManager(logger=mock_logger)
    
    # Ensure not connected
    ws_manager.connected = False
    ws_manager.ws_app = None
    
    # Attempt to send
    payload = {"action": "handshake"}
    ws_manager.send_json(payload)
    
    # Verify logger was called with "not connected" message
    assert any("not connected" in str(call).lower() for call in mock_logger.log.call_args_list)
