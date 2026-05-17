"""
God-Mode AI Red Team Agent — Plugin Registry
=============================================
JSON fayllarından alət sxemalarını yükləyir və AI-yə
hansı alətlərin mövcud olduğunu bildirir.
Yeni alət əlavə etmək üçün: plugins/tools/ qovluğuna JSON faylı at.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

from memory.models import ToolSchema, ToolInputParam

logger = logging.getLogger("redteam.plugins")

TOOLS_DIR = Path(__file__).parent / "tools"


class PluginRegistry:
    """Dinamik alət sxema registry-si."""

    def __init__(self, tools_dir: Path = TOOLS_DIR):
        self.tools_dir = tools_dir
        self._tools: Dict[str, ToolSchema] = {}

    def load_all(self) -> int:
        """Bütün JSON alət sxemalarını yüklə. Qaytarır: yüklənən alət sayı."""
        self._tools.clear()
        if not self.tools_dir.exists():
            logger.warning(f"Alətlər qovluğu tapılmadı: {self.tools_dir}")
            return 0

        count = 0
        for fp in sorted(self.tools_dir.glob("*.json")):
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # input_schema-nı ToolInputParam-a çevir
                if "input_schema" in data:
                    data["input_schema"] = {
                        k: ToolInputParam(**v) if isinstance(v, dict) else v
                        for k, v in data["input_schema"].items()
                    }
                tool = ToolSchema(**data)
                self._tools[tool.tool_name] = tool
                count += 1
                logger.debug(f"Alət yükləndi: {tool.tool_name}")
            except Exception as e:
                logger.warning(f"Alət yüklənə bilmədi ({fp.name}): {e}")

        logger.info(f"{count} alət yükləndi")
        return count

    def get_tool(self, name: str) -> Optional[ToolSchema]:
        """Alət sxemasını adına görə al."""
        return self._tools.get(name)

    def list_tools(self) -> List[ToolSchema]:
        """Bütün mövcud alətləri siyahıla."""
        return list(self._tools.values())

    def get_tools_for_prompt(self) -> str:
        """AI prompt-una daxil ediləcək alət təsvirləri."""
        lines = []
        for tool in self._tools.values():
            params = ", ".join(
                f"{k} ({'required' if v.required else 'optional'})"
                for k, v in tool.input_schema.items()
            )
            lines.append(
                f"- **{tool.tool_name}**: {tool.description}\n"
                f"  Parameters: {params or 'none'}\n"
                f"  Use when: {tool.applicable_when}\n"
                f"  MITRE: {tool.mitre_technique or 'N/A'}"
            )
        return "\n".join(lines)

    def build_command(self, tool_name: str, params: dict) -> Optional[list]:
        """
        Alət sxemasından Docker əmrini qur.
        Template-dəki {param_name} placeholders-ları params dict-dən doldurulur.
        """
        tool = self.get_tool(tool_name)
        if not tool:
            return None

        cmd_template = tool.docker_command

        # Parametrləri template-ə yerləşdir
        for key, value in params.items():
            cmd_template = cmd_template.replace(f"{{{key}}}", str(value))

        # Doldurulmamış placeholder yoxla
        import re
        unfilled = re.findall(r"\{(\w+)\}", cmd_template)
        if unfilled:
            # Required parametrləri yoxla
            for param_name in unfilled:
                if param_name in tool.input_schema and tool.input_schema[param_name].required:
                    logger.error(f"Məcburi parametr verilməyib: {param_name}")
                    return None
                # Optional olanları default ilə doldur
                default = tool.input_schema.get(param_name, ToolInputParam()).default
                if default:
                    cmd_template = cmd_template.replace(f"{{{param_name}}}", default)
                else:
                    cmd_template = cmd_template.replace(f"{{{param_name}}}", "")

        # Shell tokenize et (təhlükəsiz split)
        return cmd_template.strip().split()
