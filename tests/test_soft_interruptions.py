from livekit.agents.voice.agent_activity import is_soft_interruption


def test_simple_backchannel_detection() -> None:
    ignores = ("yeah", "ok", "hmm", "uh huh")

    assert is_soft_interruption("yeah", ignores)
    assert is_soft_interruption("Uh-huh", ignores)
    assert is_soft_interruption("ok ok", ignores)


def test_mixed_phrases_are_not_ignored() -> None:
    ignores = ("yeah", "ok", "hmm", "uh huh")

    assert not is_soft_interruption("yeah wait a second", ignores)
    assert not is_soft_interruption("no stop", ignores)
    assert not is_soft_interruption("start please", ignores)


def test_hyphens_and_spacing_are_normalized() -> None:
    ignores = ("uh huh", "mm hmm")

    assert is_soft_interruption("uh-huh", ignores)
    assert is_soft_interruption("mm-hmm", ignores)
