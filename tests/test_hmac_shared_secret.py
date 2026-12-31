"""Tests for shared-secret HMAC configuration across processes."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from src.cli import cli
from src.config import QRLPConfig
from src.core import QRLiveProtocol
from src.crypto import HMACManager


def test_hmac_key_id_is_stable_for_shared_key():
    first = HMACManager(master_key=b"shared-key-material")
    second = HMACManager(master_key=b"shared-key-material")
    assert first.key_id == second.key_id

    payload = first.create_integrity_checked_qr({"value": 1})
    assert payload["_hmac_key_id"] == second.key_id
    assert second.verify_integrity_checked_qr(payload) is True


def test_different_hmac_keys_do_not_verify():
    issuer = HMACManager(master_key=b"issuer-key")
    verifier = HMACManager(master_key=b"verifier-key")
    payload = issuer.create_integrity_checked_qr({"value": 1})
    assert verifier.verify_integrity_checked_qr(payload) is False


def _offline_config() -> QRLPConfig:
    """Keep protocol round trips independent of time servers and chain providers."""
    config = QRLPConfig()
    config.time_settings.time_servers = []
    config.blockchain_settings.enabled_chains = set()
    return config


def test_protocol_uses_configured_hmac_key():
    issuer_config = _offline_config()
    issuer_config.security_settings.hmac_key = "shared-secret"
    verifier_config = _offline_config()
    verifier_config.security_settings.hmac_key = "shared-secret"

    issuer = QRLiveProtocol(issuer_config)
    verifier = QRLiveProtocol(verifier_config)
    assert issuer.hmac_manager.key_id == verifier.hmac_manager.key_id

    qr_data, _ = issuer.generate_single_qr(sign_data=False, encrypt_data=False)
    result = verifier.verify_qr_data(qr_data.to_json())
    assert result["hmac_verified"] is True
    assert result["trust_mode"] == "local_hmac"
    assert result["valid"] is True


def test_protocol_without_shared_key_is_not_cross_process_verifiable():
    issuer = QRLiveProtocol(_offline_config())
    verifier = QRLiveProtocol(_offline_config())
    qr_data, _ = issuer.generate_single_qr(sign_data=False, encrypt_data=False)
    result = verifier.verify_qr_data(qr_data.to_json())
    assert result["hmac_verified"] is False
    assert result["trust_mode"] == "none"
    assert result["valid"] is False


def _write_hmac_config(path: Path, key_dir: str, hmac_key: str | None) -> None:
    security: dict[str, object] = {"key_dir": key_dir, "issuer_id": "issuer-hmac"}
    if hmac_key is not None:
        security["hmac_key"] = hmac_key
    path.write_text(
        json.dumps(
            {
                "blockchain_settings": {"enabled_chains": []},
                "time_settings": {"time_servers": []},
                "security_settings": security,
            }
        ),
        encoding="utf-8",
    )


@pytest.mark.parametrize("shared_secret", ["same-secret-on-both-sides"])
def test_cli_shared_hmac_secret_round_trip(tmp_path, shared_secret):
    runner = CliRunner()
    issuer_config = tmp_path / "issuer.json"
    verifier_config = tmp_path / "verifier.json"
    _write_hmac_config(issuer_config, str(tmp_path / "issuer_keys"), shared_secret)
    _write_hmac_config(verifier_config, str(tmp_path / "verifier_keys"), shared_secret)

    generate = runner.invoke(
        cli,
        ["--config", str(issuer_config), "generate", "--output", str(tmp_path / "qr"), "--format", "json"],
    )
    assert generate.exit_code == 0, generate.output

    verify = runner.invoke(
        cli,
        [
            "--config", str(verifier_config),
            "verify", "--file", str(tmp_path / "qr.json"), "--json-output",
        ],
    )
    assert verify.exit_code == 0, verify.output
    result = json.loads(verify.output)
    assert result["hmac_verified"] is True
    assert result["trust_mode"] == "local_hmac"
    assert result["valid"] is True


def test_cli_without_shared_hmac_secret_cannot_verify(tmp_path):
    runner = CliRunner()
    issuer_config = tmp_path / "issuer.json"
    verifier_config = tmp_path / "verifier.json"
    _write_hmac_config(issuer_config, str(tmp_path / "issuer_keys"), None)
    _write_hmac_config(verifier_config, str(tmp_path / "verifier_keys"), None)

    generate = runner.invoke(
        cli,
        ["--config", str(issuer_config), "generate", "--output", str(tmp_path / "qr"), "--format", "json"],
    )
    assert generate.exit_code == 0, generate.output

    verify = runner.invoke(
        cli,
        [
            "--config", str(verifier_config),
            "verify", "--file", str(tmp_path / "qr.json"), "--json-output",
        ],
    )
    assert verify.exit_code == 0, verify.output
    result = json.loads(verify.output)
    assert result["hmac_verified"] is False
    assert result["trust_mode"] == "none"
    assert result["valid"] is False
