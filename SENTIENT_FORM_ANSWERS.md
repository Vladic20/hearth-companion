# Sentient Foundation Open Source AGI Grant Application Answers
## RFP 05: A Companion for Aging Well

---

### 1. What problem are you solving, and why now?*

Elderly individuals living alone face severe social isolation, cognitive decline risks, and heightened vulnerability to scams and domestic accidents. Commercial AI companion solutions try to solve this with cloud-hosted apps, but they introduce two fatal flaws:
1. **Tech & Usability Barrier**: Most isolated seniors do not use smartphones or modern apps.
2. **Perverse Incentives & Privacy Risks**: Commercial SaaS models monetize user retention (keeping the senior talking to the bot as long as possible) and upload intimate personal transcripts to cloud servers.

**Why now?** Small, highly capable local LLMs (llama.cpp/Ollama), quantized STT (faster-whisper int8), and local embedding engines (MiniLM ONNX) can now run seamlessly on cheap, consumer-grade family hardware (like a $150 Intel N100 or Orange Pi). We can now bring privacy-preserving, zero-cloud AI voice companions directly into seniors' homes over standard analog/mobile phone lines.

---

### 2. Who does this help?*

1. **Isolated Seniors**: Gives them a daily, zero-friction phone contact that speaks naturally over regular landline or button phones without needing app installation or tech literacy.
2. **Families & Caregivers**: Provides peace of mind through privacy-safe, non-content risk alerts (detecting physical falls, sudden cognitive confusion, or scam calls) while maintaining an ethical focus on facilitating real human contact instead of replacing family.

---

### 3. In one line, what are you building?*

A local-first, privacy-preserving AI voice companion operating over regular phone lines that measures success by connecting seniors back to their families.

---

### 4. Who is building this, and why is your team the right one to do it?*

We are open-source system architects and AI safety developers combining deep expertise in local voice processing, telephony integration (Asterisk ARI), and ethical guardrails. We built Hearth with a strict zero-cloud architecture and a modular Python package ecosystem (`hearth-watch`, `hearth-guard`, `hearth-reach`, `hearth-bench`), verified by rigorous automated CI test suites. We are uniquely positioned because we treat human-contact preservation as an uncompromisable product metric rather than a commercial engagement feature.

---

### 5. What’s open about it, and what would get worse if it closed tomorrow, and for whom?*

Everything in Hearth is 100% open-source under the Apache 2.0 license, divided into decoupled core packages:
- `hearth-watch`: Standalone alarm signal detector for cognitive and physical distress.
- `hearth-guard`: Sentence-level output guardrail against medical/financial advice and artificial retention.
- `hearth-reach`: Human Contact Rate metric engine and call-bridging module.
- `hearth-bench`: Open evaluation protocol and benchmark runner for senior voice models.

**What gets worse if closed?** If senior companion AI is dominated by proprietary closed-source platforms, vulnerable elderly people will be exploited by cloud retention loops, privacy violations, and corporate lock-in. Open sourcing Hearth guarantees that families and healthcare non-profits can audit every line of safety code, self-host hardware nodes, and ensure intimate family conversations remain strictly within the home.

---

### 6. Please provide demo or trial links*

- **GitHub Repository**: `https://github.com/your-username/hearth-companion`
- **Architecture & Privacy Specification**: `file:///C:/Users/vlad_/Desktop/ai%20companion%20elderly/docs/ARCHITECTURE.md`
- **Automated Test Suite & Benchmarks**: 42 passing tests (`python -m pytest tests/`)
