"""
God-Mode AI Red Team Agent — State Machine
===========================================
Agentin hansı fazada olduğunu idarə edir.
Fazalar arası keçid qaydaları burada müəyyən edilir.
"""

import logging
from typing import Dict, List, Set

from memory.models import AgentPhase

logger = logging.getLogger("redteam.state")

# Hansı fazadan hansı fazaya keçmək olar
VALID_TRANSITIONS: Dict[AgentPhase, List[AgentPhase]] = {
    AgentPhase.RECON: [
        AgentPhase.ENUMERATION,
        AgentPhase.VULN_ANALYSIS,
        AgentPhase.REPORTING,
    ],
    AgentPhase.ENUMERATION: [
        AgentPhase.VULN_ANALYSIS,
        AgentPhase.RECON,        # Geriyə dönüş (yeni subnet kəşfi)
        AgentPhase.REPORTING,
    ],
    AgentPhase.VULN_ANALYSIS: [
        AgentPhase.EXPLOITATION,
        AgentPhase.ENUMERATION,  # Daha dərin enumerasiya lazım
        AgentPhase.REPORTING,
    ],
    AgentPhase.EXPLOITATION: [
        AgentPhase.POST_EXPLOIT,
        AgentPhase.VULN_ANALYSIS,  # Başqa zəiflik sına
        AgentPhase.REPORTING,
    ],
    AgentPhase.POST_EXPLOIT: [
        AgentPhase.LATERAL_MOVEMENT,
        AgentPhase.EXPLOITATION,
        AgentPhase.REPORTING,
    ],
    AgentPhase.LATERAL_MOVEMENT: [
        AgentPhase.RECON,          # Yeni hədəf üçün recon
        AgentPhase.POST_EXPLOIT,
        AgentPhase.REPORTING,
    ],
    AgentPhase.REPORTING: [
        AgentPhase.FINISHED,
    ],
    AgentPhase.FINISHED: [],  # Son faza — heç yerə keçilmir
}


class StateMachine:
    """Agent faza keçidlərini idarə edən sinif."""

    def __init__(self, initial_phase: AgentPhase = AgentPhase.RECON):
        self.current_phase = initial_phase
        self.phase_history: List[AgentPhase] = [initial_phase]
        self.completed_phases: Set[AgentPhase] = set()
        logger.info(f"State Machine başladı: {initial_phase.value}")

    def can_transition(self, target_phase: AgentPhase) -> bool:
        """Bu fazaya keçid etibarlıdırmı?"""
        valid = VALID_TRANSITIONS.get(self.current_phase, [])
        return target_phase in valid

    def transition(self, target_phase: AgentPhase) -> bool:
        """Fazanı dəyiş. Əgər keçid etibarsızdırsa False qaytar."""
        if not self.can_transition(target_phase):
            logger.warning(
                f"Etibarsız keçid: {self.current_phase.value} → {target_phase.value}. "
                f"İcazəli: {[p.value for p in VALID_TRANSITIONS.get(self.current_phase, [])]}"
            )
            return False

        self.completed_phases.add(self.current_phase)
        old = self.current_phase
        self.current_phase = target_phase
        self.phase_history.append(target_phase)
        logger.info(f"Faza keçidi: {old.value} → {target_phase.value}")
        return True

    def force_transition(self, target_phase: AgentPhase) -> None:
        """Məcburi keçid (validation olmadan). AI Reflection tələb etdikdə."""
        self.completed_phases.add(self.current_phase)
        old = self.current_phase
        self.current_phase = target_phase
        self.phase_history.append(target_phase)
        logger.warning(f"Məcburi faza keçidi: {old.value} → {target_phase.value}")

    def is_finished(self) -> bool:
        """Agent bitirdimi?"""
        return self.current_phase == AgentPhase.FINISHED

    def get_progress(self) -> dict:
        """Hazırkı vəziyyət xülasəsi."""
        all_phases = [p for p in AgentPhase if p != AgentPhase.FINISHED]
        return {
            "current": self.current_phase.value,
            "completed": [p.value for p in self.completed_phases],
            "remaining": [p.value for p in all_phases if p not in self.completed_phases and p != self.current_phase],
            "history": [p.value for p in self.phase_history],
        }
