"""
Pytest configuration and shared fixtures for QRLP tests.

Provides common test fixtures, configuration, and utilities used across
the entire test suite.
"""

import json
import os
import shutil
import tempfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from src import QRLiveProtocol, QRLPConfig
from src.crypto import DataEncryptor, HMACManager, KeyManager


@pytest.fixture(autouse=True)
def isolate_default_key_store(monkeypatch, tmp_path):
    """Tests that use default settings must not read or write operator keys."""
    original_init = KeyManager.__init__

    def isolated_init(self, key_dir=None, *args, **kwargs):
        return original_init(self, key_dir or str(tmp_path / "default-keys"), *args, **kwargs)

    monkeypatch.setattr(KeyManager, "__init__", isolated_init)


@pytest.fixture(autouse=True)
def synthetic_host_inputs(monkeypatch):
    """Protocol construction also collects system info through IdentityManager."""
    platform = SimpleNamespace(
        platform=lambda: "TestOS-1.0-test64",
        system=lambda: "TestOS",
        machine=lambda: "test64",
        processor=lambda: "TestCPU",
        python_version=lambda: "3.11.0",
        node=lambda: "qr.test",
    )
    environment = {"USER": "qr-user", "HOME": "/home/qr-user", "HOSTNAME": "env.test"}
    # Keep file operations real and replace only the app's module bindings.
    host_os = SimpleNamespace(
        getenv=environment.get,
        getcwd=lambda: "/work/qr",
        path=os.path,
        fdopen=os.fdopen,
    )
    monkeypatch.setattr("src.identity_manager.platform", platform)
    monkeypatch.setattr("src.identity_manager.uuid", SimpleNamespace(getnode=lambda: 0x02_12_34_56_78_9A))
    monkeypatch.setattr("src.identity_manager.os", host_os)


@pytest.fixture
def test_config():
    """Test configuration with minimal settings for fast testing."""
    config = QRLPConfig()

    # Minimal settings for testing
    config.update_interval = 0.1  # Fast updates for testing
    config.qr_settings.error_correction_level = "L"  # Minimal error correction
    config.qr_settings.box_size = 8  # Smaller QR codes for testing
    config.blockchain_settings.cache_duration = 1  # Short cache for testing
    config.time_settings.update_interval = 0.1  # Fast time updates

    # Disable external dependencies for testing
    config.blockchain_settings.enabled_chains = set()  # No blockchain calls
    config.time_settings.time_servers = []  # No NTP calls

    return config


@pytest.fixture
def temp_key_dir():
    """Temporary directory for key storage during tests."""
    temp_dir = Path(tempfile.mkdtemp(prefix="qrlp_test_keys_"))
    yield temp_dir
    # Cleanup after tests
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def key_manager(temp_key_dir):
    """Key manager instance for testing."""
    return KeyManager(str(temp_key_dir))


@pytest.fixture
def data_encryptor():
    """Data encryptor instance for testing."""
    return DataEncryptor()


@pytest.fixture
def hmac_manager():
    """HMAC manager instance for testing."""
    return HMACManager()


@pytest.fixture
def qrlp_instance(test_config, temp_key_dir):
    """QRLiveProtocol instance for testing."""
    # Override key directory for testing
    test_config.identity_settings.identity_file = None  # Use auto-generated identity

    return QRLiveProtocol(test_config, key_manager=KeyManager(str(temp_key_dir)))


@pytest.fixture
def sample_qr_data():
    """Sample QR data for testing."""
    return {
        "timestamp": "2025-01-11T15:30:45.123Z",
        "identity_hash": "abc123def456789012345678901234567890",
        "blockchain_hashes": {
            "bitcoin": "00000000000000000008a15c6c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4c4",
            "ethereum": "0x1234567890abcdef1234567890abcdef12345678"
        },
        "time_server_verification": {
            "time.nist.gov": {
                "timestamp": "2025-01-11T15:30:45.123Z",
                "offset": 0.001
            }
        },
        "user_data": {"test": "data"},
        "sequence_number": 1
    }


@pytest.fixture
def sample_signed_qr_data(sample_qr_data):
    """Sample QR data with digital signature for testing."""
    # This would be created by the signature manager in real usage
    signed_data = sample_qr_data.copy()
    signed_data['digital_signature'] = "abc123signature456789"
    signed_data['signing_key_id'] = "test_key_123"
    signed_data['signature_algorithm'] = "rsa"
    return signed_data


@pytest.fixture
def sample_encrypted_qr_data(sample_qr_data):
    """Sample QR data with encrypted fields for testing."""
    # This would be created by the encryptor in real usage
    encrypted_data = sample_qr_data.copy()
    encrypted_data['user_data'] = "encrypted_user_data_here"
    encrypted_data['_encrypted_fields'] = ['user_data']
    encrypted_data['_encryption_key_id'] = "test_encryption_key"
    return encrypted_data


# Test utilities
class TestUtils:
    """Utility functions for testing."""

    @staticmethod
    def create_test_qr_json(data: dict[str, Any]) -> str:
        """Create JSON string for testing."""
        return json.dumps(data, separators=(',', ':'))

    @staticmethod
    def assert_qr_data_structure(qr_data: dict[str, Any]):
        """Assert that QR data has expected structure."""
        required_fields = ['timestamp', 'identity_hash', 'sequence_number']
        for field in required_fields:
            assert field in qr_data, f"Missing required field: {field}"

    @staticmethod
    def assert_verification_result(result: dict[str, Any]):
        """Assert that verification result has expected structure."""
        expected_keys = [
            'valid_json', 'identity_verified', 'time_verified',
            'blockchain_verified', 'signature_verified', 'hmac_verified'
        ]
        for key in expected_keys:
            assert key in result, f"Missing verification field: {key}"


@pytest.fixture
def test_utils():
    """Test utilities instance."""
    return TestUtils()
