"""Tests — Plugin Registry"""
import pytest
from plugins.registry import PluginRegistry


class TestPluginRegistry:
    def test_load_tools(self):
        reg = PluginRegistry()
        count = reg.load_all()
        assert count >= 5, f"Ən azı 5 alət yüklənməlidir, {count} yükləndi"

    def test_get_tool(self):
        reg = PluginRegistry()
        reg.load_all()
        nmap = reg.get_tool("nmap")
        assert nmap is not None
        assert nmap.tool_name == "nmap"

    def test_unknown_tool(self):
        reg = PluginRegistry()
        reg.load_all()
        assert reg.get_tool("nonexistent") is None

    def test_build_command(self):
        reg = PluginRegistry()
        reg.load_all()
        cmd = reg.build_command("nmap", {"target": "192.168.1.1", "ports": "80,443", "flags": "-sV"})
        assert cmd is not None
        assert "192.168.1.1" in cmd

    def test_prompt_generation(self):
        reg = PluginRegistry()
        reg.load_all()
        prompt = reg.get_tools_for_prompt()
        assert "nmap" in prompt
        assert "nuclei" in prompt
