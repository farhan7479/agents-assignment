#!/usr/bin/env python3
"""
Manual test script to verify soft interruption logic without needing full voice setup.
This tests the core logic functions directly.
"""

import sys
import os

# Add the livekit-agents to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'livekit-agents'))

from livekit.agents.voice.agent_activity import is_soft_interruption


def test_soft_interruption_logic():
    """Test the soft interruption detection logic"""
    
    # Default ignore list (same as in agent_session.py)
    ignore_list = (
        "yeah", "ok", "okay", "hmm", "right", 
        "uh huh", "uh-huh", "uhuh", "mhm", "mmhmm", "mm hmm"
    )
    
    print("=" * 60)
    print("TESTING SOFT INTERRUPTION DETECTION LOGIC")
    print("=" * 60)
    print()
    
    # Test cases
    test_cases = [
        # (input_text, should_be_soft_interruption, scenario_name)
        ("yeah", True, "Simple backchannel: 'yeah'"),
        ("ok", True, "Simple backchannel: 'ok'"),
        ("Uh-huh", True, "Backchannel with capitalization/hyphen"),
        ("mmhmm", True, "Backchannel: 'mmhmm'"),
        ("yeah yeah", True, "Repeated backchannel"),
        ("ok ok ok", True, "Multiple backchannels"),
        
        ("wait", False, "Real interruption: 'wait'"),
        ("stop", False, "Real interruption: 'stop'"),
        ("no", False, "Real interruption: 'no'"),
        
        ("yeah wait a second", False, "Mixed phrase with command"),
        ("ok but wait", False, "Backchannel + interruption"),
        ("hmm actually no", False, "Backchannel + disagreement"),
        
        ("start", False, "Normal input when silent"),
        ("hello", False, "Greeting when silent"),
        ("what about", False, "Question phrase"),
    ]
    
    passed = 0
    failed = 0
    
    for input_text, expected_result, scenario in test_cases:
        result = is_soft_interruption(input_text, ignore_list)
        status = "✅ PASS" if result == expected_result else "❌ FAIL"
        
        if result == expected_result:
            passed += 1
        else:
            failed += 1
        
        print(f"{status} | {scenario}")
        print(f"       Input: '{input_text}' → Result: {result} (Expected: {expected_result})")
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("=" * 60)
    
    if failed > 0:
        print("\n⚠️  Some tests failed! Check the implementation.")
        return False
    else:
        print("\n✅ All tests passed! Your logic is working correctly.")
        return True


if __name__ == "__main__":
    success = test_soft_interruption_logic()
    sys.exit(0 if success else 1)
