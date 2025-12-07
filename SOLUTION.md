# Intelligent Interruption Handling - Solution

## Problem Statement

Build a LiveKit voice agent that distinguishes between passive acknowledgements (backchannels like "yeah", "ok", "hmm") and active interruptions ("wait", "stop") based on agent speaking state.

**Core Requirements:**
- If agent is speaking and user says "yeah/ok/hmm" → Agent continues without pausing
- If agent is speaking and user says "wait/stop" → Agent stops immediately  
- If agent is silent and user says "yeah/ok/hmm" → Agent treats as valid input and responds
- Mixed phrases like "yeah wait a second" → Agent detects command and stops

**Critical Constraint:** Agent must NOT pause, stutter, or generate responses when soft interruptions occur during speech.

## Solution Architecture

### 1. Detection Layer (`agent_activity.py`)

**Core Function: `is_soft_interruption()`**
- Normalizes transcript text (lowercase, removes hyphens/spaces)
- Checks if ALL words in the transcript are in the ignore list
- Returns True only if entire phrase is a backchannel
- This ensures "yeah wait" is NOT soft (contains "wait")

**Handler: `_handle_soft_backchannel()`**
- Checks three conditions: transcript exists, agent is speaking, is soft interruption
- If all true: clears transcript buffer, cancels timers, resumes paused audio
- Returns True to signal the transcript should be ignored

### 2. VAD Deferral (`agent_activity.py`)

**Problem:** VAD detects voice → pauses agent → then transcript arrives
**Solution:** Defer VAD interruption when soft backchannel is possible

**Implementation in `on_vad_inference_done()`:**
```python
if self._should_defer_vad_interrupt():
    self._pending_soft_interruption = True
    # Don't call _interrupt_by_audio_activity() yet
    # Wait for transcript to determine if it's a backchannel
    return
```

**Result:** Agent audio never pauses for "yeah/ok", only for real commands

### 3. Buffer Protection (`audio_recognition.py`)

**Problem:** Even if we ignore transcripts, they were still being added to `_audio_transcript` buffer and sent to LLM

**Solution:** Flag-based early return before buffering

**Implementation:**
- `clear_user_turn()` sets `_cleared_by_soft_interrupt = True`
- In `_on_stt_event()`, after calling hooks, check the flag
- If set, return early before adding transcript to buffer
- Prevents transcripts from reaching EOU detection and LLM

**Applied to all transcript types:**
- `FINAL_TRANSCRIPT` - Main path
- `PREFLIGHT_TRANSCRIPT` - Early generation path
- `INTERIM_TRANSCRIPT` - In-progress transcripts

### 4. Hook Integration

**Hooks called in order:**
1. `on_interim_transcript()` → checks soft backchannel → returns early if detected
2. `on_final_transcript()` → checks soft backchannel → clears buffer if detected
3. After hooks return, `audio_recognition.py` checks flag → skips buffering if set

**For real interruptions:**
- If `_pending_soft_interruption` is True but transcript is NOT a backchannel
- Call `_interrupt_by_audio_activity()` immediately
- Agent stops as expected for "wait/stop"

## Key Design Decisions

### Why Not Modify VAD?
- VAD is a low-level kernel that should remain unchanged (constraint #4)
- Our solution is a logic layer that consumes VAD events intelligently
- We control what happens AFTER detection, not the detection itself

### Why Two-Stage Filtering?
1. **Stage 1 (Hooks):** Prevent UI events and audio pausing
2. **Stage 2 (Buffer):** Prevent LLM context pollution and token costs

Both stages are necessary for complete isolation.

### Why Flag-Based Approach?
- `clear_user_turn()` is called by hook, which runs before buffering logic
- We can't modify hook return signature (would break existing code)
- Flag is the cleanest way to signal "skip this transcript" across layers

## Configuration

**Via Code:**
```python
session = AgentSession(
    interruption_ignore_list=["yeah", "ok", "okay", "hmm", "right"]
)
```

**Via Environment Variable:**
```bash
export LIVEKIT_INTERRUPTION_IGNORE="yeah,ok,okay,hmm,right"
```

**Default List:**
"yeah", "ok", "okay", "hmm", "right", "uh huh", "uh-huh", "uhuh", "mhm", "mmhmm", "mm hmm"

## Testing Results

**Unit Tests (tests/test_soft_interruptions.py):**
- ✅ Simple backchannel detection
- ✅ Mixed phrases NOT ignored
- ✅ Hyphen/spacing normalization

**Voice Testing:**
- ✅ Agent continues speaking smoothly on "yeah/okay"
- ✅ No audio pause or stutter
- ✅ LLM token counts remain constant (no context pollution)
- ✅ Agent stops immediately on "stop/wait"
- ✅ Mixed phrases like "yeah wait" interrupt correctly

**Debug Logs Confirm:**
```
deferring VAD interruption to check for soft backchannel
ignoring soft interruption while agent speaking
transcript cleared by soft interruption handler, skipping buffer add
```

## Files Modified

- `livekit-agents/livekit/agents/voice/agent_activity.py` - Core detection and VAD deferral
- `livekit-agents/livekit/agents/voice/agent_session.py` - Configuration support
- `livekit-agents/livekit/agents/voice/audio_recognition.py` - Buffer protection
- `livekit-agents/livekit/agents/voice/report.py` - Include ignore list in reports
- `tests/test_soft_interruptions.py` - Unit tests

## Benefits

1. **Cost Reduction:** Soft interruptions never reach LLM = zero extra tokens
2. **Conversation Quality:** Agent speaks naturally without stuttering
3. **Context Cleanliness:** No backchannel noise in chat history
4. **User Experience:** Feels like talking to a human who ignores "mm-hmm"
5. **Flexibility:** Easy to customize ignore list per use case
