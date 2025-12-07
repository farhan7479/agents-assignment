#!/usr/bin/env python3
"""
Simulation script to demonstrate how the interruption handling works.
This simulates the flow without needing actual voice input.
"""

import sys
import os
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'livekit-agents'))

from livekit.agents.voice.agent_activity import is_soft_interruption


class AgentSimulator:
    def __init__(self):
        self.agent_speaking = False
        self.ignore_list = (
            "yeah", "ok", "okay", "hmm", "right", 
            "uh huh", "uh-huh", "mhm", "mmhmm"
        )
    
    def simulate_scenario(self, scenario_name, agent_state, user_input, expected_behavior):
        """Simulate a test scenario"""
        print(f"\n{'='*60}")
        print(f"SCENARIO: {scenario_name}")
        print(f"{'='*60}")
        print(f"Agent State: {'🗣️  SPEAKING' if agent_state == 'speaking' else '👂 LISTENING'}")
        print(f"User Says: '{user_input}'")
        print(f"-" * 60)
        
        self.agent_speaking = (agent_state == "speaking")
        
        # Simulate the decision flow
        time.sleep(0.5)  # Dramatic pause
        
        if self.agent_speaking:
            # Check if it's a soft interruption
            is_soft = is_soft_interruption(user_input, self.ignore_list)
            
            if is_soft:
                print("✅ Decision: IGNORE (soft backchannel)")
                print("   → Clearing transcript from buffer")
                print("   → Agent continues speaking smoothly")
                actual_behavior = "agent_continues"
            else:
                print("⚠️  Decision: INTERRUPT (real command detected)")
                print("   → Stopping agent playback")
                print("   → Processing user input")
                actual_behavior = "agent_stops"
        else:
            print("📝 Decision: PROCESS (agent is listening)")
            print("   → Treating as valid user input")
            print("   → Agent will respond")
            actual_behavior = "agent_responds"
        
        # Check if behavior matches expectation
        if actual_behavior == expected_behavior:
            print(f"\n✅ PASS: Behavior matches expectation ({expected_behavior})")
        else:
            print(f"\n❌ FAIL: Expected {expected_behavior}, got {actual_behavior}")
        
        return actual_behavior == expected_behavior


def main():
    print("\n" + "="*60)
    print("INTELLIGENT INTERRUPTION HANDLING - SIMULATION")
    print("="*60)
    
    simulator = AgentSimulator()
    
    scenarios = [
        (
            "Backchannel While Speaking",
            "speaking",
            "yeah",
            "agent_continues"
        ),
        (
            "Multiple Backchannels While Speaking",
            "speaking",
            "ok ok yeah",
            "agent_continues"
        ),
        (
            "Backchannel When Silent",
            "listening",
            "yeah",
            "agent_responds"
        ),
        (
            "Real Interruption While Speaking",
            "speaking",
            "wait",
            "agent_stops"
        ),
        (
            "Stop Command While Speaking",
            "speaking",
            "stop",
            "agent_stops"
        ),
        (
            "Mixed Phrase (Backchannel + Command)",
            "speaking",
            "yeah wait a second",
            "agent_stops"
        ),
    ]
    
    results = []
    for scenario in scenarios:
        result = simulator.simulate_scenario(*scenario)
        results.append(result)
        time.sleep(1)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    passed = sum(results)
    total = len(results)
    print(f"Tests Passed: {passed}/{total}")
    
    if passed == total:
        print("\n✅ All scenarios passed! The implementation works correctly.")
        print("\nKey Features Demonstrated:")
        print("  • Ignores backchannels while agent is speaking")
        print("  • Processes backchannels when agent is listening")
        print("  • Detects real interruptions immediately")
        print("  • Handles mixed phrases with commands")
    else:
        print(f"\n⚠️  {total - passed} scenario(s) failed. Check implementation.")
    
    print("="*60 + "\n")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
