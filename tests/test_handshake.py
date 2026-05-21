import pytest
import json
from unittest.mock import MagicMock, patch
from utilities import DEFAULT_COMMANDS
from ws_client import WebSocketManager


## ============ DEFAULT_COMMANDS TESTS ============

def test_default_commands_contains_handshake():
    """Test that Handshake preset exists in DEFAULT_COMMANDS."""
    handshake_commands = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"]
    assert len(handshake_commands) == 1, "Handshake command not found in DEFAULT_COMMANDS"


def test_handshake_command_is_not_empty():
    """Test that Handshake command has a name and payload."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    assert handshake["name"] == "Handshake"
    assert handshake["payload"] is not None
    assert isinstance(handshake["payload"], dict)


def test_handshake_payload_has_required_fields():
    """Test that Handshake payload contains required fields."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    payload = handshake["payload"]
    
    assert "action" in payload, "action field missing"
    assert payload["action"] == "handshake", "action should be 'handshake'"
    assert "clientId" in payload, "clientId field missing"
    assert "token" in payload, "token field missing"


def test_handshake_payload_has_optional_capabilities():
    """Test that Handshake payload includes optional capabilities field."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    payload = handshake["payload"]
    
    # capabilities is optional but recommended
    if "capabilities" in payload:
        assert isinstance(payload["capabilities"], dict), "capabilities should be a dict"


def test_handshake_payload_is_json_serializable():
    """Test that Handshake payload can be serialized to JSON."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    payload = handshake["payload"]
    
    # Should not raise exception
    json_str = json.dumps(payload)
    assert json_str is not None
    
    # Should be deserializable
    deserialized = json.loads(json_str)
    assert deserialized["action"] == "handshake"


def test_handshake_payload_structure():
    """Test that Handshake payload has expected structure."""
    handshake = [cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"][0]
    payload = handshake["payload"]
    
    # Should be serializable to JSON
    json_str = json.dumps(payload)
    assert json_str is not None
    
    # Payload should be a dictionary
    assert isinstance(payload, dict)


## ============ WEBSOCKETMANAGER TESTS ============


## ============ WEBSOCKETMANAGER TESTS ============

def test_websocket_manager_send_json_when_connected():
    """Test that WebSocketManager.send_json sends the correct payload when connected."""
    mock_logger = MagicMock()
    ws_manager = WebSocketManager(logger=mock_logger)
    
    # Simulate connection state
    ws_manager.connected = True
    
    # Create a mock WebSocket app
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


def test_websocket_manager_send_json_logs_message():
    """Test that WebSocketManager logs when sending JSON."""
    mock_logger = MagicMock()
    ws_manager = WebSocketManager(logger=mock_logger)
    ws_manager.connected = True
    ws_manager.ws_app = MagicMock()
    
    payload = {"action": "handshake", "clientId": "test"}
    ws_manager.send_json(payload)
    
    # Verify logger.log was called
    assert mock_logger.log.called
    log_message = str(mock_logger.log.call_args_list[0])
    assert "Sent WebSocket message" in log_message or "sent" in log_message.lower()


def test_websocket_manager_send_json_empty_payload():
    """Test that WebSocketManager can send empty handshake fields."""
    mock_logger = MagicMock()
    ws_manager = WebSocketManager(logger=mock_logger)
    ws_manager.connected = True
    ws_manager.ws_app = MagicMock()
    sent_payloads = []
    ws_manager.ws_app.send = lambda p: sent_payloads.append(p)
    
    # Send handshake with empty clientId and token
    payload = {"action": "handshake", "clientId": "", "token": ""}
    ws_manager.send_json(payload)
    
    assert len(sent_payloads) == 1
    sent_json = json.loads(sent_payloads[0])
    assert sent_json["clientId"] == ""
    assert sent_json["token"] == ""


## ============ UI BEHAVIOR TESTS ============

def test_ui_handshake_variables_initialization():
    """Test that UI initializes handshake-related variables."""
    from ui import AppUI
    import tkinter as tk
    
    # Create root window for testing
    root = tk.Tk()
    root.withdraw()  # Hide window
    
    try:
        # AppUI will initialize variables during __init__
        ui = AppUI()
        
        # Check that handshake variables exist
        assert hasattr(ui, 'auto_handshake_var'), "auto_handshake_var not found"
        assert hasattr(ui, 'client_id_var'), "client_id_var not found"
        assert hasattr(ui, 'token_var'), "token_var not found"
        
        # Check initial values
        assert ui.auto_handshake_var.get() == False, "auto_handshake should be False by default"
        assert isinstance(ui.client_id_var.get(), str), "client_id_var should be a string"
        assert isinstance(ui.token_var.get(), str), "token_var should be a string"
        
    finally:
        try:
            root.destroy()
        except:
            pass


def test_ui_auto_send_handshake_on_connect():
    """Test that UI sends handshake automatically when checkbox is enabled."""
    from ui import AppUI
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    try:
        ui = AppUI()
        
        # Mock the WebSocket manager's send_json method
        ui.ws_manager.send_json = MagicMock()
        ui.ws_manager.connected = False
        
        # Set handshake configuration
        ui.auto_handshake_var.set(True)
        ui.client_id_var.set("device-test-001")
        ui.token_var.set("token-xyz")
        
        # Trigger the auto-send by simulating connection
        ui._handle_ws_status_change(True)
        
        # Verify send_json was called
        assert ui.ws_manager.send_json.called, "send_json should be called when connected with auto_handshake enabled"
        
        # Get the payload that was sent
        call_args = ui.ws_manager.send_json.call_args
        sent_payload = call_args[0][0]  # First positional argument
        
        assert sent_payload["action"] == "handshake"
        assert sent_payload["clientId"] == "device-test-001"
        assert sent_payload["token"] == "token-xyz"
        
    finally:
        try:
            root.destroy()
        except:
            pass


def test_ui_no_auto_send_when_unchecked():
    """Test that UI does not send handshake when checkbox is unchecked."""
    from ui import AppUI
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    try:
        ui = AppUI()
        
        # Mock the WebSocket manager's send_json method
        ui.ws_manager.send_json = MagicMock()
        
        # Ensure handshake is disabled
        ui.auto_handshake_var.set(False)
        
        # Simulate connection
        ui._handle_ws_status_change(True)
        
        # Verify send_json was NOT called
        assert not ui.ws_manager.send_json.called, "send_json should not be called when auto_handshake is disabled"
        
    finally:
        try:
            root.destroy()
        except:
            pass


def test_ui_handshake_preset_loads_correctly():
    """Test that loading Handshake preset populates the request text."""
    from ui import AppUI
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    try:
        ui = AppUI()
        
        # Find Handshake preset index
        handshake_index = None
        for idx, cmd in enumerate(DEFAULT_COMMANDS):
            if cmd["name"] == "Handshake":
                handshake_index = idx
                break
        
        assert handshake_index is not None, "Handshake preset not found"
        
        # Load the Handshake preset
        ui._load_default_command(handshake_index)
        
        # Get the request text
        request_text = ui._get_request_text()
        parsed = json.loads(request_text)
        
        # Verify it contains handshake action
        assert parsed["action"] == "handshake"
        assert "clientId" in parsed
        assert "token" in parsed
        
    finally:
        try:
            root.destroy()
        except:
            pass


## ============ INTEGRATION TESTS ============

def test_handshake_full_flow():
    """Integration test: Full handshake flow from UI to WebSocket send."""
    from ui import AppUI
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    try:
        ui = AppUI()
        ui.ws_manager.send_json = MagicMock()
        
        # Setup
        ui.auto_handshake_var.set(True)
        ui.client_id_var.set("test-device")
        ui.token_var.set("secret-token")
        
        # Simulate WebSocket connection success
        ui._handle_ws_status_change(True)
        
        # Verify handshake was sent
        assert ui.ws_manager.send_json.called
        payload = ui.ws_manager.send_json.call_args[0][0]
        
        assert payload["action"] == "handshake"
        assert payload["clientId"] == "test-device"
        assert payload["token"] == "secret-token"
        
    finally:
        try:
            root.destroy()
        except:
            pass


def test_handshake_with_empty_credentials():
    """Test that handshake works even with empty Client ID and Token."""
    from ui import AppUI
    import tkinter as tk
    
    root = tk.Tk()
    root.withdraw()
    
    try:
        ui = AppUI()
        ui.ws_manager.send_json = MagicMock()
        
        # Setup with empty credentials
        ui.auto_handshake_var.set(True)
        ui.client_id_var.set("")
        ui.token_var.set("")
        
        # Should not raise an exception
        ui._handle_ws_status_change(True)
        
        assert ui.ws_manager.send_json.called
        payload = ui.ws_manager.send_json.call_args[0][0]
        
        assert payload["clientId"] == ""
        assert payload["token"] == ""
        
    finally:
        try:
            root.destroy()
        except:
            pass

