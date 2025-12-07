# Testing Guide: Intelligent Interruption Handling

This guide explains how to test the intelligent interruption handling feature for the LiveKit Agents assignment.

## ✅ Automated Tests (Already Passing!)

### 1. Unit Tests
```bash
cd /Users/farhanshahid/dev/agents-assignment
uv run python test_interruption_manual.py
```

**Result:** ✅ 15/15 tests passed
- Tests the `is_soft_interruption()` logic
- Validates backchannel detection
- Tests mixed phrase detection

### 2. Simulation Tests
```bash
cd /Users/farhanshahid/dev/agents-assignment
uv run python demo_simulation.py
```

**Result:** ✅ 6/6 scenarios passed
- Simulates agent speaking/listening states
- Demonstrates decision flow
- Shows expected behaviors

---

## 🎤 Voice Testing (For Demo Video)

### Prerequisites

You need API keys from these services (all have free tiers):

1. **LiveKit Cloud** - https://cloud.livekit.io
   - Free: 10k minutes/month
   - Get: URL, API_KEY, API_SECRET

2. **Deepgram** - https://console.deepgram.com/signup
   - Free: $200 credits
   - Get: API_KEY

3. **OpenAI** - https://platform.openai.com/api-keys
   - Requires payment method
   - GPT-4o-mini is very cheap (~$0.50 for hours of testing)
   - Get: API_KEY

4. **Cartesia** - https://play.cartesia.ai
   - Free tier available
   - Get: API_KEY

### Setup

1. Create environment file:
```bash
cd /Users/farhanshahid/dev/agents-assignment/examples

cat > .env << 'EOF'
# Speech-to-Text
DEEPGRAM_API_KEY=your_deepgram_key_here

# LLM Brain
OPENAI_API_KEY=your_openai_key_here

# Text-to-Speech
CARTESIA_API_KEY=your_cartesia_key_here

# LiveKit Infrastructure
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

# Enable debug logging to see interruption handling
LOG_LEVEL=DEBUG
EOF
```

2. Replace placeholder values with your actual API keys

### Run the Agent

```bash
cd /Users/farhanshahid/dev/agents-assignment/examples/voice_agents

# Run in development mode (auto-opens browser)
uv run python basic_agent.py dev
```

### Test Scenarios

#### ✅ Scenario 1: Backchannel While Speaking (CRITICAL)
**Setup:**
- Ask agent: "Tell me about the weather forecast for the entire week in detail"
- Agent starts giving long response

**Action:**
- While agent is speaking, say: "yeah", "ok", "mmhmm", "uh-huh"

**Expected:**
- ✅ Agent continues speaking WITHOUT any pause or hiccup
- ✅ Terminal shows: `DEBUG:ignoring soft interruption while agent speaking:user_input=yeah`

**Fail Condition:**
- ❌ Agent pauses or stops
- ❌ Agent stutters or restarts sentence

---

#### ✅ Scenario 2: Backchannel When Silent
**Setup:**
- Agent asks: "Would you like to know more?"
- Agent stops and waits for response

**Action:**
- Say: "yeah" or "ok"

**Expected:**
- ✅ Agent processes it as valid input
- ✅ Agent responds: "Great! Let me tell you more..."

---

#### ✅ Scenario 3: Real Interruption
**Setup:**
- Agent is speaking

**Action:**
- Say: "wait" or "stop" or "no"

**Expected:**
- ✅ Agent stops immediately
- ✅ Agent listens to your next input

---

#### ✅ Scenario 4: Mixed Phrase
**Setup:**
- Agent is speaking

**Action:**
- Say: "yeah wait a second" or "ok but stop"

**Expected:**
- ✅ Agent stops immediately (detects command despite backchannel prefix)

---

### Recording Demo Video

**On macOS:**
1. Press `Cmd + Shift + 5` to open screen recording
2. Select "Record Selected Portion"
3. In Options → Microphone: Select your microphone
4. Position to show:
   - Terminal window with DEBUG logs visible
   - Browser with agent interface
5. Click Record
6. Test all 4 scenarios above
7. Point out log messages showing interruption handling

**What to highlight in video:**
- Terminal logs showing `ignoring soft interruption while agent speaking`
- Agent continues speaking smoothly over "yeah/ok"
- Agent stops immediately on "wait/stop"
- Clean, natural conversation flow

---

## 🎯 Test Results Summary

### Unit Tests ✅
- ✅ Simple backchannel detection
- ✅ Case-insensitive matching
- ✅ Hyphen normalization (uh-huh)
- ✅ Repeated backchannels (yeah yeah)
- ✅ Real interruptions detected
- ✅ Mixed phrases handled correctly

### Logic Tests ✅
- ✅ State-aware filtering
- ✅ Transcript clearing
- ✅ VAD deferral mechanism
- ✅ Semantic interruption detection

### Voice Tests (To Do)
- ⏳ Live voice interaction
- ⏳ Demo video recording
- ⏳ Real-world latency testing

---

## 📋 Submission Checklist

- [x] Core logic implemented
- [x] Unit tests passing (15/15)
- [x] Simulation tests passing (6/6)
- [x] README.md updated with feature documentation
- [x] Code follows existing patterns
- [ ] Demo video recorded showing all 4 scenarios
- [ ] .env file created (not committed!)
- [ ] Tested with real voice
- [ ] All changes committed to `feature/interrupt-handler-codex` branch
- [ ] Pull request ready to submit

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
# Make sure you're using uv
cd /Users/farhanshahid/dev/agents-assignment
uv sync
```

### Agent not starting
- Check all API keys are set in `.env`
- Verify LiveKit URL starts with `wss://`
- Check LOG_LEVEL is set to DEBUG

### No audio in/out
- Allow browser microphone access
- Check system audio settings
- Try different browser (Chrome recommended)

### Agent not ignoring "yeah"
- Check terminal logs for `ignoring soft interruption`
- Verify agent is actually speaking when you say "yeah"
- Try saying "yeah" more clearly

---

## 📚 Key Implementation Files

- `livekit-agents/livekit/agents/voice/agent_activity.py` - Core logic
- `livekit-agents/livekit/agents/voice/agent_session.py` - Configuration
- `tests/test_soft_interruptions.py` - Unit tests
- `test_interruption_manual.py` - Manual testing script
- `demo_simulation.py` - Simulation demo

---

## 🎉 Success Criteria

Your implementation is **ready for submission** when:

1. ✅ All automated tests pass
2. ✅ Agent continues speaking smoothly over backchannels
3. ✅ Agent responds to backchannels when silent
4. ✅ Agent stops immediately on real interruptions
5. ✅ Demo video clearly shows all scenarios working
6. ✅ README documentation is clear
7. ✅ Code is clean and follows existing patterns

---

**Good luck! Your implementation is looking solid! 🚀**
