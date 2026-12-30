  // -------------------------------------------------------------------------
  // 1. SEP-1865 MCP Apps JSON-RPC 2.0 Bridge
  // -------------------------------------------------------------------------
  const isEmbedded = window.parent && window.parent !== window;
  const CLIENT_ID = 'amadeus-' + Math.random().toString(36).slice(2, 9) + '-' + Date.now().toString(36);
  let windowHasFocus = document.hasFocus ? document.hasFocus() : true;
  let nextRpcId = 1;
  const pendingRpc = new Map();
  let hostCaps = {};
  let hostReady = false;
  let pollBusy = false;

  function isTrulyVisibleView() {
    return !document.hidden
      && document.visibilityState !== 'hidden'
      && (window.innerWidth || 0) > 40
      && (window.innerHeight || 0) > 40;
  }

  window.addEventListener('focus', () => { windowHasFocus = true; });
  window.addEventListener('blur', () => { windowHasFocus = false; });
  window.addEventListener('pointerdown', () => { windowHasFocus = true; }, { passive: true, capture: true });
  window.addEventListener('keydown', () => { windowHasFocus = true; }, { passive: true, capture: true });

  function applyHostContext(ctx) {
    if (!ctx) return;
    if (ctx.styles && ctx.styles.variables) {
      const root = document.documentElement;
      for (const [k, v] of Object.entries(ctx.styles.variables)) {
        if (typeof v === 'string') root.style.setProperty(k, v);
      }
    }
  }

  function rpcRequest(method, params = {}) {
    if (!isEmbedded) return Promise.resolve(null);
    const id = nextRpcId++;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { pendingRpc.delete(id); reject(new Error('timeout')); }, 8000);
      pendingRpc.set(id, {
        resolve: (val) => { clearTimeout(timer); resolve(val); },
        reject: (err) => { clearTimeout(timer); reject(err); },
      });
      window.parent.postMessage({ jsonrpc: '2.0', id, method, params }, '*');
    });
  }

  function rpcNotify(method, params = {}) {
    if (!isEmbedded) return;
    window.parent.postMessage({ jsonrpc: '2.0', method, params }, '*');
  }

  window.addEventListener('message', (ev) => {
    const msg = ev.data;
    if (!msg || msg.jsonrpc !== '2.0') return;
    if (msg.id !== undefined && !msg.method) {
      const p = pendingRpc.get(msg.id);
      if (p) { pendingRpc.delete(msg.id); msg.error ? p.reject(msg.error) : p.resolve(msg.result); }
      return;
    }
    if (msg.id !== undefined && msg.method) {
      if (msg.method === 'ping') window.parent.postMessage({ jsonrpc: '2.0', id: msg.id, result: {} }, '*');
      return;
    }
    if (msg.method === 'ui/notifications/host-context-changed') applyHostContext(msg.params);
    else if (msg.method === 'ui/notifications/tool-input') setStatusPill('working', 'SYNCING');
    else if (msg.method === 'ui/notifications/tool-result') {
      const sc = msg.params && msg.params.structuredContent;
      if (sc) ingestServerState(sc, true);
    } else if (msg.method === 'ui/notifications/tool-cancelled') {
      syncStatusPill();
    }
  });

  async function connectHost() {
    if (!isEmbedded) {
      document.getElementById('chatActions').classList.remove('hidden');
      return;
    }
    try {
      const res = await rpcRequest('ui/initialize', {
        protocolVersion: '2026-01-26',
        appInfo: { name: 'Amadeus Kurisu', version: '7.4.0' },
        appCapabilities: {},
      });
      if (res) {
        hostCaps = res.hostCapabilities || {};
        applyHostContext(res.hostContext);
        rpcNotify('ui/notifications/initialized', {});
        hostReady = true;
        updateCapabilityButtons();
        pollServerState();
      }
    } catch (_e) {}
  }

  function updateCapabilityButtons() {
    const canMsg = Boolean(hostCaps && hostCaps.message);
    const canCtx = Boolean(hostCaps && hostCaps.updateModelContext);
    const box = document.getElementById('chatActions');
    if (box) box.classList.toggle('hidden', !canMsg);
    const b1 = document.getElementById('btnChatAmadeus');
    if (b1) b1.classList.toggle('hidden', !canMsg);
    const b2 = document.getElementById('btnChatReview');
    if (b2) b2.classList.toggle('hidden', !canMsg);
    const b3 = document.getElementById('btnAttachCtx');
    if (b3) b3.classList.toggle('hidden', !canCtx);
  }

  async function callServer(name, args) {
    if (!hostReady || !hostCaps.serverTools) return null;
    try {
      const res = await rpcRequest('tools/call', { name, arguments: args });
      return res && res.structuredContent ? res.structuredContent : null;
    } catch (_e) { return null; }
  }

  // -------------------------------------------------------------------------
  // 2. Zero-Overlap Audio Engine + Web Audio DSP SFX + Auto-Leveling + Volume
  // -------------------------------------------------------------------------
  let audioCtx = null;
  let currentSource = null;
  let currentGain = null;
  let currentClipNormGain = 1.0;
  let currentFallbackAudio = null;
  let fallbackLipTimer = null;
  let voiceDelayTimer = null;
  let rafVoiceId = null;
  let ringTimer = null;
  let playGen = 0;
  let sfxGen = 0;
  let speakSeq = 0;
  let lastClickAt = 0;
  let activePlayingKey = '';
  const activeSfxNodes = new Set();
  const activeSfxGains = new Map(); // GainNode -> baseGainVal
  const MAX_DECODED_AUDIO_CACHE = 10;
  const decodedCache = new Map(); // key -> { buffer, normGain }
  const decodeInflight = {};
  const waveBars = Array.from(document.querySelectorAll('#voiceWave span'));

  function setSoundboardPlayingKey(key) {
    activePlayingKey = key || '';
    document.querySelectorAll('.sb-btn').forEach((b) => {
      b.classList.toggle('playing', Boolean(activePlayingKey && b.dataset.voiceKey === activePlayingKey));
    });
  }

  async function ensureAudioCtxReady() {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    // Recover automatically if OS audio route/sleep closed the AudioContext
    if (audioCtx && audioCtx.state === 'closed') {
      audioCtx = null;
      decodedCache.clear();
      for (const k of Object.keys(decodeInflight)) delete decodeInflight[k];
    }
    if (!audioCtx) {
      audioCtx = new AC();
    }
    if (audioCtx && (audioCtx.state === 'suspended' || audioCtx.state === 'interrupted')) {
      try {
        await Promise.race([audioCtx.resume(), new Promise((r) => setTimeout(r, 180))]);
      } catch (_e) {}
    }
    if (audioCtx && audioCtx.state === 'running' && typeof syncAmbienceState === 'function') {
      syncAmbienceState();
    }
    return audioCtx;
  }

  // Zero-Byte Procedural Web Audio Focus Ambience ('lab' Viktor Chondria hum / 'rain' Akihabara night rain)
  let ambNodes = null;
  let ambActiveMode = 'off';

  function stopAmbience(immediate = false) {
    if (!ambNodes) { ambActiveMode = 'off'; return; }
    const pack = ambNodes;
    ambNodes = null;
    ambActiveMode = 'off';
    const ctx = audioCtx;
    const now = (ctx && ctx.state === 'running') ? ctx.currentTime : 0;
    try {
      if (!immediate && now > 0 && pack.master) {
        pack.master.gain.cancelScheduledValues(now);
        pack.master.gain.setValueAtTime(Math.max(0.0001, pack.master.gain.value), now);
        pack.master.gain.linearRampToValueAtTime(0.0001, now + 0.22);
      } else if (pack.master) {
        pack.master.gain.value = 0;
      }
    } catch (_e) {}
    setTimeout(() => {
      for (const n of pack.stoppables) {
        try { n.stop(); } catch (_e) {}
        try { n.disconnect(); } catch (_e) {}
      }
      for (const n of pack.disconnects) {
        try { n.disconnect(); } catch (_e) {}
      }
    }, immediate ? 0 : 250);
  }

  function ambienceTargetGain(mode) {
    const base = mode === 'rain' ? 0.085 : 0.065;
    return Math.max(0.0001, base * effectiveSfxVol());
  }

  async function syncAmbienceState() {
    const desired = String((typeof state !== 'undefined' && state.ambienceMode) || 'off');
    const allowed = Boolean(
      desired !== 'off'
      && typeof state !== 'undefined'
      && state.soundEnabled && !state.dndEnabled && !state.systemPurged
      && !document.hidden && effectiveSfxVol() > 0.005
    );
    if (!allowed) {
      if (ambNodes) stopAmbience(false);
      return;
    }
    if (ambNodes && ambActiveMode === desired) {
      if (audioCtx && audioCtx.state === 'running' && ambNodes.master) {
        ambNodes.master.gain.setTargetAtTime(ambienceTargetGain(desired), audioCtx.currentTime, 0.08);
      }
      return;
    }
    if (ambNodes) stopAmbience(false);
    const ctx = await ensureAudioCtxReady();
    if (!ctx || ctx.state !== 'running') return;
    if (String(state.ambienceMode || 'off') !== desired || !state.soundEnabled || state.dndEnabled || document.hidden) return;

    const len = Math.floor(ctx.sampleRate * 4.0);
    const noiseBuf = ctx.createBuffer(1, len, ctx.sampleRate);
    const ch = noiseBuf.getChannelData(0);
    // Paul Kellet pink-noise approximation for warm, non-fatiguing soundscapes
    let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0;
    for (let i = 0; i < len; i++) {
      const white = Math.random() * 2 - 1;
      b0 = 0.99886 * b0 + white * 0.0555179;
      b1 = 0.99332 * b1 + white * 0.0750759;
      b2 = 0.96900 * b2 + white * 0.1538520;
      b3 = 0.86650 * b3 + white * 0.3104856;
      b4 = 0.55000 * b4 + white * 0.5329522;
      b5 = -0.7616 * b5 - white * 0.0168980;
      ch[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.045;
      b6 = white * 0.115926;
    }
    // Cross-fade buffer ends over 600 samples for seamless loop
    for (let i = 0; i < 600; i++) {
      const t = i / 600;
      ch[i] = ch[i] * t + ch[len - 600 + i] * (1 - t);
    }

    const src = ctx.createBufferSource();
    src.buffer = noiseBuf;
    src.loop = true;

    const master = ctx.createGain();
    const now = ctx.currentTime;
    master.gain.setValueAtTime(0.0001, now);
    master.gain.linearRampToValueAtTime(ambienceTargetGain(desired), now + 0.35);

    const stoppables = [src];
    const disconnects = [master];

    if (desired === 'rain') {
      const bp = ctx.createBiquadFilter();
      bp.type = 'bandpass'; bp.frequency.value = 960; bp.Q.value = 0.55;
      const lp = ctx.createBiquadFilter();
      lp.type = 'lowpass'; lp.frequency.value = 2350;
      const lfo = ctx.createOscillator();
      const lfoGain = ctx.createGain();
      lfo.type = 'sine'; lfo.frequency.value = 0.14;
      lfoGain.gain.value = 240;
      lfo.connect(lfoGain); lfoGain.connect(bp.frequency);
      src.connect(bp); bp.connect(lp); lp.connect(master); master.connect(ctx.destination);
      src.start(now); lfo.start(now);
      stoppables.push(lfo);
      disconnects.push(bp, lp, lfoGain);
    } else {
      // Viktor Chondria Lab soft server-room airflow + subtle 110 Hz warm resonance
      const lp = ctx.createBiquadFilter();
      lp.type = 'lowpass'; lp.frequency.value = 260; lp.Q.value = 0.7;
      const hum = ctx.createOscillator();
      const humGain = ctx.createGain();
      hum.type = 'sine'; hum.frequency.value = 110;
      humGain.gain.value = 0.045;
      src.connect(lp); lp.connect(master);
      hum.connect(humGain); humGain.connect(master);
      master.connect(ctx.destination);
      src.start(now); hum.start(now);
      stoppables.push(hum);
      disconnects.push(lp, humGain);
    }

    ambNodes = { master, stoppables, disconnects };
    ambActiveMode = desired;
  }

  // Idle Pre-Warm: decode top 3 frequent voices in background idle slices so first playback is < 5ms
  let prewarmDone = false;
  function prewarmPriorityVoices() {
    if (prewarmDone || !state.soundEnabled || state.dndEnabled) return;
    const run = async () => {
      if (prewarmDone) return;
      const ctx = audioCtx;
      if (!ctx || ctx.state !== 'running') return;
      prewarmDone = true;
      const keys = state.workMode
        ? ['work_hypothesis', 'work_calculating', 'build_success']
        : ['hello', 'work_hypothesis', 'build_success'];
      for (const k of keys) {
        if (!VOICE_B64[k] || decodedCache.has(k)) continue;
        try { await decodeVoiceBuffer(ctx, k); } catch (_e) {}
      }
    };
    if (typeof window.requestIdleCallback === 'function') {
      window.requestIdleCallback(() => run(), { timeout: 1800 });
    } else {
      setTimeout(run, 650);
    }
  }

  // Unlock Web Audio immediately on first user pointer/keyboard gesture so hook/poll voices & calls never stall
  function unlockAudioOnGesture() {
    if (!audioCtx || audioCtx.state === 'suspended' || audioCtx.state === 'interrupted' || audioCtx.state === 'closed') {
      ensureAudioCtxReady();
    }
  }
  window.addEventListener('pointerdown', unlockAudioOnGesture, { passive: true, capture: true });
  window.addEventListener('keydown', unlockAudioOnGesture, { passive: true, capture: true });

  function b64ToArrayBuffer(b64) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return bytes.buffer;
  }

  function clearVoiceDelayTimer() {
    if (voiceDelayTimer) {
      clearTimeout(voiceDelayTimer);
      voiceDelayTimer = null;
    }
  }

  function stopSfx() {
    sfxGen += 1;
    if (ringTimer) { clearInterval(ringTimer); ringTimer = null; }
    const now = (audioCtx && audioCtx.state === 'running') ? audioCtx.currentTime : 0;
    for (const [g] of activeSfxGains) {
      try {
        if (now > 0) {
          g.gain.cancelScheduledValues(now);
          g.gain.setValueAtTime(Math.max(0.0001, g.gain.value), now);
          g.gain.linearRampToValueAtTime(0.0001, now + 0.01);
        } else {
          g.gain.value = 0;
        }
      } catch (_e) {}
    }
    activeSfxGains.clear();
    for (const node of activeSfxNodes) {
      try { node.onended = null; } catch (_e) {}
      try { node.stop(now > 0 ? now + 0.012 : 0); } catch (_e) {
        try { node.stop(); } catch (_e2) {}
      }
      setTimeout(() => { try { node.disconnect(); } catch (_e) {} }, 25);
    }
    activeSfxNodes.clear();
  }

  function stopActiveVoiceNodes() {
    clearVoiceDelayTimer();
    if (rafVoiceId) { cancelAnimationFrame(rafVoiceId); rafVoiceId = null; }
    if (fallbackLipTimer) { clearInterval(fallbackLipTimer); fallbackLipTimer = null; }
    if (simLipTimer) { clearInterval(simLipTimer); simLipTimer = null; }

    // Clickless 12ms linear fade-out on detached source/gain so switching clips NEVER pops or overlaps
    const oldGain = currentGain;
    const oldSrc = currentSource;
    currentGain = null;
    currentSource = null;
    if (oldSrc) { try { oldSrc.onended = null; } catch (_e) {} }
    if (oldGain && audioCtx && audioCtx.state === 'running') {
      const now = audioCtx.currentTime;
      try {
        oldGain.gain.cancelScheduledValues(now);
        oldGain.gain.setValueAtTime(Math.max(0.0001, oldGain.gain.value), now);
        oldGain.gain.linearRampToValueAtTime(0.0001, now + 0.012);
      } catch (_e) {}
      if (oldSrc) {
        try { oldSrc.stop(now + 0.015); } catch (_e) { try { oldSrc.stop(); } catch (_e2) {} }
      }
      setTimeout(() => {
        try { if (oldSrc) oldSrc.disconnect(); } catch (_e) {}
        try { oldGain.disconnect(); } catch (_e) {}
      }, 30);
    } else {
      if (oldGain) { try { oldGain.gain.value = 0; oldGain.disconnect(); } catch (_e) {} }
      if (oldSrc) { try { oldSrc.stop(); oldSrc.disconnect(); } catch (_e) {} }
    }

    if (currentFallbackAudio) {
      try {
        currentFallbackAudio.onended = null;
        currentFallbackAudio.onerror = null;
        currentFallbackAudio.pause();
        currentFallbackAudio.currentTime = 0;
        currentFallbackAudio.src = '';
      } catch (_e) {}
      currentFallbackAudio = null;
    }
    isVoicePlaying = false;
    isVoiceLoading = false;
    setSoundboardPlayingKey('');
    voiceWave.classList.remove('speaking');
    if (typeof stageWrap !== 'undefined' && stageWrap) {
      stageWrap.classList.remove('speaking-aura');
      stageWrap.style.setProperty('--voice-aura', '0');
    }
    const dspFillStop = document.getElementById('dspMeterFill');
    if (dspFillStop) dspFillStop.style.width = '0%';
    const callWaveStop = document.getElementById('callLiveWavePath');
    if (callWaveStop) callWaveStop.setAttribute('d', 'M0 8 Q8 6.8, 16 8 T32 8 T48 8 T64 8');
    const brStop = document.getElementById('btnReplay');
    if (brStop) { brStop.textContent = '▶'; brStop.classList.remove('active'); }
    waveBars.forEach((b) => { b.style.transform = 'scaleY(0.18)'; });
    if (typeof resetProsodyMotion === 'function') resetProsodyMotion();
    if (typeof closeRigMouthToRest === 'function') closeRigMouthToRest();
  }

  function stopVoice(keepSfx = false, finishText = false) {
    playGen += 1;
    clearAfterSpeechSmile();
    if (!keepSfx) {
      if (scrambleTimer) { clearInterval(scrambleTimer); scrambleTimer = null; }
      stopSfx();
    }
    if (finishText && typeTimer) {
      clearTimeout(typeTimer);
      clearInterval(typeTimer);
      typeTimer = null;
      isTyping = false;
      vnText.classList.remove('typing');
      if (state.line) vnText.textContent = formatDialogueText(state.line, state.voiceKey);
    }
    stopActiveVoiceNodes();
  }

  function stopVoiceAndNotifyServer() {
    stopVoice(false, true);
    renderMoodBase(state.mood);
    if (state.hookSoundEnabled) {
      callServer('amadeus_sync', { action: 'stop_audio', clientId: CLIENT_ID });
    }
  }

  function trackSfxNode(node, gainNode = null, baseGainVal = 0.04) {
    activeSfxNodes.add(node);
    if (gainNode) activeSfxGains.set(gainNode, baseGainVal);
    node.onended = () => {
      activeSfxNodes.delete(node);
      if (gainNode) {
        activeSfxGains.delete(gainNode);
        try { gainNode.disconnect(); } catch (_e) {}
      }
      try { node.disconnect(); } catch (_e) {}
    };
  }

  function nightVolScale() {
    if (typeof state !== 'undefined' && state.nightSoftVolume) {
      const hr = new Date().getHours();
      if (hr >= 23 || hr < 5) return 0.70;
    }
    return 1.0;
  }

  function effectiveVol() {
    return Math.max(0, Math.min(1, Number(state.volume ?? 0.85) * nightVolScale()));
  }
  function effectiveSfxVol() {
    return Math.max(0, Math.min(1, Number(state.sfxVolume ?? 0.80) * nightVolScale()));
  }

  async function playTone(freq, dur = 0.08, type = 'sine', gainVal = 0.04, delay = 0, expectedSfxGen = null) {
    const mySfxGen = (expectedSfxGen === null) ? sfxGen : expectedSfxGen;
    const vol = effectiveSfxVol();
    if (!state.soundEnabled || state.dndEnabled || vol <= 0.005) return;
    const ctx = await ensureAudioCtxReady();
    if (mySfxGen !== sfxGen || !state.soundEnabled || state.dndEnabled || !ctx || ctx.state !== 'running') return;
    const now = ctx.currentTime + delay;
    const osc = ctx.createOscillator();
    const g = ctx.createGain();
    const scaledGain = Math.max(0.0002, gainVal * effectiveSfxVol());
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    g.gain.setValueAtTime(0.0001, now);
    g.gain.exponentialRampToValueAtTime(scaledGain, now + 0.012);
    g.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    osc.connect(g);
    g.connect(ctx.destination);
    trackSfxNode(osc, g, gainVal);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  async function playDkPepperSfx() {
    const mySfxGen = sfxGen;
    const vol = effectiveSfxVol();
    if (!state.soundEnabled || state.dndEnabled || vol <= 0.005) return;
    const ctx = await ensureAudioCtxReady();
    if (mySfxGen !== sfxGen || !state.soundEnabled || state.dndEnabled || !ctx || ctx.state !== 'running') return;
    const now = ctx.currentTime;
    playTone(1850, 0.03, 'triangle', 0.06, 0, mySfxGen);
    playTone(2620, 0.025, 'sine', 0.04, 0.025, mySfxGen);
    const dur = 0.42;
    const buf = ctx.createBuffer(1, Math.floor(ctx.sampleRate * dur), ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const noise = ctx.createBufferSource();
    noise.buffer = buf;
    const filter = ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(5200, now + 0.04);
    filter.frequency.exponentialRampToValueAtTime(2800, now + 0.04 + dur);
    filter.Q.value = 1.4;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, now + 0.04);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, 0.09 * effectiveSfxVol()), now + 0.08);
    g.gain.exponentialRampToValueAtTime(0.0001, now + 0.04 + dur);
    noise.connect(filter); filter.connect(g); g.connect(ctx.destination);
    trackSfxNode(noise, g, 0.09);
    noise.start(now + 0.04);
    noise.stop(now + 0.05 + dur);
  }

  async function playTimeLeapSfx() {
    const mySfxGen = sfxGen;
    const vol = effectiveSfxVol();
    if (!state.soundEnabled || state.dndEnabled || vol <= 0.005) return;
    const ctx = await ensureAudioCtxReady();
    if (mySfxGen !== sfxGen || !state.soundEnabled || state.dndEnabled || !ctx || ctx.state !== 'running') return;
    const now = ctx.currentTime;
    const curVol = effectiveSfxVol();
    const sub = ctx.createOscillator(), sg = ctx.createGain();
    sub.type = 'sine'; sub.frequency.setValueAtTime(110, now); sub.frequency.exponentialRampToValueAtTime(42, now + 0.45);
    sg.gain.setValueAtTime(0.001, now); sg.gain.exponentialRampToValueAtTime(Math.max(0.0002, 0.08 * curVol), now + 0.04); sg.gain.exponentialRampToValueAtTime(0.0001, now + 0.48);
    sub.connect(sg); sg.connect(ctx.destination); trackSfxNode(sub, sg, 0.08); sub.start(now); sub.stop(now + 0.5);
    const sw = ctx.createOscillator(), swg = ctx.createGain();
    sw.type = 'triangle'; sw.frequency.setValueAtTime(340, now + 0.03); sw.frequency.exponentialRampToValueAtTime(1760, now + 0.42);
    swg.gain.setValueAtTime(0.0001, now + 0.03); swg.gain.exponentialRampToValueAtTime(Math.max(0.0002, 0.045 * curVol), now + 0.14); swg.gain.exponentialRampToValueAtTime(0.0001, now + 0.48);
    sw.connect(swg); swg.connect(ctx.destination); trackSfxNode(sw, swg, 0.045); sw.start(now + 0.03); sw.stop(now + 0.5);
  }

  function playNixieRelaySfx() { const g = sfxGen; playTone(580, 0.03, 'square', 0.018, 0, g); playTone(840, 0.04, 'triangle', 0.022, 0.055, g); playTone(1220, 0.055, 'sine', 0.028, 0.12, g); }
  function playLabChimeSfx() { const g = sfxGen; playTone(587.33, 0.18, 'sine', 0.045, 0, g); playTone(880, 0.22, 'sine', 0.045, 0.14, g); playTone(1174.6, 0.30, 'sine', 0.04, 0.28, g); }
  function playCallChime() { const g = sfxGen; playTone(659.25, 0.16, 'sine', 0.04, 0, g); playTone(880, 0.18, 'sine', 0.04, 0.16, g); playTone(1046.5, 0.22, 'sine', 0.035, 0.34, g); playTone(1318.5, 0.26, 'sine', 0.03, 0.52, g); }
  function playPhoneClickSfx(isPickup = true) {
    const g = sfxGen;
    if (isPickup) {
      playTone(940, 0.045, 'sine', 0.045, 0, g);
      playTone(1320, 0.06, 'sine', 0.04, 0.05, g);
    } else {
      playTone(620, 0.05, 'triangle', 0.04, 0, g);
      playTone(390, 0.08, 'sine', 0.038, 0.06, g);
    }
  }

  function computeClipNormGain(audioBuf) {
    try {
      const ch = audioBuf.getChannelData(0);
      if (!ch || !ch.length) return 1.0;
      const step = Math.max(1, Math.floor(ch.length / 8000));
      let sumSq = 0, peak = 0, count = 0;
      for (let i = 0; i < ch.length; i += step) {
        const v = ch[i];
        const a = Math.abs(v);
        if (a > peak) peak = a;
        sumSq += v * v;
        count += 1;
      }
      const rms = Math.sqrt(sumSq / Math.max(1, count));
      if (rms < 0.005 || peak < 0.01) return 1.0;
      // Gentle ReplayGain auto-leveling toward -18.5 dBFS (0.119 RMS) with strict headroom cap (<= 0.94 peak)
      let gain = Math.max(0.78, Math.min(1.42, 0.119 / rms));
      if (gain * peak > 0.94) gain = 0.94 / peak;
      return Number(Math.max(0.65, Math.min(1.42, gain)).toFixed(3));
    } catch (_e) {
      return 1.0;
    }
  }

  const dynamicTtsCache = new Map();
  const MAX_DYNAMIC_TTS_CACHE = 8;

  async function fetchDynamicTtsAudio(audioId) {
    if (!audioId || !hostReady || !hostCaps.serverTools) return null;
    if (dynamicTtsCache.has(audioId)) {
      const hit = dynamicTtsCache.get(audioId);
      dynamicTtsCache.delete(audioId);
      dynamicTtsCache.set(audioId, hit);
      return hit;
    }
    const res = await callServer('amadeus_sync', { action: 'get_tts_audio', ttsAudioId: audioId, clientId: CLIENT_ID });
    if (!res || !res.ttsB64) return null;
    const entry = {
      b64: String(res.ttsB64),
      mime: (res.ttsMime && String(res.ttsMime).startsWith('audio/')) ? String(res.ttsMime) : 'audio/wav',
    };
    dynamicTtsCache.set(audioId, entry);
    while (dynamicTtsCache.size > MAX_DYNAMIC_TTS_CACHE) {
      dynamicTtsCache.delete(dynamicTtsCache.keys().next().value);
    }
    return entry;
  }

  async function decodeVoiceBuffer(ctx, key, overrideB64 = null) {
    if (decodedCache.has(key)) {
      const existing = decodedCache.get(key);
      decodedCache.delete(key);
      decodedCache.set(key, existing);
      return existing;
    }
    if (!decodeInflight[key]) {
      const b64Str = overrideB64 || VOICE_B64[key];
      if (!b64Str) throw new Error('Missing audio payload for ' + key);
      const ab = b64ToArrayBuffer(b64Str);
      decodeInflight[key] = ctx.decodeAudioData(ab).then((buf) => {
        const entry = { buffer: buf, normGain: computeClipNormGain(buf) };
        decodedCache.set(key, entry);
        while (decodedCache.size > MAX_DECODED_AUDIO_CACHE) {
          const oldestKey = decodedCache.keys().next().value;
          decodedCache.delete(oldestKey);
        }
        delete decodeInflight[key];
        return entry;
      }).catch((err) => { delete decodeInflight[key]; throw err; });
    }
    return decodeInflight[key];
  }

  function expressionConfigForVoice(voiceKey) {
    const vMap = VOICE_EXPRESSION_CONFIG.voices[voiceKey];
    if (!vMap) return null;
    const expr = VOICE_EXPRESSION_CONFIG.expressions[vMap.expression];
    return expr ? { ...expr, voiceEntry: vMap } : null;
  }

  function rigSpecForMood(mood) {
    // Support all 6 canonical realistic Huke expressions (normal, happy, angry, sad, surprised, shy) + official beam/wink & Work poses
    const canonical = VOICE_EXPRESSION_CONFIG.expressions[mood];
    if (canonical) {
      return {
        pose: canonical.pose || 'front',
        eyes: canonical.eyes,
        speakEyes: canonical.speakEyes || canonical.eyes,
        afterSpeakEyes: canonical.afterSpeakEyes || null,
        mouth: canonical.mouthSet.closed,
        mouthSet: canonical.mouthSet,
        blush: Boolean(canonical.blush),
        exprLabel: canonical.label,
      };
    }
    switch (mood) {
      case 'beam':
        return { pose: 'front', eyes: 'beam', speakEyes: 'happy', afterSpeakEyes: 'beam', mouth: 'smile', mouthSet: { closed: 'smile', small: 'talk1', medium: 'talk2', wide: 'talk3' }, blush: false, exprLabel: 'Vui (Cười híp mắt)' };
      case 'focused':
        return { pose: 'crossed', eyes: 'open', speakEyes: 'open', mouth: 'neutral', blush: false, exprLabel: 'Tập trung' };
      case 'proud':
        return { pose: 'crossed', eyes: 'open', speakEyes: 'open', mouth: 'smile', blush: false, exprLabel: 'Vui' };
      case 'stern':
      case 'tsundere':
        return state.workMode
          ? { pose: 'crossed', eyes: 'stern', speakEyes: 'stern', mouth: 'stern', blush: false, exprLabel: 'Giận' }
          : rigSpecForMood('angry');
      case 'wink':
        return { pose: 'front', eyes: 'wink', speakEyes: 'wink', mouth: 'smile', mouthSet: { closed: 'smile', small: 'talk1', medium: 'talk2', wide: 'talk3' }, blush: false, exprLabel: 'Vui (Nháy mắt)' };
      case 'smug':
        return rigSpecForMood('happy');
      case 'pensive':
        return rigSpecForMood('sad');
      case 'blush':
        return rigSpecForMood('shy');
      case 'smile':
        return state.workMode
          ? { pose: 'crossed', eyes: 'open', speakEyes: 'open', mouth: 'smile', blush: false, exprLabel: 'Vui' }
          : rigSpecForMood('happy');
      case 'attentive':
      case 'speaking':
        return rigSpecForMood('normal');
      default:
        return state.workMode
          ? { pose: 'crossed', eyes: 'open', speakEyes: 'open', mouth: 'neutral', blush: false, exprLabel: 'Bình thường' }
          : rigSpecForMood('normal');
    }
  }

  function speakingEyesForMood(mood, spec) {
    if (spec && spec.speakEyes) return spec.speakEyes;
    if (mood === 'smile' && spec.pose === 'front') return 'happy';
    return spec.eyes;
  }

  const MOUTH_LEVEL_NAMES = ['ngậm', 'hé', 'mở vừa', 'mở rõ'];

  function closedRestMouthForMood(mood) {
    const spec = rigSpecForMood(mood || state.mood);
    if (spec.mouthSet && spec.mouthSet.closed) return spec.mouthSet.closed;
    if (spec.pose === 'front') {
      if (spec.mouth === 'sad' || spec.mouth === 'pensive') return 'sad';
      if (spec.mouth === 'angry' || spec.mouth === 'shy' || spec.mouth === 'smile') return spec.mouth;
      return 'neutral';
    }
    return (spec.mouth === 'smile' || spec.mouth === 'stern') ? spec.mouth : 'neutral';
  }

  function mouthKeyForLevel(level, restMouth, mouthSet = null) {
    if (level <= 0) return restMouth;
    if (mouthSet) {
      if (level === 1) return mouthSet.small || 'talk1';
      if (level === 2) return mouthSet.medium || 'talk2';
      return mouthSet.wide || 'talk3';
    }
    if (level === 1) return 'talk1'; // hé (14x4px)
    if (level === 2) return 'talk2'; // mở vừa (17x6px official)
    return 'talk3';                  // mở rõ (17x10px max, never gaping!)
  }

  function updateTestExprMeta() {
    const el = document.getElementById('testExprMeta');
    if (!el) return;
    const spec = rigSpecForMood(state.mood);
    const lvName = MOUTH_LEVEL_NAMES[rigState.mouthLevel || 0] || 'ngậm';
    el.textContent = `${spec.exprLabel || state.mood} · ${lvName}`;
  }

  function applyMouthLevel(level, restMouth, mouthSet = null) {
    const lv = Math.max(0, Math.min(3, Number(level) || 0));
    rigState.mouthLevel = lv;
    if (rigEl) {
      rigEl.dataset.mouthLevel = String(lv);
      rigEl.dataset.mouthLabel = MOUTH_LEVEL_NAMES[lv];
    }
    setRigMouth(mouthKeyForLevel(lv, restMouth, mouthSet));
    updateTestExprMeta();
  }

  // Calibrated 4-stage conversational hysteresis quantizer:
  // ~82% of natural speech sits in 1 (hé 14x4) & 2 (mở vừa 17x6); 3 (mở rõ 17x10) triggers only on clear emphatic vowel peaks!
  function quantizeMouthLevel(emaRms, prevLevel) {
    if (prevLevel <= 0) {
      if (emaRms >= 0.132) return 3;
      if (emaRms >= 0.048) return 2;
      if (emaRms >= 0.016) return 1;
      return 0;
    }
    if (prevLevel === 1) {
      if (emaRms >= 0.132) return 3;
      if (emaRms >= 0.048) return 2;
      if (emaRms < 0.011) return 0;
      return 1;
    }
    if (prevLevel === 2) {
      if (emaRms >= 0.128) return 3;
      if (emaRms < 0.011) return 0;
      if (emaRms < 0.035) return 1;
      return 2;
    }
    // prevLevel === 3
    if (emaRms < 0.011) return 0;
    if (emaRms < 0.035) return 1;
    if (emaRms < 0.098) return 2;
    return 3;
  }

  let afterSpeechSmileTimer = null;
  function clearAfterSpeechSmile() {
    if (afterSpeechSmileTimer) {
      clearTimeout(afterSpeechSmileTimer);
      afterSpeechSmileTimer = null;
    }
  }

  function finishSpeechNaturally() {
    if (deleteFxRunning) {
      setRigMouth('smile');
      return;
    }
    renderMoodBase(state.mood);
    // Lifelike micro-expression: after finishing a warm happy sentence in Normal Mode, flash official 66e14014 beaming smile for 850ms!
    const spec = rigSpecForMood(state.mood);
    if (!state.workMode && spec.pose === 'front' && spec.afterSpeakEyes === 'beam' && state.mood === 'happy') {
      clearAfterSpeechSmile();
      setRigEyes('beam');
      afterSpeechSmileTimer = setTimeout(() => {
        afterSpeechSmileTimer = null;
        if (!isVoicePlaying && !state.workMode && rigState.pose === 'front' && state.mood === 'happy' && rigState.eyes === 'beam') {
          setRigEyes('happy');
        }
      }, 850);
    } else if (spec.pose === 'thinking' && state.mood === 'thinking') {
      // Natural blink-coupled gaze return: look at user briefly after speaking, then blink back to sideways pondering!
      clearAfterSpeechSmile();
      setRigEyes('forward');
      afterSpeechSmileTimer = setTimeout(() => {
        afterSpeechSmileTimer = null;
        if (!isVoicePlaying && !isTyping && !deleteFxRunning && rigState.pose === 'thinking' && state.mood === 'thinking') {
          shiftThinkingGaze('open');
        }
      }, 720);
    } else if (spec.pose === 'thinking' && state.mood === 'thinking_insight') {
      // Natural Duchenne eye-smile beat (Steins;Gate 0 ref): relaxed single-line brows + gentle closed eye-smile + subtle satisfied nod, then warmly reopen
      clearAfterSpeechSmile();
      setRigEyes('smileClosed');
      setRigMouth('smile');
      triggerThinkNod(0.65, 1.4);
      afterSpeechSmileTimer = setTimeout(() => {
        afterSpeechSmileTimer = null;
        if (!isVoicePlaying && !isTyping && !deleteFxRunning && rigState.pose === 'thinking' && state.mood === 'thinking_insight' && rigState.eyes === 'smileClosed') {
          setRigEyes('smileOpen');
        }
      }, 1100);
    } else if (spec.pose === 'break') {
      // Cozy Coffee Break Pose: gentle closed eye-smile beat after speaking
      clearAfterSpeechSmile();
      setRigEyes('closed');
      afterSpeechSmileTimer = setTimeout(() => {
        afterSpeechSmileTimer = null;
        if (!isVoicePlaying && !isTyping && !deleteFxRunning && rigState.pose === 'break' && rigState.eyes === 'closed') {
          setRigEyes('open');
        }
      }, 1050);
    }
  }

  async function playVoiceClip(key, delayMs = 0, keepSfx = false, dynamicTts = null) {
    const hasDynReq = Boolean(dynamicTts && dynamicTts.audioId);
    const hasStatic = Boolean(key && VOICE_B64[key]);
    if (!state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005 || (!hasDynReq && !hasStatic)) return false;
    if (key) state.voiceKey = key;
    clearAfterSpeechSmile();
    stopVoice(keepSfx, false);
    const myGen = playGen;
    isVoiceLoading = true;

    try {
      let activeCacheKey = key;
      let activeB64 = hasStatic ? VOICE_B64[key] : '';
      let activeMime = 'audio/mp4';

      if (hasDynReq) {
        const fetched = await fetchDynamicTtsAudio(dynamicTts.audioId);
        if (myGen !== playGen || !state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005) return false;
        if (fetched && fetched.b64) {
          activeCacheKey = 'tts:' + dynamicTts.audioId;
          activeB64 = fetched.b64;
          activeMime = fetched.mime || dynamicTts.mime || 'audio/wav';
        } else if (!hasStatic) {
          return false;
        }
      }

      if (delayMs > 0) {
        await new Promise((r) => {
          clearVoiceDelayTimer();
          voiceDelayTimer = setTimeout(() => { voiceDelayTimer = null; r(); }, delayMs);
        });
        if (myGen !== playGen || !state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005) return false;
      }

      const ctx = await ensureAudioCtxReady();
      if (myGen !== playGen || !state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005) return false;

      const spec = rigSpecForMood(state.mood);
      const speakEyes = speakingEyesForMood(state.mood, spec);
      const restMouth = closedRestMouthForMood(state.mood);
      const allowBlush = !state.workMode && spec.blush;

      // Lock pose & eyes cleanly at speech start (mouth starts closed at level 0); never overwrite deletion choreography eyes!
      if (!deleteFxRunning) applyRigPoseAndEyes(spec.pose, speakEyes, allowBlush);
      applyMouthLevel(0, restMouth, spec.mouthSet || null);

      if (ctx && ctx.state === 'running') {
        try {
          const decoded = await decodeVoiceBuffer(ctx, activeCacheKey, activeB64);
          if (myGen !== playGen || !state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005) return false;
          stopActiveVoiceNodes();

          const audioBuf = decoded.buffer;
          const normGain = decoded.normGain || 1.0;
          currentClipNormGain = normGain;

          const src = ctx.createBufferSource();
          src.buffer = audioBuf;
          src.loop = false;
          const gain = ctx.createGain();
          const targetGain = Math.max(0.0001, effectiveVol() * normGain);
          const startAt = ctx.currentTime;
          // 6ms clickless soft fade-in
          gain.gain.setValueAtTime(0.0001, startAt);
          gain.gain.linearRampToValueAtTime(targetGain, startAt + 0.006);

          const analyser = ctx.createAnalyser();
          analyser.fftSize = 512;
          analyser.smoothingTimeConstant = 0.72;

          // Parallel tap: analyser reads full pre-gain normalized speech (scaled by normGain) so Vol slider NEVER breaks lip-sync!
          src.connect(analyser);
          // Optional authentic Steins;Gate 0 smartphone bandpass filter on Amadeus Call responses & live Active Call
          const inActiveCall = Boolean(typeof callOverlay !== 'undefined' && callOverlay && callOverlay.classList.contains('call-connected'));
          const useCallFx = Boolean(state.callFilterEnabled && (String(key).startsWith('call_accept_') || inActiveCall));
          if (useCallFx) {
            const hp = ctx.createBiquadFilter();
            hp.type = 'highpass'; hp.frequency.value = 340; hp.Q.value = 0.7;
            const lp = ctx.createBiquadFilter();
            lp.type = 'lowpass'; lp.frequency.value = 3400; lp.Q.value = 0.8;
            const pk = ctx.createBiquadFilter();
            pk.type = 'peaking'; pk.frequency.value = 1450; pk.Q.value = 1.1; pk.gain.value = 2.6;
            src.connect(hp); hp.connect(lp); lp.connect(pk); pk.connect(gain);
          } else {
            src.connect(gain);
          }
          gain.connect(ctx.destination);
          currentSource = src; currentGain = gain;
          isVoicePlaying = true;
          isVoiceLoading = false;
          setSoundboardPlayingKey(hasDynReq ? '' : key);
          voiceWave.classList.add('speaking');
          if (typeof stageWrap !== 'undefined' && stageWrap) stageWrap.classList.add('speaking-aura');
          const brPlay = document.getElementById('btnReplay');
          if (brPlay) { brPlay.textContent = '■'; brPlay.classList.add('active'); }

          const dspMeterEl = document.getElementById('dspMeterFill');

          const useFloat = typeof analyser.getFloatTimeDomainData === 'function';
          const floatData = useFloat ? new Float32Array(analyser.fftSize) : null;
          const byteData = useFloat ? null : new Uint8Array(analyser.fftSize);
          const freqData = new Uint8Array(analyser.frequencyBinCount);
          let emaRms = 0;
          let targetLevel = 0;
          let displayedLevel = 0;
          let lastStepAt = 0;

          function tickAudio(nowTs) {
            if (!isVoicePlaying || myGen !== playGen) return;
            let sumSq = 0;
            if (useFloat) {
              analyser.getFloatTimeDomainData(floatData);
              for (let i = 0; i < floatData.length; i++) sumSq += floatData[i] * floatData[i];
            } else {
              analyser.getByteTimeDomainData(byteData);
              for (let i = 0; i < byteData.length; i++) {
                const v = (byteData[i] - 128) / 128;
                sumSq += v * v;
              }
            }
            analyser.getByteFrequencyData(freqData);
            // Blend time-domain RMS (72%) with human vocal-formant FFT band (~280 Hz - 3.4 kHz, 28%)
            // so lip-sync locks onto Japanese vowels cleanly and ignores high-freq sibilance/breath hiss
            let speechBandSum = 0;
            const speechEnd = Math.min(freqData.length, 38);
            for (let f = 3; f < speechEnd; f++) speechBandSum += freqData[f];
            const speechBand = (speechBandSum / Math.max(1, speechEnd - 3)) / 255 * 0.24 * normGain;
            const rmsRaw = Math.sqrt(sumSq / analyser.fftSize) * normGain;
            const rms = rmsRaw * 0.72 + speechBand * 0.28;
            // Asymmetric Attack/Release EMA: crisp syllable attack (0.54), faster silent-pause close (0.38) vs vowel release (0.27)
            const alpha = (rms > emaRms) ? 0.54 : ((rms < 0.014) ? 0.38 : 0.27);
            emaRms = alpha * rms + (1 - alpha) * emaRms;

            targetLevel = quantizeMouthLevel(emaRms, targetLevel);
            // Stepwise physical lip kinematics: step +/- 1 level per 44ms (zero jaw teleportation!)
            const minStepMs = (Math.abs(targetLevel - displayedLevel) >= 2) ? 42 : 66;
            const dwellOk = (nowTs - lastStepAt >= minStepMs) || (displayedLevel === 0 && targetLevel > 0);
            if (targetLevel !== displayedLevel && dwellOk) {
              displayedLevel += (targetLevel > displayedLevel) ? 1 : -1;
              lastStepAt = nowTs;
              applyMouthLevel(displayedLevel, restMouth, spec.mouthSet || null);
            }

            // Prosody-driven Live2D micro-head nod, voice-reactive stage aura & live DSP meter
            if (typeof updateProsodyMotion === 'function') updateProsodyMotion(emaRms, nowTs);
            const auraVal = Math.max(0, Math.min(1, emaRms * 5.2));
            if (typeof stageWrap !== 'undefined' && stageWrap && !state.ecoMode) {
              stageWrap.style.setProperty('--voice-aura', auraVal.toFixed(2));
            }
            if (dspMeterEl) {
              dspMeterEl.style.width = Math.min(100, Math.round(auraVal * 100)) + '%';
            }
            const callWaveEl = document.getElementById('callLiveWavePath');
            if (callWaveEl && document.body.classList.contains('call-live')) {
              const amp = Math.max(1.2, Math.min(6.6, auraVal * 7.2));
              const ph = nowTs * 0.018;
              const y1 = (8 - Math.sin(ph) * amp).toFixed(1);
              const y2 = (8 + Math.sin(ph + 1.4) * amp).toFixed(1);
              const y3 = (8 - Math.sin(ph + 2.8) * amp).toFixed(1);
              const y4 = (8 + Math.sin(ph + 4.2) * amp * 0.85).toFixed(1);
              callWaveEl.setAttribute('d', `M0 8 Q8 ${y1}, 16 8 T32 8 Q40 ${y2}, 48 8 Q56 ${y3}, 64 ${y4}`);
            }

            for (let b = 0; b < waveBars.length; b++) {
              const bin = freqData[2 + b * 4] || 0;
              const scale = Math.max(0.18, Math.min(1.0, (bin / 190) * 1.15));
              waveBars[b].style.transform = `scaleY(${scale.toFixed(2)})`;
            }
            rafVoiceId = requestAnimationFrame(tickAudio);
          }
          rafVoiceId = requestAnimationFrame(tickAudio);

          src.onended = () => {
            if (myGen !== playGen) return;
            stopActiveVoiceNodes();
            finishSpeechNaturally();
          };
          src.start(0);
          return true;
        } catch (_err) {
          if (myGen !== playGen) return false;
        }
      }

      try {
        if (myGen !== playGen || !state.soundEnabled || state.dndEnabled || effectiveVol() <= 0.005) return false;
        stopActiveVoiceNodes();
        const aud = new Audio(`data:${activeMime};base64,${activeB64}`);
        aud.loop = false;
        aud.volume = effectiveVol();
        currentFallbackAudio = aud;
        isVoicePlaying = true;
        isVoiceLoading = false;
        setSoundboardPlayingKey(hasDynReq ? '' : key);
        voiceWave.classList.add('speaking');
        const brPlay2 = document.getElementById('btnReplay');
        if (brPlay2) { brPlay2.textContent = '■'; brPlay2.classList.add('active'); }
        // Stepwise natural conversational trajectory (1 & 2 dominate, 3 is brief peak)
        const pattern = [1, 2, 1, 2, 3, 2, 1, 0, 1, 2, 1, 0];
        let stepIdx = 0;
        fallbackLipTimer = setInterval(() => {
          if (!isVoicePlaying || myGen !== playGen) return;
          const lv = pattern[stepIdx % pattern.length];
          stepIdx += 1;
          applyMouthLevel(lv, restMouth, spec.mouthSet || null);
          waveBars.forEach((b) => { b.style.transform = `scaleY(${(0.22 + Math.random() * 0.65).toFixed(2)})`; });
        }, 95);
        aud.onended = () => {
          if (myGen !== playGen) return;
          stopActiveVoiceNodes();
          finishSpeechNaturally();
        };
        aud.onerror = () => {
          if (myGen !== playGen) return;
          stopActiveVoiceNodes();
          finishSpeechNaturally();
        };
        await aud.play();
        if (myGen !== playGen || !state.soundEnabled || state.dndEnabled) {
          try { aud.pause(); aud.src = ''; } catch (_e) {}
          if (currentFallbackAudio === aud) stopActiveVoiceNodes();
          return false;
        }
        return true;
      } catch (_e) {
        if (myGen === playGen) stopActiveVoiceNodes();
        return false;
      }
    } finally {
      if (myGen === playGen) isVoiceLoading = false;
    }
  }

