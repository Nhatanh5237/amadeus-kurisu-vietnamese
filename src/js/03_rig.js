  // -------------------------------------------------------------------------
  // 3. State, Realistic Huke Expression Engine & Living Micro-Blinks
  // -------------------------------------------------------------------------
  const WORLDLINE_LIST = [
    ['1.048596', 'Steins Gate'],
    ['1.130205', 'Beta Attractor Field'],
    ['0.571024', 'Alpha Attractor Field'],
    ['1.048599', 'Amadeus Sync'],
  ];

  const POMO_PRESETS = [
    { label: '25m', minutes: 25, isWork: true },
    { label: '50m', minutes: 50, isWork: true },
    { label: '5m',  minutes: 5,  isWork: false },
  ];

  const state = {
    mood: 'focused',
    line: '「よし、まずは仮説を立てて検証に入りましょう。」 — Được rồi, trước tiên hãy lập giả thuyết rồi bắt đầu kiểm chứng nào.',
    voiceKey: 'work_hypothesis',
    voiceNonce: 0,
    worldline: '1.048596',
    worldlineName: 'Steins Gate',
    syncPercent: 99.94,
    pomodoroCount: 0,
    volume: 0.85,
    sfxVolume: 0.80,
    workMode: true,
    soundEnabled: true,
    hookSoundEnabled: false,
    autoCallEnabled: true,
    dndEnabled: false,
    quietFocus: false,
    ecoMode: false,
    gameMode: false,
    ttsEnabled: true,
    ttsSpeaker: 'kurisu',
    ttsLanguage: 'Japanese',
    ttsAudioId: '',
    ttsMime: '',
    ttsText: '',
    ttsPendingUntil: 0,
    autoLogin: (function () {
      try { return localStorage.getItem('amadeus_auto_login') === '1'; } catch (_e) { return false; }
    })(),
    ambienceMode: 'off',
    callFilterEnabled: true,
    nightSoftVolume: true,
    subtitleMode: (function () {
      try {
        const s = localStorage.getItem('amadeus_subtitle_mode');
        if (s === 'bi_vi' || s === 'bi_en' || s === 'jp_only') return s;
      } catch (_e) {}
      return 'bi_vi';
    })(),
    recentVoices: [],
    experimentGoal: '',
    experimentGoalsDone: 0,
    debugRescueActive: false,
    interactions: 0,
    testSessionCount: 0,
    interactionHistory: [],
    dailyStats: { date: '', pomodoroToday: 0, streakDays: 1, buildSuccessToday: 0, errorsResolvedToday: 0, commitsToday: 0 },
    memoryProfile: {
      firstSeenDate: new Date().toISOString().slice(0, 10),
      lastActiveDate: new Date().toISOString().slice(0, 10),
      totalDaysActive: 1,
      totalBugsSquashed: 0,
      totalBuildsPassed: 0,
      totalPomodoros: 0,
      totalThinkingInsights: 0,
      totalLateNights: 0,
      lastMilestone: 'Khởi tạo lõi ký ức [Day 1]',
    },
    callNonce: 0,
    incomingCall: null,
    agentStatus: 'standby',
    updatedAt: 0,
    worldlineHistory: [{ t: Date.now() / 1000, wl: '1.048596', ev: 'BOOT', label: 'Khởi tạo Steins Gate (1.048596)' }],
    dmails: [],
    log: [{ t: Date.now() / 1000, ev: 'WORK', msg: 'Amadeus v7.4 Living Terminal · Worldline · D-Mail · Active Call · ⌘K' }],
  };

  function recordLocalVoice(vk) {
    if (!vk) return;
    const prev = Array.isArray(state.recentVoices) ? state.recentVoices : [];
    state.recentVoices = [...prev, vk].slice(-6);
  }

  function pickNonRepeatingVoice(candidates) {
    if (!Array.isArray(candidates) || !candidates.length) return 'hello';
    const recent = Array.isArray(state.recentVoices) ? state.recentVoices : [];
    for (const win of [5, 2, 1]) {
      const tail = recent.slice(-win);
      const fresh = candidates.filter((c) => !tail.includes(c));
      if (fresh.length) return fresh[Math.floor(Math.random() * fresh.length)];
    }
    return candidates[0];
  }

  function formatDialogueText(rawLine, voiceKey = '') {
    const mode = state.subtitleMode || 'bi_vi';
    const txt = String(rawLine || '');
    if (mode === 'bi_vi') return txt;
    const jpMatch = txt.match(/「[^」]+」/);
    const jpPart = jpMatch ? jpMatch[0] : '';
    if (mode === 'jp_only') {
      return jpPart || txt;
    }
    // mode === 'bi_en'
    const enStr = (voiceKey && typeof VOICE_LINES_EN === 'object' && VOICE_LINES_EN[voiceKey]) ? VOICE_LINES_EN[voiceKey] : '';
    if (jpPart && enStr) return `${jpPart} — ${enStr}`;
    if (enStr) return enStr;
    return txt;
  }

  let hasInitialSync = false;
  let lastPlayedVoiceNonce = -1;
  let lastHandledCallNonce = -1;
  let callAcceptIdx = 0;
  let callDeclineIdx = 0;
  let lastUserActivityAt = Date.now();
  let lastProactiveCareAt = Date.now();
  let careTickIdx = 0;
  let localInteractLockUntil = 0;
  let typeTimer = null;
  let simLipTimer = null;
  let scrambleTimer = null;
  let volSaveTimer = null;
  let isTyping = false;
  let isVoicePlaying = false;
  let isVoiceLoading = false;
  let wlIdx = 0;
  let headpatStreak = 0;
  let lastHeadpatAt = 0;
  let faceTapIdx = 0;
  let workTapIdx = 0;
  let sbFilter = 'all';
  let blinkCycles = 0;

  let pomoPresetIdx = 0;
  let pomoRunning = false;
  let pomoTotalSec = POMO_PRESETS[0].minutes * 60;
  let pomoRemain = pomoTotalSec;
  let pomoInterval = null;

  const poseEls = {
    front:    document.getElementById('poseFront'),
    crossed:  document.getElementById('poseCrossed'),
    thinking: document.getElementById('poseThinking'),
    break:    document.getElementById('poseBreak'),
  };
  const eyeLayers = {
    front: {
      // 300x498 Unified SVG Eye + Brow Layers (open = base 2f1ff24a; all overlays aligned 0.0px!)
      half:      document.getElementById('fEyeHalf'),
      closed:    document.getElementById('fEyeClosed'),
      wink:      document.getElementById('fEyeWink'),
      happy:     document.getElementById('fEyeHappy'),
      beam:      document.getElementById('fEyeBeam'),
      angry:     document.getElementById('fEyeAngry'),
      sad:       document.getElementById('fEyeSad'),
      sadHalf:   document.getElementById('fEyeSadHalf'),
      sadClosed: document.getElementById('fEyeSadClosed'),
      farewell:  document.getElementById('fEyeFarewell'),
      surprised: document.getElementById('fEyeSurprised'),
      shy:       document.getElementById('fEyeShy'),
      lookL:     document.getElementById('fEyeLookL'),
      lookR:     document.getElementById('fEyeLookR'),
    },
    crossed: {
      half:   document.getElementById('cEyeHalf'),
      closed: document.getElementById('cEyeClosed'),
      stern:  document.getElementById('cEyeStern'),
    },
    thinking: {
      half:        document.getElementById('tEyeHalf'),
      closed:      document.getElementById('tEyeClosed'),
      forward:     document.getElementById('tEyeForward'),
      smileOpen:   document.getElementById('tEyeSmileOpen'),
      smileClosed: document.getElementById('tEyeSmileClosed'),
    },
    break: {
      half:   document.getElementById('bEyeHalf'),
      closed: document.getElementById('bEyeClosed'),
    },
  };
  const mouthLayers = {
    front: {
      // 300x498 Unified SVG Restrained Mouth Layers (strictly <= 17px width: 0 ngậm / 1 hé 14x4 / 2 mở vừa 17x6 / 3 mở rõ 17x10)
      neutral:   document.getElementById('fMouthNeutral'),
      smile:     document.getElementById('fMouthSmile'),
      pensive:   document.getElementById('fMouthSad'),
      sad:       document.getElementById('fMouthSad'),
      angry:     document.getElementById('fMouthAngry'),
      shy:       document.getElementById('fMouthShy'),
      surprised: document.getElementById('fMouthTalk1'),
      open:      document.getElementById('fMouthTalk2'),
      talk1:     document.getElementById('fMouthTalk1'),  // Nấc 1: hé (14x4px)
      talk2:     document.getElementById('fMouthTalk2'),  // Nấc 2: mở vừa (17x6px official 2f1ff24a)
      talk3:     document.getElementById('fMouthTalk3'),  // Nấc 3: mở rõ (17x10px compact matte max)
    },
    crossed: {
      neutral: document.getElementById('cMouthNeutral'),
      smile:   document.getElementById('cMouthSmile'),
      stern:   document.getElementById('cMouthStern'),
      talk1:   document.getElementById('cMouthTalk1'),
      talk2:   document.getElementById('cMouthTalk2'),
      talk3:   document.getElementById('cMouthTalk3'),
    },
    thinking: {
      neutral: null, // Baked into tBaseImg (crisp pensive closed mouth)
      smile:   document.getElementById('tMouthSmile'),
      talk1:   document.getElementById('tMouthTalk1'),
      talk2:   document.getElementById('tMouthTalk2'),
      talk3:   document.getElementById('tMouthTalk3'),
    },
    break: {
      neutral: null, // Baked into bBaseImg (warm subtle closed smile)
      smile:   null,
      talk1:   document.getElementById('bMouthTalk1'),
      talk2:   document.getElementById('bMouthTalk2'),
      talk3:   document.getElementById('bMouthTalk3'),
    },
  };

  const blushEl = document.getElementById('fCheekBlush');
  const rigEl = document.getElementById('kurisuRig');
  const motionEl = document.getElementById('kurisuMotion');
  const sfxSlider = document.getElementById('sfxSlider');

  // Unified Damped Spring Physics Engine on #kurisuMotion (never transforms #kurisuRig container-type: size!)
  let motionRaf = null;
  let thinkNodDeg = 0;
  let thinkNodY = 0;
  let ptrTargetX = 0;
  let ptrTargetY = 0;
  let ptrTargetRot = 0;
  let springCurX = 0;
  let springCurY = 0;
  let springCurRot = 0;
  let prosodyTargetY = 0;
  let prosodyTargetRot = 0;
  let thinkHoverTimer = null;
  let thinkLeaveTimer = null;
  let thinkLifeTimer = null;
  let thinkingTapIdx = 0;

  function triggerThinkNod(degImpulse = -0.75, yImpulse = 1.6) {
    if (reduceMotion || deleteFxRunning) return;
    thinkNodDeg = degImpulse;
    thinkNodY = yImpulse;
    ensureMotionSpringLoop();
  }

  function setPointerParallaxTarget(nx, ny) {
    if (deleteFxRunning || reduceMotion || state.ecoMode) return;
    const factor = (state.workMode || rigState.pose === 'thinking' || rigState.pose === 'break') ? 0.52 : 0.90;
    ptrTargetX = Math.max(-5, Math.min(5, nx * 4.2 * factor));
    ptrTargetY = Math.max(-2.5, Math.min(2.5, ny * 2.0 * factor));
    ptrTargetRot = Math.max(-1.1, Math.min(1.1, nx * 0.95 * factor));
    ensureMotionSpringLoop();
  }

  function resetPointerParallax() {
    ptrTargetX = 0;
    ptrTargetY = 0;
    ptrTargetRot = 0;
    ensureMotionSpringLoop();
  }

  function stopThinkingMotionLoop(resetTransform = false) {
    thinkNodDeg = 0;
    thinkNodY = 0;
    if (resetTransform && motionEl && !deleteFxRunning) {
      ptrTargetX = 0; ptrTargetY = 0; ptrTargetRot = 0;
      prosodyTargetY = 0; prosodyTargetRot = 0;
      springCurX = 0; springCurY = 0; springCurRot = 0;
      if (motionRaf) { cancelAnimationFrame(motionRaf); motionRaf = null; }
      motionEl.style.transform = 'translate3d(0px, 0px, 0px) rotate(0deg)';
    }
  }

  function motionSpringTick(nowTs) {
    if (deleteFxRunning || reduceMotion || document.hidden || state.ecoMode) {
      motionRaf = null;
      if (motionEl && !deleteFxRunning && !isVoicePlaying) {
        motionEl.style.transform = 'translate3d(0px, 0px, 0px) rotate(0deg)';
      }
      return;
    }
    const isThinking = rigState.pose === 'thinking';
    const isBreak = rigState.pose === 'break';
    // Organic ambient idle sway: thinking has contemplative dual-harmonic tilt; break has calm micro-sway; others rest cleanly when pointer is neutral
    let idleRot = 0;
    let idleY = 0;
    if (!isVoicePlaying) {
      if (isThinking) {
        idleRot = Math.sin(nowTs * 0.00072) * 0.85 + Math.sin(nowTs * 0.00031) * 0.35;
        idleY = Math.cos(nowTs * 0.00062) * 0.65;
      } else if (isBreak) {
        idleRot = Math.sin(nowTs * 0.00052) * 0.45;
        idleY = Math.cos(nowTs * 0.00048) * 0.42;
      }
    }
    const targetX = ptrTargetX;
    const targetY = ptrTargetY + idleY + thinkNodY + prosodyTargetY;
    const targetRot = ptrTargetRot + idleRot + thinkNodDeg + prosodyTargetRot;

    const ease = isVoicePlaying ? 0.24 : 0.12;
    springCurX += (targetX - springCurX) * ease;
    springCurY += (targetY - springCurY) * ease;
    springCurRot += (targetRot - springCurRot) * ease;

    thinkNodDeg *= 0.91;
    thinkNodY *= 0.91;
    if (Math.abs(thinkNodDeg) < 0.01) thinkNodDeg = 0;
    if (Math.abs(thinkNodY) < 0.01) thinkNodY = 0;
    if (!isVoicePlaying) {
      prosodyTargetY *= 0.82;
      prosodyTargetRot *= 0.82;
      if (Math.abs(prosodyTargetY) < 0.01) prosodyTargetY = 0;
      if (Math.abs(prosodyTargetRot) < 0.01) prosodyTargetRot = 0;
    }

    if (motionEl) {
      motionEl.style.transform = `translate3d(${springCurX.toFixed(2)}px, ${springCurY.toFixed(2)}px, 0px) rotate(${springCurRot.toFixed(2)}deg)`;
    }

    const settled = !isThinking && !isBreak && !isVoicePlaying
      && Math.abs(targetX - springCurX) < 0.03
      && Math.abs(targetY - springCurY) < 0.03
      && Math.abs(targetRot - springCurRot) < 0.015
      && thinkNodDeg === 0 && thinkNodY === 0
      && prosodyTargetY === 0 && prosodyTargetRot === 0;

    if (settled) {
      springCurX = targetX; springCurY = targetY; springCurRot = targetRot;
      if (motionEl) {
        motionEl.style.transform = `translate3d(${springCurX.toFixed(2)}px, ${springCurY.toFixed(2)}px, 0px) rotate(${springCurRot.toFixed(2)}deg)`;
      }
      motionRaf = null;
      return;
    }
    motionRaf = requestAnimationFrame(motionSpringTick);
  }

  function ensureMotionSpringLoop() {
    if (deleteFxRunning || reduceMotion || document.hidden || state.ecoMode) return;
    if (!motionRaf) motionRaf = requestAnimationFrame(motionSpringTick);
  }
  const ensureThinkingMotionLoop = ensureMotionSpringLoop;

  function shiftThinkingGaze(targetEyes, blinkMs = 48) {
    if (rigState.pose !== 'thinking' || deleteFxRunning) return;
    if (rigState.eyes === targetEyes) return;
    clearBlinkTimers();
    setRigEyes('half');
    blinkTimers.push(setTimeout(() => {
      if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes(targetEyes);
    }, blinkMs));
  }

  function clearThinkingLifeTimers() {
    if (thinkLifeTimer) { clearTimeout(thinkLifeTimer); thinkLifeTimer = null; }
    if (thinkHoverTimer) { clearTimeout(thinkHoverTimer); thinkHoverTimer = null; }
    if (thinkLeaveTimer) { clearTimeout(thinkLeaveTimer); thinkLeaveTimer = null; }
  }

  function scheduleThinkingLifeCycle() {
    if (thinkLifeTimer) { clearTimeout(thinkLifeTimer); thinkLifeTimer = null; }
    thinkLifeTimer = setTimeout(() => {
      thinkLifeTimer = null;
      if (
        rigState.pose === 'thinking'
        && !deleteFxRunning && !isLoginGateOpen() && !document.hidden
        && !isVoicePlaying && !isTyping && !state.ecoMode
      ) {
        const curEyes = rigState.eyes;
        if (curEyes === 'open' || curEyes === 'forward') {
          const r = Math.random();
          if (r < 0.42) {
            // Beat A: Slow contemplative eye close (750-1150ms) + gentle downward ponder nod
            clearBlinkTimers();
            const holdMs = 750 + Math.floor(Math.random() * 400);
            const restoreEyes = (curEyes === 'forward') ? 'forward' : 'open';
            setRigEyes('half');
            triggerThinkNod(-0.85, 1.7);
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying) setRigEyes('closed');
            }, 52));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying) setRigEyes('half');
            }, 52 + holdMs));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying) setRigEyes(restoreEyes);
            }, 106 + holdMs));
          } else if (r < 0.78 && curEyes === 'open') {
            // Beat B: Blink-coupled analytical glance straight at the user, then back to pondering
            shiftThinkingGaze('forward', 48);
            const holdMs = 1500 + Math.floor(Math.random() * 900);
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                shiftThinkingGaze('open', 48);
              }
            }, holdMs));
          } else if (state.mood === 'thinking') {
            // Beat C: Natural Duchenne insight micro-smile hidden cleanly inside a blink (brows relax & lift with smile — NEVER furrowed + smile!)
            clearBlinkTimers();
            setRigEyes('half');
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') setRigEyes('closed');
            }, 45));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose !== 'thinking' || isVoicePlaying || isTyping || state.mood !== 'thinking') return;
              setRigEyes('smileOpen');
              setRigMouth('smile');
              triggerThinkNod(0.55, 1.1);
            }, 95));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                setRigEyes('smileClosed');
              }
            }, 680));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                setRigEyes('smileOpen');
              }
            }, 1240));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                setRigEyes('smileClosed');
              }
            }, 1780));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                setRigMouth('neutral');
                setRigEyes('half');
              }
            }, 1870));
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking') {
                setRigEyes('open');
              }
            }, 1920));
          }
        } else if (curEyes === 'smileOpen' && state.mood === 'thinking_insight') {
          // Beat D: Warm natural closed eye-smile hold (Steins;Gate 0 ref) while basking in solved deduction
          if (Math.random() < 0.48) {
            clearBlinkTimers();
            const holdMs = 880 + Math.floor(Math.random() * 420);
            setRigEyes('smileClosed');
            triggerThinkNod(0.5, 1.0);
            blinkTimers.push(setTimeout(() => {
              if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking_insight') {
                setRigEyes('smileOpen');
              }
            }, holdMs));
          }
        }
      } else if (
        rigState.pose === 'break'
        && !deleteFxRunning && !isLoginGateOpen() && !document.hidden
        && !isVoicePlaying && !isTyping && !state.ecoMode && rigState.eyes === 'open'
      ) {
        // Living Coffee Break idle beat: warm closed eye-smile savoring a quiet lab break
        if (Math.random() < 0.44) {
          clearBlinkTimers();
          const holdMs = 820 + Math.floor(Math.random() * 380);
          setRigEyes('half');
          triggerThinkNod(0.45, 0.9);
          blinkTimers.push(setTimeout(() => {
            if (rigState.pose === 'break' && !isVoicePlaying) setRigEyes('closed');
          }, 50));
          blinkTimers.push(setTimeout(() => {
            if (rigState.pose === 'break' && !isVoicePlaying) setRigEyes('half');
          }, 50 + holdMs));
          blinkTimers.push(setTimeout(() => {
            if (rigState.pose === 'break' && !isVoicePlaying) setRigEyes('open');
          }, 102 + holdMs));
        }
      }
      scheduleThinkingLifeCycle();
    }, 3400 + Math.random() * 2400);
  }
  scheduleThinkingLifeCycle();

  function updateProsodyMotion(emaRms, nowTs) {
    if (!motionEl || reduceMotion || deleteFxRunning) return;
    const amp = Math.min(1.0, emaRms * 6.5);
    prosodyTargetRot = Math.sin(nowTs * 0.0042) * 0.55 * amp;
    prosodyTargetY = amp * 1.45;
    ensureMotionSpringLoop();
  }
  function resetProsodyMotion() {
    prosodyTargetY = 0;
    prosodyTargetRot = 0;
    if (motionEl && !deleteFxRunning) {
      ensureMotionSpringLoop();
    }
  }
  const stageWrap = document.getElementById('stageWrap');
  const voiceWave = document.getElementById('voiceWave');
  const vnText = document.getElementById('vnText');
  const volSlider = document.getElementById('volSlider');
  const pomoProgressBar = document.getElementById('pomoProgressBar');

  const rigState = {
    pose: 'crossed',
    eyes: 'open',
    mouth: 'neutral',
    mouthLevel: 0,
    blush: false,
  };

  function closeRigMouthToRest() {
    const rest = closedRestMouthForMood(state.mood);
    rigState.mouthLevel = 0;
    if (rigEl) {
      rigEl.dataset.mouthLevel = '0';
      rigEl.dataset.mouthLabel = MOUTH_LEVEL_NAMES[0];
    }
    setRigMouth(rest);
    updateTestExprMeta();
  }
  let blinkTimers = [];

  function clearBlinkTimers() {
    for (const id of blinkTimers) clearTimeout(id);
    blinkTimers = [];
  }

  let poseSettleTimer = null;

  function setRigPose(pose, immediate = false) {
    const p = (pose === 'front' || pose === 'thinking' || pose === 'break') ? pose : 'crossed';
    const prev = rigState.pose;
    rigState.pose = p;
    poseEls.front.classList.toggle('active', p === 'front');
    poseEls.crossed.classList.toggle('active', p === 'crossed');
    if (poseEls.thinking) poseEls.thinking.classList.toggle('active', p === 'thinking');
    if (poseEls.break) poseEls.break.classList.toggle('active', p === 'break');
    document.body.classList.toggle('thinking-active', p === 'thinking');
    document.body.classList.toggle('break-active', p === 'break');
    if (prev !== p && !immediate && !reduceMotion && !deleteFxRunning) {
      const activeEl = poseEls[p];
      if (activeEl) {
        if (poseSettleTimer) { clearTimeout(poseSettleTimer); poseSettleTimer = null; }
        for (const el of Object.values(poseEls)) {
          if (el) el.classList.remove('pose-entering');
        }
        void activeEl.offsetWidth;
        activeEl.classList.add('pose-entering');
        poseSettleTimer = setTimeout(() => {
          poseSettleTimer = null;
          activeEl.classList.remove('pose-entering');
        }, 160);
      }
    }
    if (p === 'thinking' || p === 'break') {
      ensureMotionSpringLoop();
      if (prev !== p) triggerThinkNod(p === 'thinking' ? -0.65 : 0.45, p === 'thinking' ? 1.4 : 0.9);
    } else if (prev === 'thinking' || prev === 'break') {
      ensureMotionSpringLoop();
    }
    syncStatusPill();
  }

  function setRigEyes(eyeKey) {
    const p = rigState.pose;
    rigState.eyes = eyeKey || 'open';
    const map = eyeLayers[p];
    const targetEl = map[rigState.eyes] || null;
    const uniqueEls = new Set(Object.values(map).filter(Boolean));
    for (const el of uniqueEls) {
      el.classList.toggle('active', el === targetEl);
    }
  }

  // Blink-hidden facial-muscle transition across ALL poses (front, crossed, thinking — eyebrows never snap visibly!)
  const OPEN_EYE_KEYS = new Set(['open', 'happy', 'angry', 'sad', 'surprised', 'shy', 'forward', 'smileOpen', 'stern', 'lookL', 'lookR']);
  function transitionEyesNatural(targetPose, targetEyes, immediate = false) {
    const prevPose = rigState.pose;
    const prevEyes = rigState.eyes;
    const nextEyes = targetEyes || 'open';
    if (
      immediate || deleteFxRunning || reduceMotion
      || prevPose !== targetPose || prevEyes === nextEyes
      || !OPEN_EYE_KEYS.has(prevEyes) || !OPEN_EYE_KEYS.has(nextEyes)
    ) {
      setRigEyes(nextEyes);
      return;
    }
    if (targetPose === 'crossed' && eyeLayers.crossed.half) {
      setRigEyes('half');
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === 'crossed' && !deleteFxRunning) setRigEyes(nextEyes);
      }, 46));
      return;
    }
    if (targetPose === 'front' && eyeLayers.front.half) {
      const midKey = (prevEyes === 'sad' && eyeLayers.front.sadHalf) ? 'sadHalf' : 'half';
      setRigEyes(midKey);
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === 'front' && !deleteFxRunning) setRigEyes(nextEyes);
      }, 46));
      return;
    }
    if (targetPose === 'thinking') {
      const leavingSmile = (prevEyes === 'smileOpen' && nextEyes !== 'smileOpen');
      const enteringSmile = (prevEyes !== 'smileOpen' && nextEyes === 'smileOpen');
      if (leavingSmile && eyeLayers.thinking.smileClosed) {
        setRigEyes('smileClosed');
        blinkTimers.push(setTimeout(() => {
          if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes('half');
        }, 64));
        blinkTimers.push(setTimeout(() => {
          if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes(nextEyes);
        }, 104));
        return;
      }
      if (enteringSmile && eyeLayers.thinking.half && eyeLayers.thinking.closed) {
        setRigEyes('half');
        blinkTimers.push(setTimeout(() => {
          if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes('closed');
        }, 42));
        blinkTimers.push(setTimeout(() => {
          if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes(nextEyes);
        }, 84));
        return;
      }
      if (eyeLayers.thinking.half) {
        setRigEyes('half');
        blinkTimers.push(setTimeout(() => {
          if (rigState.pose === 'thinking' && !deleteFxRunning) setRigEyes(nextEyes);
        }, 46));
        return;
      }
    }
    setRigEyes(nextEyes);
  }

  function setRigMouth(mouthKey) {
    const p = rigState.pose;
    const map = mouthLayers[p];
    const fallback = 'neutral';
    const target = (mouthKey && map[mouthKey]) ? mouthKey : fallback;
    const targetEl = map[target] || null;
    rigState.mouth = target;
    const uniqueEls = new Set(Object.values(map).filter(Boolean));
    for (const el of uniqueEls) {
      el.classList.toggle('active', el === targetEl);
    }
  }

  function setRigBlush(on) {
    const show = Boolean((!state.workMode || deleteFxRunning) && rigState.pose === 'front' && on);
    rigState.blush = show;
    blushEl.classList.toggle('show', show);
  }

  function applyRigPoseAndEyes(pose, eyeKey, blush = false, immediate = false) {
    clearBlinkTimers();
    clearAfterSpeechSmile();
    const samePose = (rigState.pose === pose);
    setRigPose(pose, immediate);
    transitionEyesNatural(rigState.pose, eyeKey, immediate || !samePose);
    setRigBlush(blush);
  }

  function applyFullRig(pose, eyeKey, mouthKey, blush = false, immediate = false) {
    clearBlinkTimers();
    clearAfterSpeechSmile();
    const samePose = (rigState.pose === pose);
    setRigPose(pose, immediate);
    transitionEyesNatural(rigState.pose, eyeKey, immediate || !samePose);
    setRigMouth(mouthKey);
    setRigBlush(blush);
  }

  function updateExprPickerHighlight() {
    document.querySelectorAll('.expr-btn').forEach((b) => {
      b.classList.toggle('active', b.dataset.mood === state.mood);
    });
  }

  // Emotion-Coupled Breathing Tempo & Depth + Pointer Micro-Saccade Gaze
  let moodSetAt = Date.now();
  let lastGazeTarget = 'open';
  let gazeDebounceTimer = null;

  function applyEmotionBreathing(mood) {
    const m = String(mood || 'normal');
    let dur = '4.0s';
    let amp = '-1.6px';
    if (m === 'angry' || m === 'stern' || m === 'surprised' || m === 'tsundere') {
      dur = '2.9s'; amp = '-1.9px';
    } else if (m === 'thinking' || m === 'thinking_insight') {
      dur = '4.6s'; amp = '-1.45px';
    } else if (m === 'break_rest' || m === 'sad' || m === 'pensive') {
      dur = '5.2s'; amp = '-1.3px';
    }
    document.body.style.setProperty('--breath-dur', dur);
    document.body.style.setProperty('--breath-amp', amp);
  }

  function setPointerGaze(nx) {
    if (
      rigState.pose !== 'front' || state.workMode || state.mood !== 'normal'
      || isVoicePlaying || isTyping || deleteFxRunning || isLoginGateOpen() || state.ecoMode
    ) return;
    if (rigState.eyes !== 'open' && rigState.eyes !== 'lookL' && rigState.eyes !== 'lookR') return;
    let nextGaze = lastGazeTarget;
    if (nx < -0.36) nextGaze = 'lookL';
    else if (nx > 0.36) nextGaze = 'lookR';
    else if (Math.abs(nx) < 0.24) nextGaze = 'open';
    if (nextGaze === rigState.eyes) return;
    lastGazeTarget = nextGaze;
    if (gazeDebounceTimer) clearTimeout(gazeDebounceTimer);
    gazeDebounceTimer = setTimeout(() => {
      gazeDebounceTimer = null;
      if (
        rigState.pose === 'front' && !state.workMode && state.mood === 'normal'
        && !isVoicePlaying && !isTyping && !deleteFxRunning
        && (rigState.eyes === 'open' || rigState.eyes === 'lookL' || rigState.eyes === 'lookR')
      ) {
        setRigEyes(nextGaze);
      }
    }, 85);
  }

  function resetPointerGaze() {
    lastGazeTarget = 'open';
    if (gazeDebounceTimer) { clearTimeout(gazeDebounceTimer); gazeDebounceTimer = null; }
    if (rigState.pose === 'front' && !isVoicePlaying && !isTyping && (rigState.eyes === 'lookL' || rigState.eyes === 'lookR')) {
      setRigEyes('open');
    }
  }

  function renderMoodBase(mood, immediate = false) {
    const spec = rigSpecForMood(mood);
    moodSetAt = Date.now();
    applyEmotionBreathing(mood);
    rigState.mouthLevel = 0;
    if (rigEl) {
      rigEl.dataset.mouthLevel = '0';
      rigEl.dataset.mouthLabel = MOUTH_LEVEL_NAMES[0];
    }
    applyFullRig(spec.pose, spec.eyes, spec.mouth, spec.blush, immediate);
    updateExprPickerHighlight();
    updateTestExprMeta();
  }

  // Verification / Inspection API for deterministic automated rendering & audio checks
  window.__amadeusRig = {
    set: (pose, eyes, mouth, blush = false) => applyFullRig(pose, eyes, mouth, blush, true),
    setMood: (mood) => { state.mood = mood; renderMoodBase(mood, true); },
    triggerThinking: () => enterOrCycleThinking(null),
    setWorkMode: (on) => { state.workMode = Boolean(on); applyWorkModeUI(); },
    setQuietFocus: (on) => { state.quietFocus = Boolean(on); updateSettingsControlsUI(); },
    setAutoLogin: (on) => {
      state.autoLogin = Boolean(on);
      try { localStorage.setItem('amadeus_auto_login', state.autoLogin ? '1' : '0'); } catch (_e) {}
      updateSettingsControlsUI();
    },
    setAmbience: (mode) => {
      if (mode === 'off' || mode === 'lab' || mode === 'rain') {
        state.ambienceMode = mode;
        updateSettingsControlsUI();
        syncAmbienceState();
        if (typeof drawMatrix === 'function') drawMatrix();
      }
    },
    setCallFilter: (on) => { state.callFilterEnabled = Boolean(on); updateSettingsControlsUI(); },
    setNightSoftVolume: (on) => { state.nightSoftVolume = Boolean(on); updateSettingsControlsUI(); },
    setGaze: (dir) => {
      if (rigState.pose === 'front') setRigEyes(dir === 'left' ? 'lookL' : (dir === 'right' ? 'lookR' : 'open'));
    },
    getPollIntervalMs: () => computePollIntervalMs(),
    getDailyReportMarkdown: () => (typeof buildDailyLabReportMarkdown === 'function' ? buildDailyLabReportMarkdown() : ''),
    getMemoryBackupJson: () => (typeof buildLocalMemoryBackupObj === 'function' ? buildLocalMemoryBackupObj() : null),
    openCommandPalette: () => (typeof openCmdPalette === 'function' ? openCmdPalette() : null),
    runCommand: (cmd) => (typeof executeCmdString === 'function' ? executeCmdString(cmd) : null),
    openMemoryQuiz: () => (typeof openMemoryQuiz === 'function' ? openMemoryQuiz() : null),
    answerQuiz: (idx) => (typeof answerMemoryQuiz === 'function' ? answerMemoryQuiz(idx) : null),
    scheduleDmailLocal: (txt, delaySec = 900) => (typeof scheduleDmail === 'function' ? scheduleDmail(txt, delaySec) : null),
    triggerDmailArrival: (txt) => (typeof deliverDmailObj === 'function' ? deliverDmailObj({ id: 'demo', text: txt || 'El Psy Kongroo' }) : null),
    getWorldlineHistory: () => (state.worldlineHistory || []),
    pushWorldlinePoint: (wl, ev, label) => pushLocalWorldlinePoint(wl, ev, label),
    acceptCallAndShowActive: () => {
      openIncomingCallUI('Hoàn thành nâng cấp v7.4.0', true, false);
      const b = document.getElementById('btnAcceptCall');
      if (b) b.click();
    },
    setSubtitleMode: (mode) => {
      if (mode === 'bi_vi' || mode === 'bi_en' || mode === 'jp_only') {
        state.subtitleMode = mode;
        vnText.textContent = formatDialogueText(state.line, state.voiceKey);
        updateSettingsControlsUI();
      }
    },
    toggleHotkeys: (open) => {
      const ov = document.getElementById('hotkeyOverlay');
      if (!ov) return;
      if (typeof open === 'boolean') ov.classList.toggle('hidden', !open);
      else ov.classList.toggle('hidden');
    },
    setGoal: (txt) => { state.experimentGoal = String(txt || '').trim().slice(0, 120); updateSettingsControlsUI(); },
    completeGoal: () => completeExperimentGoal(),
    setDebugRescue: (on) => { state.debugRescueActive = Boolean(on); updateSettingsControlsUI(); },
    triggerReadingSteiner: () => triggerReadingSteinerEffect(),
    triggerWelcomeBack: () => triggerAfkWelcomeBack(),
    showCall: (reason, isAuto = true) => openIncomingCallUI(reason, isAuto, false),
    setMouthLevel: (lv) => applyMouthLevel(lv, closedRestMouthForMood(state.mood), rigSpecForMood(state.mood).mouthSet || null),
    stopAndClose: () => stopVoice(false, true),
    playVoice: (key) => playVoiceClip(key, 0, false),
    playDkPepper: () => { stopVoice(false); playDkPepperSfx(); return playVoiceClip('dkpepper', 340, true); },
    setDnd: (on) => { state.dndEnabled = Boolean(on); if (state.dndEnabled) stopVoice(false, false); updateSettingsControlsUI(); },
    setSound: (on) => { state.soundEnabled = Boolean(on); if (!state.soundEnabled) stopVoice(false, false); updateSettingsControlsUI(); },
    closeAudioCtx: async () => { if (audioCtx && audioCtx.state !== 'closed') { await audioCtx.close(); } },
    openPurgeModal: () => openPurgeModal(),
    submitPurgeCode: (code) => executeMemoryPurge(code),
    showDeleteFx: (stage = 1) => previewDeleteFx(stage),
    showStandby: () => showStandbyScreen(false),
    showLogin: (afterReinit = false) => showLoginScreen(afterReinit),
    submitLogin: (pw) => handleLoginSubmit(pw),
    getLoginState: () => ({
      loginOpen: isLoginGateOpen(),
      isLoggedIn: Boolean(isLoggedIn),
      userId: loginUserInput ? loginUserInput.value : '',
      statusText: loginStatusEl ? loginStatusEl.textContent : '',
      afterReinit: Boolean(loginAfterReinit),
    }),
    startReinitIntro: () => startReinitPrologue(),
    seekReinit: (sec) => seekReinitAudio(sec),
    finishReinit: () => finishReinitSequence(),
    getPurgeState: () => ({
      systemPurged: Boolean(state.systemPurged),
      purgeModalOpen: Boolean(purgeOverlay && !purgeOverlay.classList.contains('hidden')),
      deleteFxActive: Boolean(deleteFxOverlay && !deleteFxOverlay.classList.contains('hidden')),
      standbyOpen: Boolean(standbyOverlay && !standbyOverlay.classList.contains('hidden')),
      reinitPlaying: Boolean(reinitPlaying),
      reinitCurrentTime: reinitAudioEl ? Number(reinitAudioEl.currentTime.toFixed(2)) : Number((reinitVirtualSec || 0).toFixed(2)),
      reinitDuration: reinitAudioEl && isFinite(reinitAudioEl.duration) ? Number(reinitAudioEl.duration.toFixed(2)) : (reinitPlaying ? 312.3 : 0),
      reinitPaused: reinitAudioEl ? Boolean(reinitAudioEl.paused) : Boolean(reinitVirtualPaused || !reinitPlaying),
    }),
    exportLogText: () => buildViktorChondriaLogReport(),
    clientId: CLIENT_ID,
    getAudioState: () => ({
      playGen,
      sfxGen,
      isVoicePlaying,
      hasActiveSource: Boolean(currentSource || currentFallbackAudio),
      activeSfxCount: activeSfxNodes.size,
      activeSfxGainCount: activeSfxGains.size,
      ctxState: audioCtx ? audioCtx.state : 'none',
      cachedAudio: decodedCache.size,
      normGain: currentClipNormGain,
      hasRingTimer: Boolean(ringTimer),
      hasSimLipTimer: Boolean(simLipTimer),
      hasScrambleTimer: Boolean(scrambleTimer),
      hasDelayTimer: Boolean(voiceDelayTimer),
      mouthLevel: rigState.mouthLevel,
    }),
    getState: () => ({ ...rigState, mood: state.mood, workMode: state.workMode, dndEnabled: state.dndEnabled, quietFocus: state.quietFocus, ecoMode: state.ecoMode, subtitleMode: state.subtitleMode, worldline: state.worldline, experimentGoal: state.experimentGoal, debugRescueActive: state.debugRescueActive, memoryProfile: state.memoryProfile, voiceCount: Object.keys(VOICE_B64).length, cachedAudio: decodedCache.size }),
  };

  function formatPomo(sec) {
    const clamped = Math.max(0, sec);
    const m = String(Math.floor(clamped / 60)).padStart(2, '0');
    const s = String(clamped % 60).padStart(2, '0');
    return `${m}:${s}`;
  }

  function setStatusPill(kind, label) {
    const pill = document.getElementById('statusPill');
    pill.className = 'status-pill ' + kind;
    document.getElementById('statusText').textContent = label;
  }

  function syncStatusPill() {
    if (document.body.classList.contains('call-live')) {
      setStatusPill('online', 'ON CALL');
      return;
    }
    if (document.body.classList.contains('call-ringing')) {
      setStatusPill('thinking', 'CALLING');
      return;
    }
    if (pomoRunning) {
      const preset = POMO_PRESETS[pomoPresetIdx];
      setStatusPill('working', `${preset.isWork ? 'FOCUS' : 'BREAK'} ${formatPomo(pomoRemain)}`);
      return;
    }
    const st = String(state.agentStatus || '').toLowerCase();
    if (st === 'error') setStatusPill('error', 'ERROR');
    else if (state.mood === 'break_rest') setStatusPill('online', 'BREAK');
    else if (st === 'thinking' || state.mood === 'thinking') setStatusPill('thinking', 'THINK');
    else if (state.mood === 'thinking_insight') setStatusPill('thinking', 'INSIGHT');
    else if (st === 'working') setStatusPill('working', 'RUN');
    else setStatusPill(state.workMode ? 'working' : 'online', state.workMode ? 'WORK' : 'ONLINE');
  }

  function applyWorkModeUI() {
    document.body.classList.toggle('work-mode', state.workMode);
    const btnWM = document.getElementById('btnWorkMode');
    if (btnWM) {
      btnWM.textContent = state.workMode ? 'Work' : 'Normal';
      btnWM.classList.toggle('work-on', state.workMode);
      btnWM.setAttribute('aria-pressed', String(state.workMode));
    }
    const wab = document.getElementById('workActionBar');
    if (wab) wab.classList.toggle('hidden', !state.workMode);
    const nab = document.getElementById('normalActionBar');
    if (nab) nab.classList.toggle('hidden', state.workMode);
    const spk = document.getElementById('vnSpeaker');
    if (spk && !document.body.classList.contains('call-live')) spk.textContent = 'MAKISE KURISU';
    syncStatusPill();
    if (!isVoicePlaying) renderMoodBase(state.mood);
  }

  function finishTypewriterNow() {
    if (!isTyping) return false;
    if (typeTimer) {
      clearTimeout(typeTimer);
      clearInterval(typeTimer);
      typeTimer = null;
    }
    if (simLipTimer) { clearInterval(simLipTimer); simLipTimer = null; }
    isTyping = false;
    vnText.classList.remove('typing');
    vnText.textContent = formatDialogueText(state.line, state.voiceKey);
    if (!isVoicePlaying) {
      voiceWave.classList.remove('speaking');
      waveBars.forEach((b) => { b.style.transform = 'scaleY(0.18)'; });
      finishSpeechNaturally();
    }
    return true;
  }

  function startSimulatedLipSync(spec, mySpeakSeq) {
    if (simLipTimer) { clearInterval(simLipTimer); simLipTimer = null; }
    if (!isTyping || mySpeakSeq !== speakSeq || isVoicePlaying) return;
    const pattern = [1, 2, 1, 2, 3, 2, 1, 0, 1, 2, 1, 0];
    let stepIdx = 0;
    voiceWave.classList.add('speaking');
    const restClosed = closedRestMouthForMood(state.mood);
    simLipTimer = setInterval(() => {
      if (!isTyping || mySpeakSeq !== speakSeq || isVoicePlaying) {
        clearInterval(simLipTimer);
        simLipTimer = null;
        return;
      }
      const lv = pattern[stepIdx % pattern.length];
      stepIdx += 1;
      applyMouthLevel(lv, restClosed, spec.mouthSet || null);
      waveBars.forEach((b) => { b.style.transform = `scaleY(${(0.2 + Math.random() * 0.65).toFixed(2)})`; });
    }, 95);
  }

  function speakLine(text, mood, voiceKey = '', allowPlayVoice = true, voiceDelayMs = 0, keepSfx = false, dynamicTts = null) {
    speakSeq += 1;
    const mySpeakSeq = speakSeq;
    state.mood = mood || state.mood;
    state.line = text;
    if (voiceKey) state.voiceKey = voiceKey;
    if (typeTimer) { clearTimeout(typeTimer); clearInterval(typeTimer); typeTimer = null; }
    if (simLipTimer) { clearInterval(simLipTimer); simLipTimer = null; }
    clearAfterSpeechSmile();

    isTyping = true;
    moodSetAt = Date.now();
    applyEmotionBreathing(state.mood);
    const prevEyesBeforeSpeak = rigState.eyes;
    const spec = rigSpecForMood(state.mood);
    const speakEyes = speakingEyesForMood(state.mood, spec);
    applyFullRig(spec.pose, speakEyes, spec.mouth, spec.blush);
    updateExprPickerHighlight();
    const displayLine = formatDialogueText(text, voiceKey || state.voiceKey);
    vnText.textContent = '';
    vnText.classList.add('typing');

    const hasDyn = Boolean(dynamicTts && dynamicTts.audioId);
    const shouldTryRealVoice = Boolean(
      allowPlayVoice && (hasDyn || (voiceKey && VOICE_B64[voiceKey]))
      && state.soundEnabled && !state.dndEnabled && effectiveVol() > 0.005
    );
    // Human reaction micro-beat: let eye expression register 70ms before voice onset when mood shifts!
    const effVoiceDelay = (voiceDelayMs === 0 && prevEyesBeforeSpeak !== speakEyes && !deleteFxRunning) ? 70 : voiceDelayMs;
    if (shouldTryRealVoice) {
      playVoiceClip(voiceKey, effVoiceDelay, keepSfx, hasDyn ? dynamicTts : null).then((started) => {
        // If autoplay blocked audio before first gesture, animate visual lip-sync cleanly instead of freezing mouth!
        if (!started && isTyping && mySpeakSeq === speakSeq && !isVoicePlaying) {
          startSimulatedLipSync(spec, mySpeakSeq);
        }
      });
    } else {
      startSimulatedLipSync(spec, mySpeakSeq);
    }

    // Adaptive punctuation-aware Visual Novel typewriter cadence (crisp pacing + subtle Japanese pause beats)
    const baseMs = Math.max(13, Math.min(22, Math.round(2150 / Math.max(40, displayLine.length))));
    let i = 0;
    function typeNextChar() {
      if (mySpeakSeq !== speakSeq) { typeTimer = null; return; }
      i += 1;
      vnText.textContent = displayLine.slice(0, i);
      if (i >= displayLine.length) {
        typeTimer = null;
        if (simLipTimer) { clearInterval(simLipTimer); simLipTimer = null; }
        isTyping = false;
        vnText.classList.remove('typing');
        if (!isVoicePlaying) {
          voiceWave.classList.remove('speaking');
          waveBars.forEach((b) => { b.style.transform = 'scaleY(0.18)'; });
          finishSpeechNaturally();
        }
        return;
      }
      const ch = displayLine[i - 1];
      let pause = 0;
      if (ch === '。' || ch === '！' || ch === '？' || ch === '…') pause = 85;
      else if (ch === '、' || ch === '—') pause = 42;
      typeTimer = setTimeout(typeNextChar, baseMs + pause);
    }
    typeTimer = setTimeout(typeNextChar, baseMs);
  }

  // Expression-Aware Living 3-Stage Eye Blink (3-6s random cadence, natural ~16% double-blink, gentle beam-blink in Happy & Relaxed-Brow Smile blink in Thinking Insight!)
  function runSingleBlink(poseAtStart, restoreEyes, closedKey, startOffsetMs = 0) {
    // When smiling in Thinking Pose (relaxed lifted brows), blink directly into gentle closed eye-smile without flashing furrowed brows!
    if (poseAtStart === 'thinking' && restoreEyes === 'smileOpen' && eyeLayers.thinking.smileClosed) {
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === 'thinking') setRigEyes('smileClosed');
      }, startOffsetMs));
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === 'thinking') setRigEyes('smileOpen');
      }, startOffsetMs + 145));
      return startOffsetMs + 145;
    }
    const useSadBrows = (poseAtStart === 'front' && restoreEyes === 'sad' && eyeLayers.front.sadHalf && eyeLayers.front.sadClosed);
    const halfKey = useSadBrows ? 'sadHalf' : 'half';
    const effClosedKey = useSadBrows ? 'sadClosed' : closedKey;
    const hasHalf = Boolean(eyeLayers[poseAtStart] && eyeLayers[poseAtStart][halfKey]);
    if (hasHalf) {
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === poseAtStart) setRigEyes(halfKey);
      }, startOffsetMs));
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === poseAtStart) setRigEyes(effClosedKey);
      }, startOffsetMs + 52));
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === poseAtStart) setRigEyes(halfKey);
      }, startOffsetMs + 120));
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === poseAtStart) setRigEyes(restoreEyes);
      }, startOffsetMs + 174));
      return startOffsetMs + 174;
    }
    blinkTimers.push(setTimeout(() => {
      if (rigState.pose === poseAtStart) setRigEyes(effClosedKey);
    }, startOffsetMs));
    blinkTimers.push(setTimeout(() => {
      if (rigState.pose === poseAtStart) setRigEyes(restoreEyes);
    }, startOffsetMs + 130));
    return startOffsetMs + 130;
  }

  function runEyeBlinkCycle() {
    if (document.hidden) return;
    const activeEyes = rigState.eyes;
    // Skip blink only when eyelids are already closed / winking / beaming / farewell / mid-blink / closed eye-smile
    if (
      activeEyes === 'closed' || activeEyes === 'wink' || activeEyes === 'beam' || activeEyes === 'half'
      || activeEyes === 'sadClosed' || activeEyes === 'sadHalf' || activeEyes === 'farewell' || activeEyes === 'smileClosed'
    ) return;

    blinkCycles += 1;
    clearBlinkTimers();

    // Subtle living Amadeus wink every ~8 blink cycles in Normal Mode when idle & calm open-eyed
    if (!state.workMode && !isVoicePlaying && !isTyping && rigState.pose === 'front' && activeEyes === 'open' && blinkCycles % 8 === 0) {
      setRigEyes('wink');
      blinkTimers.push(setTimeout(() => {
        if (rigState.pose === 'front' && rigState.eyes === 'wink') setRigEyes('open');
      }, 620));
      return;
    }

    const restoreEyes = activeEyes;
    const poseAtStart = rigState.pose;
    // In Happy mode on Front rig, alternate blinks softly curve into official 66e14014 happy eye-smile ('beam')!
    const closedKey = (poseAtStart === 'front' && restoreEyes === 'happy' && blinkCycles % 2 === 0) ? 'beam' : 'closed';
    const endMs = runSingleBlink(poseAtStart, restoreEyes, closedKey, 0);

    // ~16% chance of natural human double-blink when idle
    if (!isVoicePlaying && Math.random() < 0.16) {
      runSingleBlink(poseAtStart, restoreEyes, 'closed', endMs + 145);
    }
  }

  const INTENSE_DECAY_MOODS = new Set(['angry', 'stern', 'surprised', 'shy', 'sad', 'tsundere', 'blush']);

  function scheduleBlink() {
    setTimeout(() => {
      if (deleteFxRunning) { scheduleBlink(); return; }
      runEyeBlinkCycle();
      // Subtle living presence & Natural Emotional Decay when idle:
      const nowMs = Date.now();
      const idleSec = (nowMs - lastUserActivityAt) / 1000;
      const moodAgeSec = (nowMs - moodSetAt) / 1000;
      if (!document.hidden && !isLoginGateOpen() && !state.systemPurged && !isVoicePlaying && !isTyping) {
        if (INTENSE_DECAY_MOODS.has(state.mood) && moodAgeSec >= 28 && idleSec >= 22) {
          // Softly cool down intense emotion back to natural calm baseline via blink-hidden transition
          const calmMood = state.workMode ? 'focused' : 'normal';
          state.mood = calmMood;
          renderMoodBase(calmMood);
        } else if (!state.workMode && rigState.pose === 'front' && state.mood === 'normal' && (rigState.eyes === 'open' || rigState.eyes === 'lookL' || rigState.eyes === 'lookR')) {
          const r = Math.random();
          if (idleSec > 12 && r < 0.28 && rigState.eyes === 'open' && !state.ecoMode) {
            // Natural idle Micro-Saccade: brief left/right glance (1.1-2.0s) then return to center
            const glanceDir = Math.random() < 0.5 ? 'lookL' : 'lookR';
            setRigEyes(glanceDir);
            blinkTimers.push(setTimeout(() => {
              if (!isVoicePlaying && !isTyping && rigState.pose === 'front' && rigState.eyes === glanceDir) {
                setRigEyes('open');
              }
            }, 1100 + Math.floor(Math.random() * 900)));
          } else if (idleSec > 20 && r >= 0.28 && r < 0.46) {
            transitionEyesNatural('front', 'happy');
            setRigMouth('smile');
            blinkTimers.push(setTimeout(() => {
              if (!isVoicePlaying && !isTyping && rigState.pose === 'front' && state.mood === 'normal') {
                transitionEyesNatural('front', 'open');
                setRigMouth('neutral');
              }
            }, 1250));
          }
        } else if (state.workMode && idleSec > 18 && rigState.pose === 'crossed' && state.mood === 'focused' && Math.random() < 0.35) {
          state.mood = 'thinking';
          renderMoodBase('thinking');
        }
      }
      scheduleBlink();
    }, 3000 + Math.random() * 3000);
  }
  scheduleBlink();

  function renderNixie(val) {
    const wlStr = String(val || '1.048596');
    const bar = document.getElementById('nixieBar');
    bar.innerHTML = '';
    for (const ch of wlStr) {
      const span = document.createElement('span');
      span.className = 'nixie-tube';
      span.textContent = ch;
      bar.appendChild(span);
    }
    document.body.classList.toggle('beta-drift', wlStr.startsWith('1.130'));
  }

  function triggerSteinsGateSweep() {
    if (reduceMotion || state.ecoMode) return;
    const sw = document.getElementById('sgSweep');
    if (!sw) return;
    sw.classList.remove('active');
    void sw.offsetWidth;
    sw.classList.add('active');
  }

  function pushLocalWorldlinePoint(wl, ev, label) {
    const pts = Array.isArray(state.worldlineHistory) ? state.worldlineHistory : [];
    const nowS = Date.now() / 1000;
    pts.push({ t: nowS, wl: String(wl || '1.048596'), ev: String(ev || 'SHIFT'), label: String(label || wl) });
    state.worldlineHistory = pts.slice(-14);
    if (typeof renderWorldlineTimeline === 'function') renderWorldlineTimeline();
  }

  function formatTimeHHMM(ts) {
    if (!ts) return '';
    const d = new Date(ts > 1e12 ? ts : ts * 1000);
    if (Number.isNaN(d.getTime())) return '';
    return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  }

  function renderLog(entries) {
    const strip = document.getElementById('logStrip');
    const items = (entries || []).slice(-16).reverse();
    strip.innerHTML = items.map((it) => {
      const ev = String(it.ev || 'SYS').replace(/[<>&]/g, '');
      const msg = String(it.msg || '').replace(/[<>&]/g, '');
      const hhmm = formatTimeHHMM(it.t);
      const timeHtml = hhmm ? `<span class="log-time">${hhmm}</span>` : '';
      return `<div class="log-row">${timeHtml}<span class="log-tag ${ev}">[${ev}]</span><span class="log-msg">${msg}</span></div>`;
    }).join('');
  }

  function updateSettingsControlsUI() {
    const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
    setTxt('syncReadout', Number(state.syncPercent || 99.94).toFixed(2) + '%');
    setTxt('wlName', state.worldlineName || 'Steins Gate');
    setTxt('pomoCounter', `${Number(state.pomodoroCount || 0)} phiên`);
    const btnSound = document.getElementById('btnSound');
    if (btnSound) {
      const audioOn = Boolean(state.soundEnabled && !state.dndEnabled);
      btnSound.innerHTML = audioOn
        ? '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path><path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path></svg>'
        : '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon><line x1="23" y1="9" x2="17" y2="15"></line><line x1="17" y1="9" x2="23" y2="15"></line></svg>';
      btnSound.classList.toggle('active', audioOn);
      btnSound.setAttribute('aria-pressed', String(audioOn));
    }
    const btnHook = document.getElementById('btnHookChime');
    if (btnHook) {
      btnHook.textContent = state.hookSoundEnabled ? 'Hook: ON' : 'Hook: OFF';
      btnHook.classList.toggle('on', !!state.hookSoundEnabled);
      btnHook.setAttribute('aria-pressed', String(!!state.hookSoundEnabled));
    }
    const btnAuto = document.getElementById('btnAutoCall');
    if (btnAuto) { btnAuto.textContent = state.autoCallEnabled ? 'AutoCall: ON' : 'AutoCall: OFF'; btnAuto.classList.toggle('on', !!state.autoCallEnabled); }
    const btnQuiet = document.getElementById('btnQuietFocus');
    if (btnQuiet) { btnQuiet.textContent = state.quietFocus ? 'Quiet: ON' : 'Quiet: OFF'; btnQuiet.classList.toggle('quiet-on', !!state.quietFocus); }
    const btnSub = document.getElementById('btnSubMode');
    if (btnSub) {
      const subLbl = state.subtitleMode === 'bi_en' ? 'Sub: JP+EN' : (state.subtitleMode === 'jp_only' ? 'Sub: JP' : 'Sub: JP+VI');
      btnSub.textContent = subLbl;
    }
    const btnDnd = document.getElementById('btnDnd');
    if (btnDnd) { btnDnd.textContent = state.dndEnabled ? 'DND: ON' : 'DND: OFF'; btnDnd.classList.toggle('dnd-on', !!state.dndEnabled); }
    const btnEco = document.getElementById('btnEco');
    if (btnEco) { btnEco.textContent = state.ecoMode ? 'Eco: ON' : 'Eco: OFF'; btnEco.classList.toggle('on', !!state.ecoMode); }
    document.body.classList.toggle('eco-mode', !!state.ecoMode);
    const btnAmb = document.getElementById('btnAmbience');
    if (btnAmb) {
      const aLbl = state.ambienceMode === 'lab' ? 'Amb: Lab' : (state.ambienceMode === 'rain' ? 'Amb: Mưa' : 'Amb: OFF');
      btnAmb.textContent = aLbl;
      btnAmb.classList.toggle('on', state.ambienceMode !== 'off');
    }
    const btnCallFx = document.getElementById('btnCallFilter');
    if (btnCallFx) {
      btnCallFx.textContent = state.callFilterEnabled ? 'CallFX: ON' : 'CallFX: OFF';
      btnCallFx.classList.toggle('on', !!state.callFilterEnabled);
    }
    const btnNight = document.getElementById('btnNightVol');
    if (btnNight) {
      btnNight.textContent = state.nightSoftVolume ? 'Night: ON' : 'Night: OFF';
      btnNight.classList.toggle('on', !!state.nightSoftVolume);
    }
    const btnAutoLog = document.getElementById('btnAutoLogin');
    if (btnAutoLog) {
      btnAutoLog.textContent = state.autoLogin ? 'AutoLogin: ON' : 'AutoLogin: OFF';
      btnAutoLog.classList.toggle('on', !!state.autoLogin);
    }
    const btnTts = document.getElementById('btnTtsToggle');
    if (btnTts) {
      const on = state.ttsEnabled !== false;
      btnTts.textContent = on ? 'TTS: ON' : 'TTS: OFF';
      btnTts.classList.toggle('on', on);
    }
    const btnSpk = document.getElementById('btnTtsSpeaker');
    if (btnSpk) {
      const spkLabels = { kurisu: 'Kurisu', amadeus: 'Amadeus', phone: 'Phone' };
      const spk = String(state.ttsSpeaker || 'kurisu');
      btnSpk.textContent = 'Giọng: ' + (spkLabels[spk] || 'Kurisu');
    }
    const btnLang = document.getElementById('btnTtsLang');
    if (btnLang) {
      const lang = String(state.ttsLanguage || 'Japanese');
      const langLbl = lang === 'Vietnamese' ? 'Ngôn ngữ: VI' : (lang === 'English' ? 'Ngôn ngữ: EN' : 'Ngôn ngữ: JP');
      btnLang.textContent = langLbl;
      btnLang.classList.toggle('on', lang === 'English' || lang === 'Vietnamese');
    }
    const btnGame = document.getElementById('btnGameMode');
    if (btnGame) {
      const gm = Boolean(state.gameMode);
      btnGame.textContent = gm ? 'Game: ON' : 'Game: OFF';
      btnGame.classList.toggle('dnd-on', gm);
    }
    if (typeof renderQuickPrompts === 'function') renderQuickPrompts();
    if (typeof renderWorldlineTimeline === 'function') renderWorldlineTimeline();
    if (typeof updateDmailBadgeUI === 'function') updateDmailBadgeUI();
    volSlider.value = String(Math.round(effectiveVol() * 100));
    if (sfxSlider) sfxSlider.value = String(Math.round(effectiveSfxVol() * 100));
    const ds = state.dailyStats || {};
    const mp = state.memoryProfile || {};
    setTxt('statTestCount', Number(state.testSessionCount || (state.interactionHistory || []).length || state.interactions || 0));
    setTxt('statPomoToday', Number(ds.pomodoroToday || 0));
    setTxt('statStreak', Math.max(1, Number(ds.streakDays || 1)));
    setTxt('statBuild', Number(ds.buildSuccessToday || 0));
    setTxt('statFix', Number(ds.errorsResolvedToday || 0));
    setTxt('statGit', Number(ds.commitsToday || 0));
    setTxt('memDays', Number(mp.totalDaysActive ?? 1));
    setTxt('memBugs', Number(mp.totalBugsSquashed || 0));
    setTxt('memBuilds', Number(mp.totalBuildsPassed || 0));
    setTxt('memInsights', Number(mp.totalThinkingInsights || 0));
    setTxt('memPomos', Number(mp.totalPomodoros || 0));
    setTxt('memMilestone', mp.lastMilestone || 'Khởi tạo lõi ký ức [Day 1]');

    const goalPill = document.getElementById('goalPill');
    const goalPillTxt = document.getElementById('goalPillTxt');
    const goalInp = document.getElementById('goalInput');
    const gVal = String(state.experimentGoal || '').trim();
    if (goalPill && goalPillTxt) {
      goalPillTxt.textContent = gVal ? `GOAL: ${gVal}` : '';
      goalPill.classList.toggle('hidden', !gVal);
    }
    if (goalInp && document.activeElement !== goalInp) {
      goalInp.value = gVal;
    }
    const rescueBtn = document.getElementById('btnDebugRescue');
    if (rescueBtn) {
      rescueBtn.classList.toggle('hidden', !state.debugRescueActive);
    }
  }

  let autoNixieTimer = null;
  function smoothNixieShift(targetWl, targetName) {
    const wl = String(targetWl || '1.048596');
    const nameEl = document.getElementById('wlName');
    if (nameEl && targetName) nameEl.textContent = targetName;
    if (reduceMotion || state.ecoMode) {
      renderNixie(wl);
      return;
    }
    if (autoNixieTimer) { clearInterval(autoNixieTimer); autoNixieTimer = null; }
    let step = 0;
    autoNixieTimer = setInterval(() => {
      step += 1;
      if (step < 6) {
        renderNixie((Math.random() * 1.4).toFixed(6));
      } else {
        clearInterval(autoNixieTimer);
        autoNixieTimer = null;
        renderNixie(wl);
        if (wl === '1.048596') triggerSteinsGateSweep();
      }
    }, 42);
  }

  function openIncomingCallUI(reasonText = '', isAutonomous = false, playChime = true) {
    closeDrawers();
    stopVoice(false);
    if (typeof resetCallOverlayToRinging === 'function') resetCallOverlayToRinging();
    const titleEl = document.getElementById('callTitle');
    const subEl = document.getElementById('callSub');
    const badgeEl = document.getElementById('callReasonBadge');
    const sigEl = document.getElementById('callRingSig');
    if (titleEl) titleEl.textContent = isAutonomous ? 'TASK COMPLETE // NODE-004' : 'INCOMING LINK // NODE-004';
    if (subEl) subEl.textContent = 'Makise Kurisu';
    if (badgeEl) {
      badgeEl.textContent = reasonText || (isAutonomous ? 'Hoàn thành công việc quan trọng' : 'Amadeus System [Lab Mem 004]');
      badgeEl.classList.remove('hidden');
    }
    if (sigEl) {
      sigEl.textContent = `${state.callFilterEnabled ? 'CALL FX' : 'HI-FI'} · ${state.worldline || '1.048596'}`;
    }
    document.body.classList.remove('call-live');
    document.body.classList.add('call-ringing');
    callOverlay.classList.remove('hidden');
    syncStatusPill();
    // Guard chime strictly against mute, DND, 0% SFX volume, and avoid double-ringing if macOS Hook already chimed
    const shouldChime = Boolean(
      playChime && state.soundEnabled && !state.dndEnabled
      && effectiveSfxVol() > 0.005 && !(isAutonomous && state.hookSoundEnabled)
    );
    if (shouldChime) {
      let rings = 1;
      playCallChime();
      ringTimer = setInterval(() => {
        rings += 1;
        if (rings > 6 || callOverlay.classList.contains('hidden') || !state.soundEnabled || state.dndEnabled || effectiveSfxVol() <= 0.005) {
          clearInterval(ringTimer);
          ringTimer = null;
          return;
        }
        playCallChime();
      }, 2200);
    }
  }

  function ingestServerState(sc, fromToolResult = false) {
    if (!sc) return;
    const incomingUpdated = Number(sc.updatedAt || 0);
    const incomingNonce = Number(sc.voiceNonce || 0);
    const incomingCallObj = (sc.incomingCall && typeof sc.incomingCall === 'object') ? sc.incomingCall : null;
    const incomingCallNonce = Number(sc.callNonce || (incomingCallObj && incomingCallObj.nonce) || 0);
    const callAgeSec = incomingCallObj && incomingCallObj.createdAt ? (Date.now() / 1000 - Number(incomingCallObj.createdAt)) : 9999;

    if (!hasInitialSync) {
      hasInitialSync = true;
      Object.assign(state, sc);
      if (typeof sc.workMode === 'boolean') state.workMode = sc.workMode;
      if (typeof sc.autoCallEnabled === 'boolean') state.autoCallEnabled = sc.autoCallEnabled;
      renderNixie(state.worldline || '1.048596');
      updateSettingsControlsUI();
      applyWorkModeUI();
      renderLog(state.log);
      if (state.line) vnText.textContent = formatDialogueText(state.line, state.voiceKey);
      if (state.systemPurged) {
        lastPlayedVoiceNonce = incomingNonce;
        hideLoginScreen(true);
        showStandbyScreen(false);
        return;
      }
      if (typeof sc.autoLogin === 'boolean') {
        try { localStorage.setItem('amadeus_auto_login', sc.autoLogin ? '1' : '0'); } catch (_e) {}
        if (sc.autoLogin && isLoginGateOpen()) {
          isLoggedIn = true;
          hideLoginScreen(true);
          renderMoodBase(state.mood);
          setTimeout(() => { if (typeof checkDueDmails === 'function') checkDueDmails(true); }, 2200);
        }
      }
      if (isLoginGateOpen()) {
        lastPlayedVoiceNonce = incomingNonce;
        return;
      }
      // If a fresh important-task call just triggered within the last 45s before pane opened, ring only if server granted call lease!
      if (state.autoCallEnabled && incomingCallObj && incomingCallObj.active && callAgeSec < 45) {
        lastPlayedVoiceNonce = incomingNonce;
        lastHandledCallNonce = incomingCallNonce;
        const allowInitRing = isTrulyVisibleView() && (!isEmbedded || sc._canRingCall === true);
        openIncomingCallUI(incomingCallObj.reason || 'Hoàn thành công việc quan trọng', true, allowInitRing);
      } else {
        lastHandledCallNonce = incomingCallNonce;
        const openedWithFreshSpeech = Boolean(
          fromToolResult
          && (sc.lastEvent === 'Open' || sc.lastEvent === 'AgentReact')
          && (sc.voiceKey || sc.ttsAudioId)
          && Number(state.ttsPendingUntil || 0) <= (Date.now() / 1000)
        );
        if (openedWithFreshSpeech && incomingNonce > 0) {
          lastPlayedVoiceNonce = incomingNonce - 1;
          if (isEmbedded && hostCaps.serverTools) {
            pollServerState(true);
          }
        } else {
          lastPlayedVoiceNonce = incomingNonce;
        }
      }
      if (Number(state.ttsPendingUntil || 0) > (Date.now() / 1000) && !isVoicePlaying) {
        scheduleNextPoll(350);
      }
      return;
    }

    const hasFreshCall = Boolean(
      state.autoCallEnabled
      && incomingCallObj
      && incomingCallObj.active
      && incomingCallNonce > lastHandledCallNonce
    );

    if (!fromToolResult && !hasFreshCall && incomingUpdated <= (state.updatedAt || 0) && incomingNonce <= lastPlayedVoiceNonce) return;
    if (!fromToolResult && !hasFreshCall && Date.now() < localInteractLockUntil && incomingNonce <= lastPlayedVoiceNonce) return;

    const prevLine = state.line;
    const prevWl = state.worldline;
    const hasFreshVoiceEvent = incomingNonce > lastPlayedVoiceNonce && Boolean(sc.voiceKey || sc.ttsAudioId);

    // When embedded inside Antigravity, route tool-result audio/call claims through the atomic server lease
    // so Side Pane + Sidebar can NEVER both play the same open_amadeus/amadeus_react voice simultaneously!
    if (fromToolResult && isEmbedded && hostCaps.serverTools && (hasFreshVoiceEvent || hasFreshCall)) {
      Object.assign(state, sc);
      if (typeof sc.workMode === 'boolean') state.workMode = sc.workMode;
      if (typeof sc.autoCallEnabled === 'boolean') state.autoCallEnabled = sc.autoCallEnabled;
      if (state.worldline !== prevWl) smoothNixieShift(state.worldline || '1.048596', state.worldlineName);
      else renderNixie(state.worldline || '1.048596');
      updateSettingsControlsUI();
      applyWorkModeUI();
      renderLog(state.log);
      if (!isVoicePlaying && state.line) vnText.textContent = formatDialogueText(state.line, state.voiceKey);
      if (!isVoicePlaying) renderMoodBase(state.mood);
      pollServerState(true);
      return;
    }

    if (incomingNonce > lastPlayedVoiceNonce) lastPlayedVoiceNonce = incomingNonce;

    Object.assign(state, sc);
    if (typeof sc.workMode === 'boolean') state.workMode = sc.workMode;
    if (typeof sc.autoCallEnabled === 'boolean') state.autoCallEnabled = sc.autoCallEnabled;
    if (state.systemPurged && !deleteFxRunning && !reinitPlaying) {
      hideLoginScreen(true);
      showStandbyScreen(false);
      return;
    }
    if (!state.systemPurged && !deleteFxRunning && !reinitPlaying && standbyOverlay && !standbyOverlay.classList.contains('hidden')) {
      hideStandbyScreen();
    }
    if (state.worldline !== prevWl) smoothNixieShift(state.worldline || '1.048596', state.worldlineName);
    else renderNixie(state.worldline || '1.048596');
    updateSettingsControlsUI();
    applyWorkModeUI();
    renderLog(state.log);

    const isVisible = isTrulyVisibleView() && !isLoginGateOpen();
    const callOverlayOpen = Boolean(callOverlay && !callOverlay.classList.contains('hidden'));
    const serverGrantedVoice = (!isEmbedded || sc._canPlayVoice === true);
    const serverGrantedCall = (!isEmbedded || sc._canRingCall === true);
    if (hasFreshCall) {
      lastHandledCallNonce = incomingCallNonce;
      if (!isLoginGateOpen() && !state.systemPurged) {
        openIncomingCallUI(incomingCallObj.reason || 'Hoàn thành công việc quan trọng', true, isVisible && serverGrantedCall);
      }
      return;
    }

    const hasDynamicTts = Boolean(state.ttsAudioId);
    const hasValidVoice = Boolean(hasDynamicTts || (state.voiceKey && VOICE_B64[state.voiceKey]));
    const isAgentToolVoice = hasFreshVoiceEvent && hasValidVoice && (fromToolResult || hasDynamicTts || sc.lastEvent === 'AgentReact' || sc.lastEvent === 'Open');
    const isHookVoice = hasFreshVoiceEvent && hasValidVoice && !isAgentToolVoice && (sc.lastEvent === 'PostToolUse' || sc.lastEvent === 'Stop' || sc.lastEvent === 'SessionStart' || sc.lastEvent === 'PreInvocation');

    if (isAgentToolVoice && isVisible && !callOverlayOpen) {
      // Agent tool calls (amadeus_react / open_amadeus): play only if this pane owns the single-consumer voice lease
      const canPlay = Boolean(serverGrantedVoice && state.soundEnabled && !state.dndEnabled);
      const dynMime = (state.ttsMime && String(state.ttsMime).startsWith('audio/')) ? state.ttsMime : 'audio/wav';
      const dynObj = (canPlay && hasDynamicTts) ? { audioId: state.ttsAudioId, mime: dynMime } : null;
      speakLine(state.line, state.mood, canPlay ? state.voiceKey : '', canPlay, 0, false, dynObj);
    } else if (isHookVoice && isVisible && !callOverlayOpen && !isVoicePlaying && !isVoiceLoading) {
      // Hook events: NEVER interrupt an actively playing voice or incoming call!
      const playInWebView = Boolean(serverGrantedVoice && state.soundEnabled && !state.dndEnabled && !state.hookSoundEnabled);
      speakLine(state.line, state.mood, playInWebView ? state.voiceKey : '', playInWebView);
    } else if (state.line !== prevLine && !isVoicePlaying && !isVoiceLoading && !callOverlayOpen) {
      speakLine(state.line, state.mood, '', false);
    } else if (!isVoicePlaying && !isVoiceLoading) {
      renderMoodBase(state.mood);
    }
    if (Number(state.ttsPendingUntil || 0) > (Date.now() / 1000) && !isVoicePlaying) {
      scheduleNextPoll(350);
    }
  }

  let pendingForcePoll = false;
  let adaptivePollTimer = null;

  function computePollIntervalMs() {
    const nowSec = Date.now() / 1000;
    if (Number(state.ttsPendingUntil || 0) > nowSec && !isVoicePlaying) {
      return 350; // Turbo-poll while async TTS is synthesizing -> cuts 1.2s-3.6s dead wait
    }
    const idleSec = (Date.now() - lastUserActivityAt) / 1000;
    const st = String(state.agentStatus || '').toLowerCase();
    const busyAgent = (st === 'thinking' || st === 'working' || st === 'error');
    const callActive = Boolean(callOverlay && !callOverlay.classList.contains('hidden'));
    if (busyAgent || pomoRunning || callActive || isVoicePlaying || idleSec < 60) {
      return 1600;
    }
    return 4000;
  }

  function scheduleNextPoll(delayOverride = null) {
    if (adaptivePollTimer) { clearTimeout(adaptivePollTimer); adaptivePollTimer = null; }
    const ms = (delayOverride !== null) ? delayOverride : computePollIntervalMs();
    adaptivePollTimer = setTimeout(async () => {
      adaptivePollTimer = null;
      await pollServerState(false);
      scheduleNextPoll();
    }, ms);
  }

  async function pollServerState(forceFocus = false) {
    if (!hostReady || !hostCaps.serverTools || !isTrulyVisibleView()) return;
    if (pollBusy) {
      if (forceFocus) pendingForcePoll = true;
      return;
    }
    pollBusy = true;
    const sc = await callServer('amadeus_sync', {
      action: 'poll',
      clientId: CLIENT_ID,
      isActiveView: !isLoginGateOpen(),
      hasFocus: Boolean((forceFocus || windowHasFocus) && !isLoginGateOpen()),
    });
    pollBusy = false;
    if (sc) ingestServerState(sc, false);
    if (pendingForcePoll) {
      pendingForcePoll = false;
      pollServerState(true);
    }
  }
  scheduleNextPoll(1600);
  window.addEventListener('focus', () => { lastUserActivityAt = Date.now(); scheduleNextPoll(250); });
  window.addEventListener('pointerdown', () => {
    const wasIdle = (Date.now() - lastUserActivityAt) > 60000;
    if (wasIdle) scheduleNextPoll(300);
  }, { passive: true });

