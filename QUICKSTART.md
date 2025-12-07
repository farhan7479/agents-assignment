# Quick Start - Running the Voice Agent

## Prerequisites

1. Python 3.13+ installed
2. API keys for:
   - Deepgram (STT)
   - OpenAI (LLM)
   - Cartesia or ElevenLabs (TTS)
   - LiveKit Cloud account

## Setup

### 1. Clone and Install

```bash
cd agents-assignment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ./livekit-agents
pip install -e ./livekit-plugins/livekit-plugins-deepgram
pip install -e ./livekit-plugins/livekit-plugins-openai
pip install -e ./livekit-plugins/livekit-plugins-cartesia
pip install -e ./livekit-plugins/livekit-plugins-silero
```

### 2. Configure Environment Variables

Create `examples/.env`:

```bash
# LiveKit Cloud
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_api_key
LIVEKIT_API_SECRET=your_api_secret

# AI Services
DEEPGRAM_API_KEY=your_deepgram_key
OPENAI_API_KEY=your_openai_key
CARTESIA_API_KEY=your_cartesia_key

# Optional: Customize soft interruption ignore list
LIVEKIT_INTERRUPTION_IGNORE=yeah,ok,okay,hmm,right,uh huh
```

### 3. Run the Agent

```bash
cd examples
python3 voice_agents/basic_agent.py dev
```

## Testing the Feature

### Test Soft Interruptions (Should be Ignored)

1. Start the agent and let it speak
2. While agent is talking, say: **"yeah"**, **"okay"**, or **"hmm"**
3. ✅ Agent should continue speaking smoothly without pausing
4. ✅ Check logs for: `ignoring soft interruption while agent speaking`

### Test Hard Interruptions (Should Stop Agent)

1. While agent is talking, say: **"wait"**, **"stop"**, or **"hold on"**
2. ✅ Agent should stop immediately
3. ✅ Agent should process your command

### Test Backchannels When Agent Silent

1. Wait for agent to finish speaking
2. Say: **"yeah"**
3. ✅ Agent should respond (treating "yeah" as valid input)

### Test Mixed Phrases

1. While agent is talking, say: **"yeah wait a second"**
2. ✅ Agent should stop (because "wait" is detected)

## Debug Mode

To see detailed logs:

```bash
LOG_LEVEL=DEBUG python3 voice_agents/basic_agent.py dev
```

Look for these log messages:
- `deferring VAD interruption to check for soft backchannel`
- `ignoring soft interruption while agent speaking`
- `transcript cleared by soft interruption handler, skipping buffer add`
- `real interruption detected, triggering deferred interrupt`

## Using LiveKit Playground

1. Run agent: `python3 voice_agents/basic_agent.py dev`
2. Open: https://agents-playground.livekit.io/
3. Enter your LiveKit URL and connect
4. Test with voice as described above

## Customizing Ignore List

### In Code:

```python
from livekit.agents import AgentSession

session = AgentSession(
    interruption_ignore_list=["yeah", "ok", "sure", "gotcha"]
)
```

### Via Environment:

```bash
export LIVEKIT_INTERRUPTION_IGNORE="yeah,ok,sure,gotcha,right,mhm"
```

## Troubleshooting

### Agent Still Pauses on "yeah"

- Check if `LIVEKIT_INTERRUPTION_IGNORE` is set correctly
- Verify logs show `deferring VAD interruption` message
- Make sure you're running the updated code (not main branch)

### Agent Not Stopping on "wait"

- This should work by default
- Check if your STT is transcribing correctly
- Verify `real interruption detected` appears in logs

### Dependencies Missing

```bash
# Install all required plugins
pip install livekit-agents[openai,silero,deepgram,cartesia]
```

## Running Tests

```bash
# Unit tests
pytest tests/test_soft_interruptions.py -v

# Check implementation
pytest tests/ -v
```

## Project Structure

```
agents-assignment/
├── livekit-agents/              # Core agents framework
│   └── livekit/agents/voice/
│       ├── agent_activity.py    # Detection & VAD deferral
│       ├── agent_session.py     # Configuration
│       └── audio_recognition.py # Buffer protection
├── examples/
│   └── voice_agents/
│       └── basic_agent.py       # Example agent to test
└── tests/
    └── test_soft_interruptions.py  # Unit tests
```

## Next Steps

- Read [SOLUTION.md](./SOLUTION.md) for technical details
- Customize the ignore list for your use case
- Integrate into your production agent
- Test with real users to refine the word list
