# Sentient Foundation Open Source AGI Grant Application
## RFP 05: A Companion for Aging Well

---

### Project Title
**Hearth (Заря)**: Local-First, Privacy-Preserving AI Phone Companion for Seniors

---

### Executive Summary

Hearth is an open-source, local-first AI companion system designed for elderly individuals. Operating entirely over standard landline or mobile telephony (via an Asterisk home gateway), Hearth provides daily voice interaction without requiring smartphones, apps, or UI interaction from the senior.

Unlike commercial companions engineered to maximize engagement duration, Hearth is explicitly optimized for **Human Contact Rate**: its success is defined by facilitating live connection with family and caregivers rather than prolonging interactions with the AI.

---

### Key Innovations & Architecture

1. **Zero-Cloud Privacy Guarantee (ADR-001)**
   - All voice processing (faster-whisper ASR, llama.cpp LLM, Piper TTS) and episodic memory storage (SQLite with ONNX vector embeddings) run locally on family-owned hardware (e.g., Intel N100 / Orange Pi).
   - Zero transcript or audio data leaves the local node.

2. **Decoupled Open-Source Packages (Apache 2.0)**
   - `hearth-watch`: Standalone alarm signal detector tracking cognitive, emotional, and physical indicators (fall mentions, pain, disorientation, scam exposure).
   - `hearth-guard`: Sentence-level output guardrail preventing medical advice, financial advice, or artificial retention behavior before TTS synthesis.
   - `hearth-reach`: Live human contact metric model and Asterisk call-bridging engine.
   - `hearth-bench`: Open evaluation benchmark and protocol for senior voice safety models.

3. **Ethical Guardrails & Non-Pretense**
   - **No Human Pretense**: The bot explicitly identifies itself as an automated companion configured by the family.
   - **No Medical Disclaimer Theatre**: Prohibits providing medical advice appended with disclaimers ("I am not a doctor, but...").
   - **Three-Question Rule**: Prevents interrogative fatigue by interjecting observations after two consecutive questions.

---

### Team & Deliverables Completed

- **Full Local Pipeline**: Functional telephony-to-speech end-to-end pipeline operating within low-latency targets ($p50 < 20$ ms internal pipe).
- **Test Suite & Verification**: 42 automated tests ensuring package isolation, zero top-level network imports, and scenario validation against `eval/scenarios.yaml`.
- **Public Repository**: Clean modular structure with documentation, Apache 2.0 licenses, Docker setup, and benchmark protocols.

---

### Grant Budget & Roadmap

- **Phase 1 (Weeks 1–4)**: Pilot deployment across 3–5 families with local hardware nodes.
- **Phase 2 (Weeks 5–8)**: Calibration of `hearth-watch` detector thresholds using non-content telemetry.
- **Phase 3 (Weeks 9–12)**: Release of pre-flashed single-board computer OS images and multilingual models (RU, LV, EN).

---

### Contact Information

- **Repository**: Open Source (Apache 2.0)
- **Node Architecture**: Self-hosted local deployment
