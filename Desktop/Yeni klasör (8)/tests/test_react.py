"""Tests — ReAct Engine (Mock Groq)"""
import pytest
from core.state_machine import StateMachine
from memory.models import AgentPhase


class TestStateMachine:
    def test_initial_phase(self):
        sm = StateMachine()
        assert sm.current_phase == AgentPhase.RECON

    def test_valid_transition(self):
        sm = StateMachine()
        assert sm.transition(AgentPhase.ENUMERATION) is True
        assert sm.current_phase == AgentPhase.ENUMERATION

    def test_invalid_transition(self):
        sm = StateMachine()
        # RECON → LATERAL_MOVEMENT birbaşa keçid olmamalıdır
        assert sm.transition(AgentPhase.LATERAL_MOVEMENT) is False
        assert sm.current_phase == AgentPhase.RECON  # Dəyişmədi

    def test_force_transition(self):
        sm = StateMachine()
        sm.force_transition(AgentPhase.REPORTING)
        assert sm.current_phase == AgentPhase.REPORTING

    def test_is_finished(self):
        sm = StateMachine()
        sm.force_transition(AgentPhase.REPORTING)
        sm.transition(AgentPhase.FINISHED)
        assert sm.is_finished() is True

    def test_phase_history(self):
        sm = StateMachine()
        sm.transition(AgentPhase.ENUMERATION)
        sm.transition(AgentPhase.VULN_ANALYSIS)
        progress = sm.get_progress()
        assert len(progress["history"]) == 3
        assert "recon" in progress["completed"]
