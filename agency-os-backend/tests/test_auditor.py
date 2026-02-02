import pytest
from unittest.mock import MagicMock, patch
from app.agents.auditor import AuditorAgent

@pytest.fixture
def auditor():
    return AuditorAgent()

def test_auditor_initialization(auditor):
    assert auditor.name == "Auditor"
    assert "Quality Assurance and Debugging" in auditor.system_prompt

@patch("subprocess.run")
def test_run_tests_success(mock_subprocess, auditor):
    mock_subprocess.return_value = MagicMock(stdout="Test passed", stderr="", returncode=0)
    result = auditor.run_tests("tests/")
    assert "Test passed" in result
    mock_subprocess.assert_called_once()

@patch("subprocess.run")
def test_run_tests_failure(mock_subprocess, auditor):
    # Simulate an exception during subprocess execution
    mock_subprocess.side_effect = Exception("Subprocess failed")
    result = auditor.run_tests("tests/")
    assert "Error running tests: Subprocess failed" in result

@patch("google.cloud.logging.Client")
def test_check_cloud_run_logs(mock_logging_client, auditor):
    mock_client_instance = MagicMock()
    mock_logging_client.return_value = mock_client_instance
    
    # Mock log entries
    mock_entry = MagicMock()
    mock_entry.timestamp.isoformat.return_value = "2023-10-27T10:00:00Z"
    mock_entry.payload = "Error: Something went wrong"
    mock_client_instance.list_entries.return_value = [mock_entry]

    logs = auditor.check_cloud_run_logs("test-project", "test-service")
    
    assert len(logs) == 1
    assert "[2023-10-27T10:00:00Z] Error: Something went wrong" in logs[0]

def test_perform_self_correction(auditor):
    context = "AttributeError: 'NoneType' object has no attribute 'foo'"
    response = auditor.perform_self_correction(context)
    assert "Self-correction initiated" in response
    assert context in response
