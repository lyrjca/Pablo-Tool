"""Tests — Sandbox Sanitizer"""
import pytest
from sandbox.sanitizer import sanitize_target, sanitize_command, sanitize_port_range, SanitizationError


class TestSanitizeTarget:
    def test_valid_ip(self):
        assert sanitize_target("192.168.1.10") == "192.168.1.10"

    def test_valid_domain(self):
        assert sanitize_target("example.com") == "example.com"

    def test_injection_attempt(self):
        with pytest.raises(SanitizationError):
            sanitize_target("192.168.1.10; rm -rf /")

    def test_empty_target(self):
        with pytest.raises(SanitizationError):
            sanitize_target("")

    def test_pipe_injection(self):
        with pytest.raises(SanitizationError):
            sanitize_target("192.168.1.1|cat /etc/passwd")


class TestSanitizeCommand:
    def test_valid_nmap(self):
        result = sanitize_command("nmap", ["-sV", "192.168.1.10"])
        assert result == ["nmap", "-sV", "192.168.1.10"]

    def test_disallowed_tool(self):
        with pytest.raises(SanitizationError):
            sanitize_command("rm", ["-rf", "/"])

    def test_shell_chaining(self):
        with pytest.raises(SanitizationError):
            sanitize_command("nmap", ["-sV", "192.168.1.1; rm -rf /"])

    def test_command_substitution(self):
        with pytest.raises(SanitizationError):
            sanitize_command("nmap", ["$(whoami)"])


class TestSanitizePortRange:
    def test_single_port(self):
        assert sanitize_port_range("80") == "80"

    def test_port_range(self):
        assert sanitize_port_range("1-1000") == "1-1000"

    def test_port_list(self):
        assert sanitize_port_range("22,80,443") == "22,80,443"

    def test_invalid_port(self):
        with pytest.raises(SanitizationError):
            sanitize_port_range("99999")

    def test_injection_in_ports(self):
        with pytest.raises(SanitizationError):
            sanitize_port_range("80;ls")
