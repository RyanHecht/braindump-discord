# Architecture Documentation

## System Overview

The brain-dump Discord bot is designed to facilitate continuous voice transcription in Discord voice channels with GitHub integration for jargon management and transcript storage.

## Component Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      Discord Platform                        │
│  ┌────────────────┐           ┌────────────────┐           │
│  │  Voice Channel │◄──────────┤  Bot Instance  │           │
│  │   (Audio I/O)  │           │   (Commands)   │           │
│  └────────────────┘           └────────────────┘           │
└──────────────────────────────────────────────────────────────┘
          │                              │
          │ Audio Stream                 │ Control
          │                              │
┌─────────▼──────────────────────────────▼─────────────────────┐
│                    Bot Application Layer                      │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              bot.py (Main Application)                  │ │
│  │  - Event handlers                                       │ │
│  │  - Command processing                                   │ │
│  │  - Orchestration                                        │ │
│  └─────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────┘
          │                              │
          │                              │
┌─────────▼──────────┐       ┌──────────▼──────────┐
│  audio_recorder.py │       │    config.py        │
│  - AudioSink       │       │  - Configuration    │
│  - AudioRecorder   │       │  - Validation       │
│  - PCM conversion  │       │  - Environment vars │
└─────────┬──────────┘       └─────────────────────┘
          │
          │ Audio Data
          │
┌─────────▼──────────────────────────────────────┐
│           transcriber.py                       │
│  ┌──────────────────────────────────────────┐ │
│  │     Transcriber (Local Whisper)          │ │
│  │  - faster-whisper model                  │ │
│  │  - Jargon-aware prompting               │ │
│  │  - Voice activity detection             │ │
│  └──────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────┐ │
│  │  OpenAITranscriber (Optional)            │ │
│  │  - OpenAI Whisper API                    │ │
│  │  - Cloud-based processing               │ │
│  └──────────────────────────────────────────┘ │
└────────────────┬───────────────────────────────┘
                 │ Transcribed Text
                 │
┌────────────────▼───────────────────────────────┐
│           github_manager.py                    │
│  - Fetch jargon dictionary                    │
│  - Store transcriptions                       │
│  - Repository management                      │
│  - File operations                            │
└────────────────┬───────────────────────────────┘
                 │
                 │ GitHub API
                 │
┌────────────────▼───────────────────────────────┐
│              GitHub Repository                 │
│  ┌──────────────────────────────────────────┐ │
│  │  jargon.txt                              │ │
│  │  - Domain-specific terms                 │ │
│  │  - Technical vocabulary                  │ │
│  └──────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────┐ │
│  │  transcripts/                            │ │
│  │  - YYYYMMDD_HHMMSS.md                   │ │
│  │  - Timestamped transcriptions           │ │
│  │  - User metadata                        │ │
│  └──────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘
```

## Data Flow

### 1. Initialization Flow

```
Start Bot
    ├─► Load Configuration (config.py)
    │   ├─► Validate environment variables
    │   └─► Set up constants
    │
    ├─► Initialize GitHub Manager (github_manager.py)
    │   ├─► Connect to GitHub repository
    │   └─► Fetch jargon dictionary
    │
    ├─► Initialize Transcriber (transcriber.py)
    │   ├─► Load Whisper model (or setup OpenAI client)
    │   └─► Configure with jargon terms
    │
    └─► Connect to Discord
        ├─► Authenticate with token
        ├─► Join voice channel
        └─► Start audio recording
```

### 2. Audio Processing Flow

```
Voice Channel Audio
    │
    ├─► AudioSink.write(data, user)
    │   └─► Buffer audio data per user
    │
    ├─► [Every 30 seconds]
    │   └─► AudioRecorder._process_audio_loop()
    │       │
    │       ├─► Get accumulated audio data
    │       ├─► Convert audio format
    │       │   ├─► Stereo to Mono
    │       │   └─► 48kHz to 16kHz
    │       │
    │       └─► Send to transcription
    │
    └─► Bot.process_transcription(user, audio_data)
        │
        ├─► Transcriber.transcribe(audio_data)
        │   ├─► Create temporary WAV file
        │   ├─► Apply jargon-aware prompt
        │   ├─► Run Whisper model
        │   └─► Return transcribed text
        │
        ├─► Accumulate in buffer
        │
        └─► Bot.save_transcription(user)
            └─► GitHubManager.store_transcription(text, metadata)
                ├─► Format as markdown
                ├─► Generate timestamp
                └─► Commit to GitHub
```

### 3. Command Processing Flow

```
User Command (e.g., !connect)
    │
    ├─► Discord.py command handler
    │   └─► bot.py command function
    │
    ├─► Execute command logic
    │   ├─► !connect: Join voice channel
    │   ├─► !disconnect: Leave and save
    │   ├─► !refresh_jargon: Reload dictionary
    │   └─► !status: Report state
    │
    └─► Send response to Discord channel
```

## Key Design Decisions

### 1. Audio Processing

**Decision**: Process audio every 30 seconds
- **Rationale**: Balance between real-time transcription and API/compute efficiency
- **Trade-off**: Slight delay vs. resource usage

**Decision**: Convert audio from 48kHz stereo to 16kHz mono
- **Rationale**: Whisper expects 16kHz mono audio
- **Trade-off**: Quality reduction vs. model compatibility

### 2. Transcription Strategy

**Decision**: Support both local Whisper and OpenAI API
- **Rationale**: Flexibility for different use cases (cost vs. privacy vs. performance)
- **Implementation**: Configurable via environment variables

**Decision**: Use jargon-aware prompting
- **Rationale**: Improve accuracy for domain-specific terms
- **Method**: Include jargon terms in initial prompt to adapt model

### 3. Data Storage

**Decision**: Store transcriptions in GitHub as markdown
- **Rationale**: Version control, accessibility, integration with existing workflows
- **Format**: Timestamped files with metadata

**Decision**: Fetch jargon dictionary from GitHub
- **Rationale**: Centralized management, easy updates without bot restart
- **Method**: HTTP API via PyGithub

### 4. Bot Architecture

**Decision**: Modular component design
- **Rationale**: Separation of concerns, testability, maintainability
- **Components**: 
  - `bot.py`: Orchestration
  - `audio_recorder.py`: Audio capture
  - `transcriber.py`: Speech-to-text
  - `github_manager.py`: Storage and configuration
  - `config.py`: Settings management

## Performance Considerations

### Memory Usage

| Component | Typical Memory |
|-----------|---------------|
| Bot process | ~100-200 MB |
| Whisper tiny | ~100 MB |
| Whisper base | ~150 MB |
| Whisper small | ~500 MB |
| Whisper medium | ~1.5 GB |
| Whisper large-v3 | ~3 GB |
| Audio buffers | ~50 MB per active user |

### CPU Usage

- **Local Whisper**: High CPU during transcription (30s bursts every 30s)
- **OpenAI API**: Minimal CPU (network I/O only)
- **Audio recording**: Low continuous CPU (~1-5%)

### Network Usage

- **Discord WebSocket**: ~10-50 KB/s (voice audio)
- **GitHub API**: Minimal (periodic fetch + commits)
- **OpenAI API** (if used): ~100-500 KB per transcription

## Scalability

### Current Limitations

- Single voice channel at a time
- Sequential transcription processing
- In-memory audio buffering

### Potential Improvements

1. **Multi-channel support**: Connect to multiple channels simultaneously
2. **Distributed processing**: Separate transcription service
3. **Database storage**: Add database layer for better querying
4. **Queue system**: Handle multiple transcription requests in parallel

## Security Considerations

### 1. Secrets Management

- All secrets in environment variables
- `.env` excluded from version control
- No hardcoded credentials

### 2. GitHub Access

- Personal Access Token with minimal scopes (repo only)
- Read/write access limited to specified repository
- Token validation on startup

### 3. Discord Permissions

- Minimal required permissions:
  - Connect to voice
  - Speak (for potential audio feedback)
  - Read/send messages
  - View channels

### 4. Audio Privacy

- Audio is not stored permanently (only during transcription)
- Transcriptions are stored in user-controlled GitHub repository
- Optional local processing (no cloud transmission)

## Error Handling

### Network Failures

- GitHub API: Retry with exponential backoff
- Discord connection: Auto-reconnect via discord.py
- OpenAI API: Fallback to local if configured

### Processing Failures

- Transcription errors: Log and continue
- Audio buffer overflow: Discard oldest data
- Configuration errors: Fail-fast on startup

### Recovery Strategies

- Periodic jargon refresh (manual command)
- Automatic reconnection to voice channel
- Graceful shutdown saves all pending transcriptions

## Testing Strategy

### Unit Tests (`test_bot.py`)

- Configuration validation
- GitHub manager operations
- Transcriber initialization
- Audio data handling

### Integration Testing

Required for full validation:
1. Discord bot connection
2. Voice channel audio capture
3. End-to-end transcription
4. GitHub storage verification

### Manual Testing Checklist

- [ ] Bot starts successfully
- [ ] Connects to voice channel
- [ ] Records audio from users
- [ ] Transcribes speech accurately
- [ ] Respects jargon dictionary
- [ ] Saves to GitHub correctly
- [ ] Commands work as expected
- [ ] Handles disconnection gracefully

## Deployment Options

### 1. Local Development

```bash
python bot.py
```

### 2. Docker Container

```bash
docker-compose up -d
```

### 3. Cloud VM

- AWS EC2, Google Compute Engine, Azure VM
- Systemd service for auto-start
- Persistent storage for models

### 4. Kubernetes

- Pod with persistent volume for models
- ConfigMap for configuration
- Secret for credentials

## Monitoring and Observability

### Logs

- Console output with timestamps
- Log levels: INFO, WARNING, ERROR
- Component-specific loggers

### Metrics to Track

- Transcription latency
- API call counts (GitHub, OpenAI)
- Audio buffer sizes
- Active users count
- Success/failure rates

### Health Checks

- Discord connection status
- GitHub API connectivity
- Transcription service availability
- Model loading status

## Future Enhancements

1. **Multi-language support**: Detect and transcribe multiple languages
2. **Speaker diarization**: Identify who said what
3. **Real-time streaming**: Display transcriptions in Discord as they happen
4. **Sentiment analysis**: Tag transcriptions with emotional context
5. **Summary generation**: Auto-generate summaries of long sessions
6. **Search functionality**: Query past transcriptions
7. **Web dashboard**: View and manage transcriptions via web UI
8. **Webhook integration**: Notify external systems of new transcriptions
