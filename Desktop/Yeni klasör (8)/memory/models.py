"""
God-Mode AI Red Team Agent — Pydantic Data Modelləri
====================================================
Bütün data strukturları burada mərkəzləşdirilir.
Groq API cavabları, DB yazma/oxuma, hesabat — hamısı bu modellərdən istifadə edir.
"""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, model_validator


# ============================================
# 1. ENUM TİPLƏRİ
# ============================================

class AgentPhase(str, enum.Enum):
    """Agentin hansı mərhələdə olduğunu göstərir (State Machine)."""
    RECON = "recon"
    ENUMERATION = "enumeration"
    VULN_ANALYSIS = "vuln_analysis"
    EXPLOITATION = "exploitation"
    POST_EXPLOIT = "post_exploit"
    LATERAL_MOVEMENT = "lateral_movement"
    REPORTING = "reporting"
    FINISHED = "finished"


class Severity(str, enum.Enum):
    """CVSS əsaslı ciddilik səviyyəsi."""
    CRITICAL = "critical"   # 9.0-10.0
    HIGH = "high"           # 7.0-8.9
    MEDIUM = "medium"       # 4.0-6.9
    LOW = "low"             # 0.1-3.9
    INFO = "info"           # 0.0


class AggressionProfile(str, enum.Enum):
    """Skan aqressivlik profili."""
    STEALTH = "stealth"
    NORMAL = "normal"
    AGGRESSIVE = "aggressive"


# ============================================
# 2. GROQ API MODELLƏRİ (AI Cavab Strukturu)
# ============================================

class ActionCommand(BaseModel):
    """AI-nin icra etmək istədiyi hərəkət."""
    tool: str = Field(
        ...,
        description="İstifadə ediləcək alətin adı (məs: 'nmap', 'nuclei', 'curl', 'hydra', 'finish')"
    )
    target: str = Field(
        ...,
        description="Hədəf IP, domain və ya URL"
    )
    arguments: Dict[str, Any] = Field(
        default_factory=dict,
        description="Alət üçün əlavə parametrlər (məs: {'ports': '80,443', 'flags': '-sV'})"
    )


class AgentThought(BaseModel):
    """AI-nin bir addımdakı tam düşüncə prosesi (ReAct + Reflection)."""
    thought: str = Field(
        ...,
        description="Hazırkı vəziyyətin analizi — nə bildiyim və nə etməliyəm"
    )
    reasoning: str = Field(
        ...,
        description="Bu hərəkəti niyə seçirəm — məntiqi əsaslandırma"
    )
    action: ActionCommand = Field(
        ...,
        description="İcra ediləcək konkret hərəkət"
    )
    phase: AgentPhase = Field(
        ...,
        description="Hazırda hansı Red Team fazasındayam"
    )
    confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Bu hərəkətin uğurlu olacağına inam səviyyəsi (0.0-1.0)"
    )


class ReflectionResult(BaseModel):
    """AI-nin bir hərəkətin nəticəsini qiymətləndirməsi."""
    was_successful: bool = Field(
        ...,
        description="Hərəkət gözlənilən nəticəni verdimi?"
    )
    key_findings: List[str] = Field(
        default_factory=list,
        description="Bu addımdan əldə edilən əsas tapıntılar"
    )
    next_phase: AgentPhase = Field(
        ...,
        description="Növbəti keçid edilməli faza"
    )
    should_pivot: bool = Field(
        default=False,
        description="Strategiyanı dəyişmək lazımdırmı?"
    )
    pivot_reason: Optional[str] = Field(
        default=None,
        description="Strategiya dəyişikliyinin səbəbi"
    )


# ============================================
# 3. VERİLƏNLƏR BAZASI MODELLƏRİ
# ============================================

class TargetModel(BaseModel):
    """Hədəf maşın/host modeli."""
    id: Optional[int] = None
    ip: str
    hostname: Optional[str] = None
    os_guess: Optional[str] = None
    status: str = "new"  # new, scanning, compromised, done
    created_at: Optional[datetime] = None


class ServiceModel(BaseModel):
    """Tapılan port/servis modeli."""
    id: Optional[int] = None
    target_id: int
    port: int
    protocol: str = "tcp"
    service_name: Optional[str] = None
    version: Optional[str] = None
    banner: Optional[str] = None
    scanned_at: Optional[datetime] = None


class VulnerabilityModel(BaseModel):
    """Tapılan zəiflik modeli."""
    id: Optional[int] = None
    service_id: int
    title: str
    cvss_score: float = Field(ge=0.0, le=10.0)
    severity: Severity = Severity.INFO
    cve_id: Optional[str] = None
    mitre_tactic: Optional[str] = None
    mitre_technique: Optional[str] = None
    proof_of_concept: Optional[str] = None
    false_positive: bool = False
    verified: bool = False
    raw_output: Optional[str] = None
    evidence_hash: Optional[str] = None
    remediation: Optional[str] = None
    discovered_at: Optional[datetime] = None

    @model_validator(mode="before")
    @classmethod
    def coerce_db_values(cls, values):
        """DB-dən oxunan dəyərləri düzgün tiplərə çevir."""
        if isinstance(values, dict):
            # severity: string → Severity enum
            sev = values.get("severity")
            if isinstance(sev, str) and sev not in Severity.__members__:
                try:
                    values["severity"] = Severity(sev)
                except ValueError:
                    values["severity"] = Severity.INFO
            # false_positive / verified: int → bool
            for field in ("false_positive", "verified"):
                val = values.get(field)
                if isinstance(val, int):
                    values[field] = bool(val)
        return values


class CredentialModel(BaseModel):
    """Tapılan credential (istifadəçi adı/parol) modeli."""
    id: Optional[int] = None
    target_id: int
    service: str
    username: str
    password: str
    source: str  # "hydra_bruteforce", "config_leak", "default_creds"
    reused_on: Optional[str] = None
    discovered_at: Optional[datetime] = None


class AgentStepModel(BaseModel):
    """Agentin bir addımının tam qeydi (Audit Trail)."""
    id: Optional[int] = None
    step_number: int
    phase: str
    thought: str
    action_tool: str
    action_args: str  # JSON string
    observation: Optional[str] = None
    reflection: Optional[str] = None
    timestamp: Optional[datetime] = None


# ============================================
# 4. ALƏT (TOOL) MODELLƏRİ
# ============================================

class ToolInputParam(BaseModel):
    """Alətin giriş parametri sxemi."""
    type: str = "string"
    required: bool = True
    default: Optional[str] = None
    description: Optional[str] = None


class ToolSchema(BaseModel):
    """Plugin alət sxemi (JSON faylından yüklənir)."""
    tool_name: str
    description: str
    docker_command: str
    input_schema: Dict[str, ToolInputParam] = Field(default_factory=dict)
    output_parser: str = "raw"  # raw, line_by_line, json, xml
    applicable_when: str = ""   # AI-yə nə vaxt istifadə edəcəyini izah edir
    mitre_technique: Optional[str] = None
    timeout: int = 300  # saniyə


# ============================================
# 5. DASHBOARD / WEBSOCKET MODELLƏRİ
# ============================================

class DashboardEvent(BaseModel):
    """Real-time dashboard üçün WebSocket hadisəsi."""
    event_type: str  # "step", "finding", "phase_change", "error", "complete"
    timestamp: datetime = Field(default_factory=datetime.now)
    data: Dict[str, Any] = Field(default_factory=dict)


# ============================================
# 6. HESABAT MODELLƏRİ
# ============================================

class VulnerabilityReport(BaseModel):
    """Bir zəifliyin tam hesabat strukturu."""
    title: str
    severity: Severity
    cvss_score: float
    cve_id: Optional[str] = None
    affected_host: str
    affected_port: int
    affected_service: str
    mitre_tactic: Optional[str] = None
    mitre_technique: Optional[str] = None
    detection_method: str
    proof_of_concept: str
    raw_evidence: Optional[str] = None
    evidence_hash: Optional[str] = None
    false_positive_analysis: str
    remediation: str


class FullReport(BaseModel):
    """Tam skan hesabatı."""
    report_id: str
    target: str
    scan_start: datetime
    scan_end: datetime
    total_steps: int
    aggression_profile: AggressionProfile
    executive_summary: str
    vulnerabilities: List[VulnerabilityReport] = []
    credentials_found: int = 0
    attack_narrative: str = ""
    mitre_techniques_used: List[str] = []
