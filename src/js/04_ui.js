  // -------------------------------------------------------------------------
  // 4. Interactions, Floating Drawers (Expressions / Voices / Log), Pomodoro
  // -------------------------------------------------------------------------
  stageWrap.addEventListener('pointermove', (e) => {
    if (deleteFxRunning) return;
    const rect = stageWrap.getBoundingClientRect();
    const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
    const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
    setPointerParallaxTarget(nx, ny);
    setPointerGaze(nx);

    // Natural awareness in Thinking Pose: hovering near her face prompts a subtle blink-coupled glance at the user
    if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && !isLoginGateOpen() && !state.ecoMode && ny < 0.25 && rigState.eyes === 'open') {
      if (thinkLeaveTimer) { clearTimeout(thinkLeaveTimer); thinkLeaveTimer = null; }
      if (!thinkHoverTimer) {
        thinkHoverTimer = setTimeout(() => {
          thinkHoverTimer = null;
          if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && !deleteFxRunning && rigState.eyes === 'open') {
            shiftThinkingGaze('forward', 45);
          }
        }, 320);
      }
    }
  });
  stageWrap.addEventListener('pointerleave', () => {
    if (deleteFxRunning) return;
    resetPointerParallax();
    resetPointerGaze();
    if (thinkHoverTimer) { clearTimeout(thinkHoverTimer); thinkHoverTimer = null; }
    if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking' && rigState.eyes === 'forward') {
      if (thinkLeaveTimer) clearTimeout(thinkLeaveTimer);
      thinkLeaveTimer = setTimeout(() => {
        thinkLeaveTimer = null;
        if (rigState.pose === 'thinking' && !isVoicePlaying && !isTyping && state.mood === 'thinking' && rigState.eyes === 'forward') {
          shiftThinkingGaze('open', 45);
        }
      }, 900);
    }
  });

  // Classic Visual Novel UX: clicking subtitle box mid-typewriter reveals full line instantly without stopping voice!
  if (vnText) {
    vnText.addEventListener('click', () => {
      if (isTyping) finishTypewriterNow();
    });
  }

  function spawnFx(x, y, text) {
    if (!text) return;
    const el = document.createElement('div');
    el.className = 'float-fx';
    el.textContent = text;
    el.style.left = x + 'px';
    el.style.top = y + 'px';
    stageWrap.appendChild(el);
    setTimeout(() => el.remove(), 1050);
  }

  function spawnCenterFx(text) {
    if (!text) return;
    const rect = stageWrap.getBoundingClientRect();
    spawnFx(rect.width * 0.5, rect.height * 0.34, text);
  }

  function triggerMotion() {
    const cls = state.workMode ? 'serious-nod' : 'bounce';
    rigEl.classList.remove('bounce', 'serious-nod');
    void rigEl.offsetWidth;
    rigEl.classList.add(cls);
  }

  function triggerLeapFlash() {
    stageWrap.classList.remove('timeleap-flash');
    void stageWrap.offsetWidth;
    stageWrap.classList.add('timeleap-flash');
  }

  // Short-Term Mood Momentum (connects teasing -> offering Dk Pepper/thanks for organic tsundere arc!)
  const moodMomentum = { lastVoice: '', lastMood: '', at: 0 };
  const TEASE_VOICES = new Set(['christina_only', 'nullpo', 'dont_stare', 'channeler_slip']);
  const PEACE_OFFERINGS = new Set(['dkpepper', 'thank_you', 'cup_noodle', 'reward', 'coffee_break']);

  async function triggerVoicedReaction(voiceKey, evLabel, fxPos, fxBadge, opts = {}) {
    const nowMs = Date.now();
    if (!opts.bypassDebounce && nowMs - lastClickAt < 180) return;
    lastClickAt = nowMs;
    const entry = VOICE_LINES[voiceKey] || VOICE_LINES.hello;
    const vCfg = VOICE_EXPRESSION_CONFIG.voices[voiceKey];
    const cfgMood = (!state.workMode && vCfg) ? vCfg.expression : entry[0];
    let mood = opts.moodOverride || cfgMood;
    let line = opts.lineOverride || entry[1];
    // Contextual tsundere forgiveness arc if teased within the last 45s and now appeased!
    if (!opts.lineOverride && !state.workMode && (nowMs - moodMomentum.at) < 45000 && TEASE_VOICES.has(moodMomentum.lastVoice) && PEACE_OFFERINGS.has(voiceKey)) {
      if (voiceKey === 'dkpepper') {
        mood = 'shy';
        line = '「あ、それよりドクペ持ってる？」 — Hừm... lần này tôi bỏ qua chuyện lúc nãy chỉ vì cậu mang Dk Pepper đấy nhé!';
      } else if (voiceKey === 'thank_you') {
        mood = 'shy';
        line = '「あ、ありがとう…急に言われると反応に困るじゃない。」 — Đang định giận mà tự dưng nói cảm ơn thế... làm tôi bối rối quá đấy!';
      }
    }
    moodMomentum.lastVoice = voiceKey;
    moodMomentum.lastMood = mood;
    moodMomentum.at = nowMs;
    const syncDelta = opts.syncDelta || 0.01;
    localInteractLockUntil = nowMs + 2500;
    recordLocalVoice(voiceKey);
    if (mood === 'thinking_insight' && state.memoryProfile) {
      state.memoryProfile.totalThinkingInsights = Number(state.memoryProfile.totalThinkingInsights || 0) + 1;
    }

    // Quiet Focus Mode: keep full pose, blinking, expressions & VN subtitles alive while suppressing routine chatter
    const allowAudio = Boolean(opts.forceVoice || !state.quietFocus || HIGH_SIGNAL_VOICES.has(voiceKey));

    triggerMotion();
    if (fxPos && fxBadge) spawnFx(fxPos.x, fxPos.y, fxBadge);
    else if (fxBadge) spawnCenterFx(fxBadge);

    if (allowAudio && opts.preSfx === 'dkpepper') {
      stopVoice(false, false); playDkPepperSfx(); speakLine(line, mood, voiceKey, true, 340, true);
    } else if (allowAudio && opts.preSfx === 'timeleap') {
      stopVoice(false, false); playTimeLeapSfx(); triggerLeapFlash(); speakLine(line, mood, voiceKey, true, 380, true);
    } else if (allowAudio && opts.preSfx === 'chime') {
      stopVoice(false, false); playLabChimeSfx(); speakLine(line, mood, voiceKey, true, 420, true);
    } else {
      speakLine(line, mood, voiceKey, allowAudio, 0, Boolean(opts.keepSfx));
    }

    state.syncPercent = Math.min(99.99, +(Number(state.syncPercent || 99.94) + syncDelta).toFixed(2));
    document.getElementById('syncReadout').textContent = state.syncPercent.toFixed(2) + '%';
    state.interactions = Number(state.interactions || 0) + 1;
    state.testSessionCount = Number(state.testSessionCount || 0) + 1;
    state.interactionHistory = [...(state.interactionHistory || []), {
      seq: state.testSessionCount,
      t: nowMs / 1000,
      tester: 'salieri',
      ev: evLabel,
      mood,
      voiceKey,
      worldline: opts.worldline || state.worldline || '1.048596',
      line,
    }].slice(-120);
    state.log = [...(state.log || []), { t: nowMs / 1000, ev: evLabel, msg: line.slice(0, 64) }].slice(-24);
    updateSettingsControlsUI();
    renderLog(state.log);

    if (!opts.skipServerSync) {
      const saved = await callServer('amadeus_sync', {
        action: 'interact', clientId: CLIENT_ID, mood, line, voiceKey, worldline: opts.worldline, eventLabel: evLabel,
      });
      if (saved && saved.updatedAt) {
        state.updatedAt = saved.updatedAt;
        if (saved.voiceNonce !== undefined) lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(saved.voiceNonce));
      }
    }
  }

  // Floating Drawers: Expressions / Voice Deck / Telemetry Log
  const exprPanel = document.getElementById('exprPanel');
  const exprGrid = document.getElementById('exprGrid');
  const sbEl = document.getElementById('soundboard');
  const sbPanel = document.getElementById('soundboardPanel');
  const logPanel = document.getElementById('logPanel');
  const btnToggleExpr = document.getElementById('btnToggleExpr');
  const btnToggleSB = document.getElementById('btnToggleSB');
  const btnToggleLog = document.getElementById('btnToggleLog');

  function isAnyDrawerOpen() {
    return !exprPanel.classList.contains('hidden')
      || !sbPanel.classList.contains('hidden')
      || !logPanel.classList.contains('hidden');
  }

  function closeDrawers() {
    exprPanel.classList.add('hidden');
    sbPanel.classList.add('hidden');
    logPanel.classList.add('hidden');
    btnToggleExpr.classList.remove('active');
    btnToggleSB.classList.remove('active');
    btnToggleLog.classList.remove('active');
  }

  // Clicking empty stage backdrop while a drawer is open dismisses the drawer cleanly without poking Kurisu
  stageWrap.addEventListener('click', (e) => {
    if (!isAnyDrawerOpen()) return;
    if (e.target.closest('.stage-drawer')) return;
    closeDrawers();
  });

  function toggleExprDrawer() {
    const willOpen = exprPanel.classList.contains('hidden');
    closeDrawers();
    if (willOpen) {
      exprPanel.classList.remove('hidden');
      btnToggleExpr.classList.add('active');
      updateExprPickerHighlight();
    }
  }

  function toggleSoundboard() {
    const willOpen = sbPanel.classList.contains('hidden');
    closeDrawers();
    if (willOpen) {
      sbPanel.classList.remove('hidden');
      btnToggleSB.classList.add('active');
    }
  }

  function toggleLogDrawer() {
    const willOpen = logPanel.classList.contains('hidden');
    closeDrawers();
    if (willOpen) {
      logPanel.classList.remove('hidden');
      btnToggleLog.classList.add('active');
    }
  }

  // Build Expression Switcher Grid
  for (const [moodKey, label, sampleVoice, isCr] of EXPRESSION_PRESETS) {
    const btn = document.createElement('button');
    btn.className = 'expr-btn' + (isCr ? ' crossed-item' : '');
    btn.dataset.mood = moodKey;
    btn.textContent = label;
    btn.addEventListener('click', () => {
      if (!isCr && state.workMode) { state.workMode = false; applyWorkModeUI(); }
      if (testVoiceSelect && VOICE_EXPRESSION_CONFIG.voices[sampleVoice]) testVoiceSelect.value = sampleVoice;
      triggerVoicedReaction(sampleVoice, 'EXPR', null, label.toUpperCase(), {
        bypassDebounce: true,
        forceVoice: true,
        moodOverride: moodKey,
      });
    });
    exprGrid.appendChild(btn);
  }

  // Stage 3 Audio & Expression Test Panel (driven directly by assets/voice-expressions.json!)
  const testVoiceSelect = document.getElementById('testVoiceSelect');
  const btnTestPlay = document.getElementById('btnTestPlay');
  const btnTestStop = document.getElementById('btnTestStop');
  if (testVoiceSelect) {
    for (const [vk, vCfg] of Object.entries(VOICE_EXPRESSION_CONFIG.voices)) {
      const exprCfg = VOICE_EXPRESSION_CONFIG.expressions[vCfg.expression] || VOICE_EXPRESSION_CONFIG.expressions.normal;
      const opt = document.createElement('option');
      opt.value = vk;
      opt.textContent = `${vk}.m4a — ${vCfg.label} [${exprCfg.label}]`;
      testVoiceSelect.appendChild(opt);
    }
    testVoiceSelect.addEventListener('change', () => {
      const vk = testVoiceSelect.value;
      const eCfg = expressionConfigForVoice(vk);
      if (eCfg) {
        if (state.workMode && eCfg.pose === 'front') { state.workMode = false; applyWorkModeUI(); }
        state.mood = eCfg.id;
        renderMoodBase(eCfg.id);
      }
    });
  }
  if (btnTestPlay && testVoiceSelect) {
    btnTestPlay.addEventListener('click', () => {
      const vk = testVoiceSelect.value;
      const eCfg = expressionConfigForVoice(vk);
      const exprId = eCfg ? eCfg.id : 'normal';
      if (state.workMode && (!eCfg || eCfg.pose === 'front')) {
        state.workMode = false;
        applyWorkModeUI();
      }
      triggerVoicedReaction(vk, 'EXPR', null, eCfg ? eCfg.label.toUpperCase() : '', {
        bypassDebounce: true,
        forceVoice: true,
        moodOverride: exprId,
      });
    });
  }
  if (btnTestStop) {
    btnTestStop.addEventListener('click', stopVoiceAndNotifyServer);
  }

  const favVoices = new Set((function () {
    try {
      const raw = JSON.parse(localStorage.getItem('amadeus_fav_voices') || '[]');
      return Array.isArray(raw) ? raw.filter((k) => typeof k === 'string') : [];
    } catch (_e) { return []; }
  })());
  let sbSearchQuery = '';

  function saveFavVoices() {
    try { localStorage.setItem('amadeus_fav_voices', JSON.stringify(Array.from(favVoices))); } catch (_e) {}
  }

  function foldSearchText(s) {
    return String(s || '').normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();
  }

  function renderSoundboard() {
    sbEl.innerHTML = '';
    const q = foldSearchText(sbSearchQuery.trim());
    let shown = 0;
    for (const [k, info] of Object.entries(VOICE_LINES)) {
      const cat = info[3] || 'normal';
      const isFav = favVoices.has(k);
      if (sbFilter === 'fav' && !isFav) continue;
      if (sbFilter !== 'all' && sbFilter !== 'fav' && cat !== sbFilter) continue;
      if (q) {
        const hay = foldSearchText(`${k} ${info[2]} ${info[1]} ${(VOICE_LINES_EN && VOICE_LINES_EN[k]) || ''}`);
        if (!hay.includes(q)) continue;
      }
      const cls = (isFav ? ' fav-item' : '') + (cat === 'work' ? ' work-item' : (cat === 'call' ? ' call-item' : ''));
      const btn = document.createElement('button');
      btn.className = 'sb-btn' + cls + (activePlayingKey === k ? ' playing' : '');
      btn.dataset.voiceKey = k;
      btn.textContent = (isFav ? '★ ' : '') + info[2];
      btn.title = `${info[1]} (Chuột phải để ${isFav ? 'bỏ ghim' : 'ghim ★'})`;
      btn.addEventListener('click', () => triggerVoicedReaction(k, cat === 'work' ? 'WORK' : (cat === 'call' ? 'CALL' : 'VOICE'), null, '', { forceVoice: true }));
      btn.addEventListener('contextmenu', (e) => {
        e.preventDefault();
        if (favVoices.has(k)) favVoices.delete(k);
        else favVoices.add(k);
        saveFavVoices();
        renderSoundboard();
        spawnCenterFx(favVoices.has(k) ? '★ ĐÃ GHIM' : 'ĐÃ BỎ GHIM');
      });
      sbEl.appendChild(btn);
      shown += 1;
    }
    if (shown === 0) {
      const empty = document.createElement('div');
      empty.style.cssText = 'grid-column:1/-1;padding:12px;text-align:center;font-family:var(--mono);font-size:10px;color:var(--muted)';
      empty.textContent = sbFilter === 'fav' ? 'Chưa ghim thoại nào — nhấn chuột phải vào câu thoại để ghim ★.' : 'Không tìm thấy câu thoại phù hợp.';
      sbEl.appendChild(empty);
    }
  }
  renderSoundboard();

  const sbSearchInputEl = document.getElementById('sbSearchInput');
  if (sbSearchInputEl) {
    sbSearchInputEl.addEventListener('input', () => {
      sbSearchQuery = sbSearchInputEl.value || '';
      renderSoundboard();
    });
  }

  document.querySelectorAll('.sb-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
      sbFilter = tab.dataset.filter || 'all';
      document.querySelectorAll('.sb-tab').forEach((t) => t.classList.toggle('active', t === tab));
      renderSoundboard();
    });
  });

  btnToggleExpr.addEventListener('click', toggleExprDrawer);
  btnToggleSB.addEventListener('click', toggleSoundboard);
  btnToggleLog.addEventListener('click', toggleLogDrawer);
  document.getElementById('btnCloseExpr').addEventListener('click', closeDrawers);
  document.getElementById('btnCloseSB').addEventListener('click', closeDrawers);
  document.getElementById('btnCloseLog').addEventListener('click', closeDrawers);

  // Serious Work Mode Toggle
  async function toggleWorkMode() {
    lastUserActivityAt = Date.now();
    state.workMode = !state.workMode;
    applyWorkModeUI();
    if (state.workMode) {
      const hr = new Date().getHours();
      const wk = (hr >= 5 && hr < 12) ? 'morning_greeting' : 'work_hypothesis';
      triggerVoicedReaction(wk, 'WORK', null, 'WORK MODE', { bypassDebounce: true, moodOverride: 'focused' });
    } else {
      triggerVoicedReaction('hello', 'AMADEUS', null, 'NORMAL MODE', { bypassDebounce: true, moodOverride: 'wink' });
    }
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, workMode: state.workMode });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  document.getElementById('btnWorkMode').addEventListener('click', toggleWorkMode);

  document.querySelectorAll('[data-work-voice]').forEach((btn) => {
    btn.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      const vk = btn.dataset.workVoice;
      triggerVoicedReaction(vk, 'WORK', null, '');
    });
  });

  let taskBtnToggle = false;
  const btnWorkTasksEl = document.getElementById('btnWorkTasks');
  if (btnWorkTasksEl) {
    btnWorkTasksEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      taskBtnToggle = !taskBtnToggle;
      triggerVoicedReaction(taskBtnToggle ? 'many_tasks' : 'work_calculating', 'WORK', null, taskBtnToggle ? 'PRIORITY' : 'ANALYZE');
    });
  }

  let buildBtnIdx = 0;
  const btnWorkBuildEl = document.getElementById('btnWorkBuild');
  if (btnWorkBuildEl) {
    btnWorkBuildEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      const vk = pickNonRepeatingVoice(['test_passed_all', 'build_success', 'refactor_clean', 'git_push_done', 'error_resolved', 'work_praise']);
      buildBtnIdx += 1;
      const badgeMap = {
        test_passed_all: 'ALL GREEN',
        refactor_clean: 'CLEAN LOGIC',
        git_push_done: 'WORLDLINE PUSH',
        error_resolved: 'CLEAN LOG',
      };
      triggerVoicedReaction(vk, 'WORK', null, badgeMap[vk] || 'BUILD OK');
    });
  }

  let careBtnIdx = 0;
  function triggerCoffeeBreakAction() {
    lastUserActivityAt = Date.now();
    const carePool = (careBtnIdx === 0) ? ['coffee_break'] : ['coffee_break', 'hydrate_rest', 'save_reminder', 'work_break'];
    const vk = pickNonRepeatingVoice(carePool);
    careBtnIdx += 1;
    const opts = (vk === 'coffee_break') ? { moodOverride: 'break_rest' } : {};
    triggerVoicedReaction(vk, 'WORK', null, vk === 'coffee_break' ? 'COFFEE BREAK' : 'CARE', opts);
  }
  const btnWorkCareEl = document.getElementById('btnWorkCare');
  if (btnWorkCareEl) btnWorkCareEl.addEventListener('click', triggerCoffeeBreakAction);
  const btnNormalBreakEl = document.getElementById('btnNormalBreak');
  if (btnNormalBreakEl) btnNormalBreakEl.addEventListener('click', triggerCoffeeBreakAction);

  const btnWorkWrapupEl = document.getElementById('btnWorkWrapup');
  if (btnWorkWrapupEl) {
    btnWorkWrapupEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      const hr = new Date().getHours();
      const vk = (hr >= 22 || hr < 5) ? 'amadeus_goodnight' : 'work_wrapup';
      triggerVoicedReaction(vk, 'WORK', null, vk === 'amadeus_goodnight' ? 'GOOD NIGHT' : 'WRAP UP');
    });
  }

  let logoTapIdx = 0;
  document.getElementById('brandLogo').addEventListener('click', () => {
    lastUserActivityAt = Date.now();
    const vk = pickNonRepeatingVoice(['system_boot', 'hello', 'morning_greeting']);
    logoTapIdx += 1;
    triggerVoicedReaction(vk, 'AMADEUS', null, 'AMADEUS 004');
  });

  // Interactive Thinking Deduction Flow (Hand-on-Chin Pose [T] / Chin & Face Tap)
  const THINKING_DEDUCTION_STEPS = [
    { vk: 'work_hypothesis',  mood: 'thinking',         badge: 'HYPOTHESIS', line: null },
    { vk: 'work_calculating', mood: 'thinking',         badge: 'DEDUCTING',  line: null },
    { vk: 'focus',            mood: 'thinking',         badge: 'LOGIC CHECK', line: null },
    { vk: 'found_bug',        mood: 'thinking_insight', badge: 'EUREKA!',    line: null },
    { vk: 'dont_stare',       mood: 'thinking',         badge: 'FOCUS!',     line: '「ちょっと…思考の途中でじっと見ないでよ。」 — Này... đừng nhìn chằm chằm lúc tôi đang tập trung suy luận chứ.' },
  ];

  function enterOrCycleThinking(fxPos = null) {
    lastUserActivityAt = Date.now();
    closeDrawers();
    const step = THINKING_DEDUCTION_STEPS[thinkingTapIdx % THINKING_DEDUCTION_STEPS.length];
    thinkingTapIdx += 1;
    const opts = { bypassDebounce: true, moodOverride: step.mood };
    if (step.line) opts.lineOverride = step.line;
    triggerVoicedReaction(step.vk, 'THINK', fxPos, step.badge, opts);
  }

  const btnThinkingMode = document.getElementById('btnThinkingMode');
  if (btnThinkingMode) btnThinkingMode.addEventListener('click', () => enterOrCycleThinking(null));
  const btnNormalThink = document.getElementById('btnNormalThink');
  if (btnNormalThink) btnNormalThink.addEventListener('click', () => enterOrCycleThinking(null));

  // Hold-to-Headpat Gesture (>=450ms gentle stroke on .hit-head in Normal Mode)
  let patActive = false;
  let patStartAt = 0;
  let patMovedPx = 0;
  let patLastX = 0;
  let patSuppressClickUntil = 0;
  let patTimer = null;

  document.querySelectorAll('.hit-zone[data-zone="head"]').forEach((hz) => {
    hz.addEventListener('pointerdown', (e) => {
      if (state.workMode || rigState.pose !== 'front' || isAnyDrawerOpen() || deleteFxRunning) return;
      patActive = true;
      patStartAt = Date.now();
      patMovedPx = 0;
      patLastX = e.clientX;
      if (patTimer) clearTimeout(patTimer);
      patTimer = setTimeout(() => {
        if (!patActive || state.workMode || rigState.pose !== 'front') return;
        setRigBlush(true);
        transitionEyesNatural('front', 'shy');
        setRigMouth('shy');
        triggerThinkNod(0.75, 1.3);
        const rect = stageWrap.getBoundingClientRect();
        spawnFx(e.clientX - rect.left, Math.max(24, e.clientY - rect.top - 10), '♥ PAT...');
      }, 420);
    });
    hz.addEventListener('pointermove', (e) => {
      if (!patActive) return;
      patMovedPx += Math.abs(e.clientX - patLastX);
      patLastX = e.clientX;
      if (patMovedPx > 14 && (Date.now() - patStartAt) >= 420) {
        const rect = stageWrap.getBoundingClientRect();
        const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
        setPointerParallaxTarget(nx * 1.35, 0.4);
      }
    });
    const finishPat = (e) => {
      if (!patActive) return;
      patActive = false;
      if (patTimer) { clearTimeout(patTimer); patTimer = null; }
      const heldMs = Date.now() - patStartAt;
      if (heldMs >= 450 && !state.workMode && rigState.pose === 'front') {
        patSuppressClickUntil = Date.now() + 360;
        const rect = stageWrap.getBoundingClientRect();
        const pos = { x: e.clientX - rect.left, y: e.clientY - rect.top };
        const now = Date.now();
        headpatStreak = (now - lastHeadpatAt < 18000) ? (headpatStreak + 1) : 1;
        lastHeadpatAt = now;
        const vk = headpatStreak === 1 ? 'headpat' : (headpatStreak === 2 ? 'assistant' : 'reward');
        if (headpatStreak >= 3) headpatStreak = 0;
        triggerVoicedReaction(vk, 'PAT', pos, '♥ SYNC +0.02%', { bypassDebounce: true, syncDelta: 0.02 });
      }
    };
    hz.addEventListener('pointerup', finishPat);
    hz.addEventListener('pointercancel', finishPat);
  });

  // Character Hit-Zones (100% reachability across Work, Normal, Thinking & Break modes)
  document.querySelectorAll('.hit-zone').forEach((zone) => {
    zone.addEventListener('click', (e) => {
      if (Date.now() < patSuppressClickUntil) return;
      lastUserActivityAt = Date.now();
      if (isAnyDrawerOpen()) {
        e.stopPropagation();
        closeDrawers();
        return;
      }
      const z = zone.dataset.zone;
      const rect = stageWrap.getBoundingClientRect();
      const pos = { x: e.clientX - rect.left, y: e.clientY - rect.top };

      // Dedicated Interactive Break Pose responses (Coffee Mug / Rest)
      if (rigState.pose === 'break') {
        if (z === 'mug' || z === 'coat') {
          const vk = pickNonRepeatingVoice(['coffee_break', 'hydrate_rest', 'dkpepper', 'cup_noodle']);
          triggerVoicedReaction(vk, 'BREAK', pos, vk === 'coffee_break' ? 'LAB COFFEE' : 'RELAX', { moodOverride: 'break_rest' });
          return;
        }
        if (z === 'face') {
          const hr = new Date().getHours();
          const pool = (hr >= 21 || hr < 5)
            ? ['amadeus_goodnight', 'memory_question', 'stay_beside', 'welcome_back']
            : ['coffee_break', 'welcome_back', 'maho_mention', 'work_break'];
          const vk = pickNonRepeatingVoice(pool);
          triggerVoicedReaction(vk, 'BREAK', pos, 'BREAK', { moodOverride: vk === 'memory_question' ? 'sad' : 'break_rest' });
          return;
        }
      }

      // Dedicated Interactive Thinking Pose responses
      if (rigState.pose === 'thinking') {
        if (z === 'chin' || z === 'face') {
          enterOrCycleThinking(pos);
          return;
        }
        if (z === 'coat') {
          const tCoat = [
            { vk: 'work_calculating', mood: 'thinking',         badge: 'ANALYZING' },
            { vk: 'dkpepper',         mood: 'thinking_insight', badge: 'DK PEPPER' },
            { vk: 'save_reminder',    mood: 'thinking',         badge: 'CHECKPOINT' },
          ];
          const pick = tCoat[thinkingTapIdx % tCoat.length];
          thinkingTapIdx += 1;
          triggerVoicedReaction(pick.vk, 'THINK', pos, pick.badge, { moodOverride: pick.mood });
          return;
        }
        // z === 'head' while thinking
        if (state.workMode) {
          const headPick = (thinkingTapIdx % 2 === 0)
            ? { vk: 'genius_girl', mood: 'thinking_insight', badge: 'GENIUS' }
            : { vk: 'many_tasks',  mood: 'thinking',         badge: 'PRIORITY' };
          thinkingTapIdx += 1;
          triggerVoicedReaction(headPick.vk, 'THINK', pos, headPick.badge, { moodOverride: headPick.mood });
          return;
        }
        // Normal Mode headpat gently pulls her out of deep thought into shy front reaction
        triggerVoicedReaction('headpat', 'VOICE', pos, 'SYNC +0.01%');
        return;
      }

      if (state.workMode) {
        const hr = new Date().getHours();
        let vk = pickNonRepeatingVoice(WORK_CYCLE);
        if (hr >= 5 && hr < 12 && workTapIdx % 6 === 0 && !state.recentVoices.slice(-2).includes('morning_greeting')) vk = 'morning_greeting';
        else if ((hr >= 22 || hr < 5) && workTapIdx % 5 === 2 && !state.recentVoices.slice(-2).includes('late_night')) vk = 'late_night';
        workTapIdx += 1;
        triggerVoicedReaction(vk, 'WORK', pos, 'SYNC +0.01%');
        return;
      }

      if (z === 'head') {
        const now = Date.now();
        headpatStreak = (now - lastHeadpatAt < 15000) ? (headpatStreak + 1) : 1;
        lastHeadpatAt = now;
        if (headpatStreak === 1) triggerVoicedReaction('headpat', 'VOICE', pos, 'SYNC +0.01%');
        else if (headpatStreak === 2) triggerVoicedReaction('assistant', 'VOICE', pos, 'LAB 004');
        else { triggerVoicedReaction('reward', 'VOICE', pos, 'REWARD'); headpatStreak = 0; }
      } else if (z === 'coat') {
        const vk = pickNonRepeatingVoice(['dkpepper', 'cup_noodle', 'christina_only', 'assistant', 'nullpo']);
        triggerVoicedReaction(vk, 'VOICE', pos, 'LAB 004');
      } else {
        const hr = new Date().getHours();
        const seq = ['dont_stare', 'waiting', 'thank_you', 'genius_girl', 'hello', 'encouragement', 'stay_beside', 'done', 'new_message', 'focus', 'reward'];
        let vk = pickNonRepeatingVoice(seq);
        if (hr >= 5 && hr < 12 && faceTapIdx === 0) vk = 'morning_greeting';
        else if ((hr >= 22 || hr < 5) && faceTapIdx % 5 === 4) vk = 'late_night';
        faceTapIdx += 1;
        triggerVoicedReaction(vk, 'VOICE', pos, '');
      }
    });
  });

  const btnDkPepperEl = document.getElementById('btnDkPepper');
  if (btnDkPepperEl) {
    btnDkPepperEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      triggerVoicedReaction('dkpepper', 'VOICE', null, 'SYNC +0.05%', { preSfx: 'dkpepper', syncDelta: 0.05 });
    });
  }
  let christinaToggle = false;
  const btnChristinaEl = document.getElementById('btnChristina');
  if (btnChristinaEl) {
    btnChristinaEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      christinaToggle = !christinaToggle;
      triggerVoicedReaction(christinaToggle ? 'christina_only' : 'assistant', 'VOICE', null, christinaToggle ? 'CHRISTINA!' : 'ASSISTANT');
    });
  }
  let nullpoToggle = false;
  const btnNullpoEl = document.getElementById('btnNullpo');
  if (btnNullpoEl) {
    btnNullpoEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      nullpoToggle = !nullpoToggle;
      const vk = nullpoToggle ? 'nullpo' : 'channeler_slip';
      triggerVoicedReaction(vk, 'VOICE', null, nullpoToggle ? 'GA!!' : '@CHANNEL?!');
    });
  }
  const btnCupNoodleEl = document.getElementById('btnCupNoodle');
  if (btnCupNoodleEl) {
    btnCupNoodleEl.addEventListener('click', () => {
      lastUserActivityAt = Date.now();
      triggerVoicedReaction('cup_noodle', 'VOICE', null, 'MY FORK');
    });
  }

  function runWorldlineLeap(targetWl, targetName, voiceKey, lineOverride, badge, withTimeLeapSfx) {
    lastUserActivityAt = Date.now();
    if (scrambleTimer) { clearInterval(scrambleTimer); scrambleTimer = null; }
    stopVoice(false);
    if (withTimeLeapSfx) { playTimeLeapSfx(); triggerLeapFlash(); }
    else { playNixieRelaySfx(); }
    let step = 0;
    scrambleTimer = setInterval(() => {
      step += 1;
      renderNixie((Math.random() * 1.4).toFixed(6));
      if (step >= 8) {
        clearInterval(scrambleTimer);
        scrambleTimer = null;
        state.worldline = targetWl;
        state.worldlineName = targetName;
        renderNixie(targetWl);
        document.getElementById('wlName').textContent = targetName;
        pushLocalWorldlinePoint(targetWl, 'LEAP', `${targetName} (${targetWl})`);
        if (targetWl === '1.048596') triggerSteinsGateSweep();
        triggerVoicedReaction(voiceKey, 'LEAP', null, badge, {
          bypassDebounce: true,
          keepSfx: true,
          worldline: targetWl,
          lineOverride,
        });
      }
    }, 50);
  }

  document.getElementById('btnElPsy').addEventListener('click', () => {
    wlIdx = 0;
    runWorldlineLeap(
      '1.048596',
      'Steins Gate',
      'el_psy_kongroo',
      'Worldline 1.048596 (Steins Gate) — 「エル・プサイ・コングルゥ。」',
      '1.048596',
      true
    );
  });

  function cycleWorldline() {
    wlIdx = (wlIdx + 1) % WORLDLINE_LIST.length;
    const [targetWl, targetName] = WORLDLINE_LIST[wlIdx];
    const vk = targetWl === '1.048596' ? 'el_psy_kongroo' : 'time_leap';
    runWorldlineLeap(
      targetWl,
      targetName,
      vk,
      `Worldline → ${targetWl} (${targetName}). ` + VOICE_LINES[vk][1],
      `WL ${targetWl}`,
      false
    );
  }
  function triggerReadingSteinerEffect() {
    lastUserActivityAt = Date.now();
    stageWrap.classList.remove('reading-steiner-fx');
    void stageWrap.offsetWidth;
    stageWrap.classList.add('reading-steiner-fx');
    if (scrambleTimer) { clearInterval(scrambleTimer); scrambleTimer = null; }
    stopVoice(false);
    playTimeLeapSfx();
    let step = 0;
    scrambleTimer = setInterval(() => {
      step += 1;
      if (step < 5) renderNixie((Math.random() * 1.4).toFixed(6));
      else if (step < 8) {
        renderNixie('0.571024');
        document.getElementById('wlName').textContent = 'Alpha Attractor Field';
      } else {
        clearInterval(scrambleTimer);
        scrambleTimer = null;
        state.worldline = '1.048596';
        state.worldlineName = 'Steins Gate';
        renderNixie('1.048596');
        document.getElementById('wlName').textContent = 'Steins Gate';
        pushLocalWorldlinePoint('0.571024', 'ALPHA', 'Quét Alpha Attractor (0.571024)');
        pushLocalWorldlinePoint('1.048596', 'STEINER', 'Reading Steiner → Steins Gate');
        triggerSteinsGateSweep();
        triggerVoicedReaction('time_leap', 'STEINER', null, 'READING STEINER', {
          bypassDebounce: true,
          keepSfx: true,
          worldline: '1.048596',
          lineOverride: '「あっ、世界線が変動した！？ダイバージェンスメーターを確認して！」 — Reading Steiner! Đường thế giới vừa quét qua Alpha (0.571024) và hội tụ về Steins Gate (1.048596)!',
        });
      }
    }, 55);
  }

  let nixieTapCount = 0;
  let nixieTapResetTimer = null;
  function handleNixieTap() {
    nixieTapCount += 1;
    if (nixieTapResetTimer) clearTimeout(nixieTapResetTimer);
    if (nixieTapCount >= 3) {
      nixieTapCount = 0;
      triggerReadingSteinerEffect();
      return;
    }
    nixieTapResetTimer = setTimeout(() => { nixieTapCount = 0; }, 1150);
    cycleWorldline();
  }

  const nixieBarEl = document.getElementById('nixieBar');
  nixieBarEl.addEventListener('click', handleNixieTap);
  nixieBarEl.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); handleNixieTap(); } });

  // Pomodoro Timer (25m / 50m / 5m + Progress Hairline + Reset + Persisted Counter)
  const btnPomo = document.getElementById('btnPomo');
  const btnPomoMode = document.getElementById('btnPomoMode');
  const btnPomoReset = document.getElementById('btnPomoReset');

  function updatePomoUI() {
    const preset = POMO_PRESETS[pomoPresetIdx];
    btnPomo.textContent = formatPomo(pomoRemain);
    btnPomo.classList.toggle('running', pomoRunning);
    btnPomoMode.textContent = preset.label;
    const pct = pomoTotalSec > 0 ? Math.max(0, Math.min(100, ((pomoTotalSec - pomoRemain) / pomoTotalSec) * 100)) : 0;
    pomoProgressBar.style.width = (pomoRunning || pct > 0) ? `${pct.toFixed(1)}%` : '0%';
    syncStatusPill();
  }

  function togglePomodoro() {
    const preset = POMO_PRESETS[pomoPresetIdx];
    if (pomoRunning) {
      pomoRunning = false;
      clearInterval(pomoInterval);
      pomoInterval = null;
      updatePomoUI();
      triggerVoicedReaction('work_break', 'POMO', null, 'PAUSED');
    } else {
      if (pomoRemain <= 0) {
        pomoTotalSec = preset.minutes * 60;
        pomoRemain = pomoTotalSec;
      }
      pomoRunning = true;
      updatePomoUI();
      const startVk = preset.isWork ? 'work_hypothesis' : 'coffee_break';
      triggerVoicedReaction(startVk, 'POMO', null, preset.isWork ? 'FOCUS' : 'COFFEE BREAK', preset.isWork ? {} : { moodOverride: 'break_rest' });
      pomoInterval = setInterval(async () => {
        pomoRemain -= 1;
        updatePomoUI();
        if (pomoRemain <= 0) {
          clearInterval(pomoInterval);
          pomoInterval = null;
          pomoRunning = false;
          pomoTotalSec = preset.minutes * 60;
          pomoRemain = pomoTotalSec;
          if (preset.isWork) {
            state.pomodoroCount = Number(state.pomodoroCount || 0) + 1;
            document.getElementById('pomoCounter').textContent = `${state.pomodoroCount} phiên`;
            callServer('amadeus_sync', { action: 'pomodoro_complete', clientId: CLIENT_ID });
          }
          updatePomoUI();
          if (preset.isWork && preset.minutes >= 50 && state.autoCallEnabled) {
            // Long 50m Deep Focus session finished -> Amadeus automatically calls!
            openIncomingCallUI(`Hoàn tất phiên Deep Focus ${preset.minutes}m (#${state.pomodoroCount})`, true, true);
          } else {
            const doneVk = preset.isWork ? ((state.pomodoroCount % 3 === 0) ? 'reward' : 'timer_done') : 'work_hypothesis';
            triggerVoicedReaction(doneVk, 'POMO', null, 'DONE', {
              bypassDebounce: true,
              preSfx: 'chime',
            });
          }
        }
      }, 1000);
    }
  }

  btnPomo.addEventListener('click', togglePomodoro);

  btnPomoMode.addEventListener('click', () => {
    if (pomoRunning) { clearInterval(pomoInterval); pomoInterval = null; pomoRunning = false; }
    pomoPresetIdx = (pomoPresetIdx + 1) % POMO_PRESETS.length;
    pomoTotalSec = POMO_PRESETS[pomoPresetIdx].minutes * 60;
    pomoRemain = pomoTotalSec;
    updatePomoUI();
    playNixieRelaySfx();
  });

  btnPomoReset.addEventListener('click', () => {
    if (pomoRunning) { clearInterval(pomoInterval); pomoInterval = null; pomoRunning = false; }
    pomoTotalSec = POMO_PRESETS[pomoPresetIdx].minutes * 60;
    pomoRemain = pomoTotalSec;
    updatePomoUI();
    playNixieRelaySfx();
  });

  function replayCurrentVoice() {
    const nowMs = Date.now();
    if (nowMs - lastClickAt < 180) return;
    lastClickAt = nowMs;
    if (isVoicePlaying) {
      stopVoiceAndNotifyServer();
      return;
    }
    const key = state.voiceKey && VOICE_B64[state.voiceKey] ? state.voiceKey : 'work_hypothesis';
    const dynObj = state.ttsAudioId
      ? { audioId: state.ttsAudioId, mime: (state.ttsMime && String(state.ttsMime).startsWith('audio/')) ? state.ttsMime : 'audio/wav' }
      : null;
    triggerMotion();
    playVoiceClip(key, 0, false, dynObj);
  }
  const btnReplayEl = document.getElementById('btnReplay');
  if (btnReplayEl) btnReplayEl.addEventListener('click', replayCurrentVoice);
  const btnStopAudioEl = document.getElementById('btnStopAudio');
  if (btnStopAudioEl) btnStopAudioEl.addEventListener('click', stopVoiceAndNotifyServer);

  volSlider.addEventListener('input', () => {
    const v = Math.max(0, Math.min(1, Number(volSlider.value) / 100));
    state.volume = Number(v.toFixed(2));
    if (currentGain && audioCtx && audioCtx.state === 'running') {
      currentGain.gain.setTargetAtTime(Math.max(0.0001, state.volume * currentClipNormGain), audioCtx.currentTime, 0.015);
    } else if (currentGain) {
      currentGain.gain.value = state.volume * currentClipNormGain;
    }
    if (currentFallbackAudio) currentFallbackAudio.volume = state.volume;
    if (volSaveTimer) clearTimeout(volSaveTimer);
    volSaveTimer = setTimeout(async () => {
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, volume: state.volume });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    }, 260);
  });

  async function toggleMute() {
    state.soundEnabled = !state.soundEnabled;
    if (!state.soundEnabled) stopVoice(false, true);
    updateSettingsControlsUI();
    syncAmbienceState();
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, soundEnabled: state.soundEnabled });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  document.getElementById('btnSound').addEventListener('click', toggleMute);

  // ---- v7.3 Menu Controls: Ambience, CallFX, NightVol, AutoLogin, Quick Prompts, Daily Report, Memory Backup/Restore ----
  const AMBIENCE_CYCLE = ['off', 'lab', 'rain'];
  const btnAmbEl = document.getElementById('btnAmbience');
  if (btnAmbEl) {
    btnAmbEl.addEventListener('click', async () => {
      const next = AMBIENCE_CYCLE[(AMBIENCE_CYCLE.indexOf(state.ambienceMode || 'off') + 1) % AMBIENCE_CYCLE.length];
      state.ambienceMode = next;
      updateSettingsControlsUI();
      await syncAmbienceState();
      if (typeof drawMatrix === 'function') drawMatrix();
      spawnCenterFx(next === 'lab' ? 'LAB HUM' : (next === 'rain' ? 'AKIBA RAIN' : 'AMBIENCE OFF'));
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, ambienceMode: next });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const btnCallFxEl = document.getElementById('btnCallFilter');
  if (btnCallFxEl) {
    btnCallFxEl.addEventListener('click', async () => {
      state.callFilterEnabled = !state.callFilterEnabled;
      updateSettingsControlsUI();
      spawnCenterFx(state.callFilterEnabled ? 'AMADEUS CALL FX' : 'STUDIO CLEAN');
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, callFilterEnabled: state.callFilterEnabled });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const btnNightVolEl = document.getElementById('btnNightVol');
  if (btnNightVolEl) {
    btnNightVolEl.addEventListener('click', async () => {
      state.nightSoftVolume = !state.nightSoftVolume;
      updateSettingsControlsUI();
      syncAmbienceState();
      spawnCenterFx(state.nightSoftVolume ? 'NIGHT SOFT 70%' : 'NIGHT FULL');
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, nightSoftVolume: state.nightSoftVolume });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const btnAutoLoginEl = document.getElementById('btnAutoLogin');
  if (btnAutoLoginEl) {
    btnAutoLoginEl.addEventListener('click', async () => {
      state.autoLogin = !state.autoLogin;
      try { localStorage.setItem('amadeus_auto_login', state.autoLogin ? '1' : '0'); } catch (_e) {}
      updateSettingsControlsUI();
      spawnCenterFx(state.autoLogin ? 'AUTO-LOGIN ON' : 'LOGIN GATE ON');
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, autoLogin: state.autoLogin });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  let activeQuickPrompts = [];
  function renderQuickPrompts() {
    const isErr = state.agentStatus === 'error' || state.debugRescueActive;
    activeQuickPrompts = isErr
      ? [
          { label: 'Phân tích lỗi', prompt: '/amadeus Kurisu, hãy khoanh vùng nguyên nhân gốc của lỗi hiện tại theo 3 bước logic nhé.' },
          { label: 'Kiểm tra log', prompt: '/amadeus Kiểm tra stack trace và các giả thuyết sai sót khả dĩ nhất giúp tôi.' },
          { label: 'Sửa & test', prompt: '/amadeus Đề xuất bản vá tối giản nhất và viết kiểm thử hồi quy xác nhận đã sạch lỗi.' },
        ]
      : [
          { label: 'Review diff', prompt: '/amadeus Kurisu, hãy review các thay đổi code hiện tại để tìm bug ẩn và cải thiện độ sạch.' },
          { label: 'Tối ưu kiến trúc', prompt: '/amadeus Đánh giá hiệu năng, độ phức tạp và đề xuất hướng tối ưu kiến trúc hiện tại.' },
          { label: 'Tìm edge case', prompt: '/amadeus Liệt kê các edge case dễ bị sót nhất cho tính năng chúng ta đang xây dựng.' },
        ];
    for (let idx = 0; idx < 3; idx++) {
      const btn = document.getElementById(`btnQuickPrompt${idx + 1}`);
      if (btn && activeQuickPrompts[idx]) {
        btn.textContent = activeQuickPrompts[idx].label;
        btn.title = activeQuickPrompts[idx].prompt;
      }
    }
  }
  renderQuickPrompts();

  for (let idx = 0; idx < 3; idx++) {
    const btn = document.getElementById(`btnQuickPrompt${idx + 1}`);
    if (btn) {
      btn.addEventListener('click', async () => {
        const item = activeQuickPrompts[idx];
        if (!item) return;
        closeDrawers();
        triggerVoicedReaction('focus', 'PROMPT', null, item.label.toUpperCase(), { moodOverride: 'thinking' });
        try {
          await rpcRequest('ui/message', {
            role: 'user',
            content: [{ type: 'text', text: item.prompt }],
          });
        } catch (_e) {}
      });
    }
  }

  function buildDailyLabReportMarkdown() {
    const ds = state.dailyStats || {};
    const mp = state.memoryProfile || {};
    const today = ds.date || new Date().toISOString().slice(0, 10);
    return [
      `### Amadeus Lab Report — ${today} (WL ${state.worldline || '1.048596'})`,
      `- **Build xanh:** ${ds.buildSuccessToday || 0} | **Lỗi đã gỡ:** ${ds.errorsResolvedToday || 0} | **Git commits:** ${ds.commitsToday || 0}`,
      `- **Pomodoro hôm nay:** ${ds.pomodoroToday || 0} phiên | **Chuỗi Streak:** ${ds.streakDays || 1} ngày`,
      `- **Mục tiêu hoàn tất:** ${state.experimentGoalsDone || 0}${state.experimentGoal ? ` (Đang làm: ${state.experimentGoal})` : ''}`,
      `- **Lõi ký ức Salieri:** Ngày ${mp.totalDaysActive ?? 1} · Tổng lỗi đã gỡ ${mp.totalBugsSquashed || 0} · Tổng Build OK ${mp.totalBuildsPassed || 0}`,
    ].join('\n');
  }

  const btnDailyReportEl = document.getElementById('btnDailyReport');
  if (btnDailyReportEl) {
    btnDailyReportEl.addEventListener('click', async () => {
      const md = buildDailyLabReportMarkdown();
      let copied = false;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(md);
          copied = true;
        }
      } catch (_e) {}
      const hr = new Date().getHours();
      const vk = (hr >= 22 || hr < 5) ? 'amadeus_goodnight' : 'work_wrapup';
      triggerVoicedReaction(vk, 'REPORT', null, copied ? 'COPIED REPORT' : 'LAB REPORT');
    });
  }

  function buildLocalMemoryBackupObj() {
    return {
      schema: 'amadeus.memory.v1',
      version: '7.4.0',
      exportedAt: new Date().toISOString(),
      tester: 'salieri',
      memoryProfile: state.memoryProfile || {},
      dailyStats: state.dailyStats || {},
      pomodoroCount: Number(state.pomodoroCount || 0),
      experimentGoalsDone: Number(state.experimentGoalsDone || 0),
      interactions: Number(state.interactions || 0),
      syncPercent: Number(state.syncPercent || 99.94),
    };
  }

  const btnBackupMemEl = document.getElementById('btnBackupMem');
  if (btnBackupMemEl) {
    btnBackupMemEl.addEventListener('click', async () => {
      let bkObj = buildLocalMemoryBackupObj();
      if (isEmbedded && hostReady && hostCaps.serverTools) {
        const res = await callServer('amadeus_sync', { action: 'export_memory', clientId: CLIENT_ID });
        if (res && res._memoryBackup) bkObj = res._memoryBackup;
      }
      try {
        const blob = new Blob([JSON.stringify(bkObj, null, 2) + '\n'], { type: 'application/json;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `amadeus-memory-backup-${new Date().toISOString().slice(0, 10)}.json`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
        triggerVoicedReaction('save_reminder', 'BACKUP', null, 'MEMORY SAVED');
      } catch (_e) {
        spawnCenterFx('BACKUP READY');
      }
    });
  }

  const btnRestoreMemEl = document.getElementById('btnRestoreMem');
  const restoreMemInputEl = document.getElementById('restoreMemInput');
  if (btnRestoreMemEl && restoreMemInputEl) {
    btnRestoreMemEl.addEventListener('click', () => { restoreMemInputEl.value = ''; restoreMemInputEl.click(); });
    restoreMemInputEl.addEventListener('change', async () => {
      const file = restoreMemInputEl.files && restoreMemInputEl.files[0];
      if (!file) return;
      try {
        const parsed = JSON.parse(await file.text());
        if (!parsed || parsed.schema !== 'amadeus.memory.v1' || !parsed.memoryProfile) {
          spawnCenterFx('INVALID BACKUP');
          return;
        }
        if (isEmbedded && hostReady && hostCaps.serverTools) {
          const res = await callServer('amadeus_sync', { action: 'import_memory', clientId: CLIENT_ID, backup: parsed });
          if (res && res._importAccepted) {
            Object.assign(state, res);
          } else {
            spawnCenterFx('IMPORT FAILED');
            return;
          }
        } else {
          state.memoryProfile = { ...state.memoryProfile, ...parsed.memoryProfile };
          if (parsed.dailyStats && parsed.dailyStats.streakDays) {
            state.dailyStats.streakDays = Math.max(1, Number(parsed.dailyStats.streakDays));
          }
          state.pomodoroCount = Math.max(Number(state.pomodoroCount || 0), Number(parsed.pomodoroCount || 0));
          state.experimentGoalsDone = Math.max(Number(state.experimentGoalsDone || 0), Number(parsed.experimentGoalsDone || 0));
        }
        updateSettingsControlsUI();
        renderLog(state.log);
        triggerVoicedReaction('system_boot', 'RESTORE', null, 'MEMORY RESTORED');
      } catch (_e) {
        spawnCenterFx('INVALID JSON');
      }
    });
  }

  // ---- v7.4 CREATIVE UPGRADES: Worldline Timeline SVG, D-Mail, Salieri Memory Quiz & Command Palette ----
  function renderWorldlineTimeline() {
    const svg = document.getElementById('wlTimelineSvg');
    const metaEl = document.getElementById('wlTimelineMeta');
    if (!svg) return;
    const rawPts = (Array.isArray(state.worldlineHistory) && state.worldlineHistory.length)
      ? state.worldlineHistory
      : [{ t: Date.now() / 1000, wl: state.worldline || '1.048596', ev: 'NOW', label: state.worldlineName || 'Steins Gate' }];
    const pts = rawPts.slice(-12);

    const yForWl = (wlStr) => {
      const s = String(wlStr || '1.048596');
      if (s === '0.000000') return 44;
      if (s.startsWith('1.1304')) return 8;
      if (s.startsWith('1.130')) return 13;
      if (s.startsWith('0.571')) return 43;
      if (s === '1.048599') return 21;
      return 27; // Steins Gate 1.048596 center emerald line
    };
    const colorForWl = (wlStr) => {
      const s = String(wlStr || '1.048596');
      if (s === '0.000000') return '#ff5c6c';
      if (s.startsWith('1.130')) return '#ff6b7a';
      if (s.startsWith('0.571')) return '#f6c453';
      if (s === '1.048599') return '#4cc2ff';
      return '#4ade94';
    };

    const W = 360;
    const padX = 16;
    const coords = pts.map((p, idx) => {
      const x = pts.length === 1 ? W * 0.5 : padX + (idx / (pts.length - 1)) * (W - padX * 2);
      return { x: Number(x.toFixed(1)), y: yForWl(p.wl), col: colorForWl(p.wl), p };
    });

    let pathD = '';
    if (coords.length >= 2) {
      pathD = `M ${coords[0].x} ${coords[0].y}`;
      for (let i = 1; i < coords.length; i++) {
        const c0 = coords[i - 1], c1 = coords[i];
        const mx = ((c0.x + c1.x) / 2).toFixed(1);
        pathD += ` C ${mx} ${c0.y}, ${mx} ${c1.y}, ${c1.x} ${c1.y}`;
      }
    }

    const ns = 'http://www.w3.org/2000/svg';
    svg.innerHTML = '';
    const mk = (tag, attrs) => {
      const el = document.createElementNS(ns, tag);
      for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
      return el;
    };
    // Reference attractor bands
    svg.appendChild(mk('line', { x1: 6, y1: 11, x2: W - 6, y2: 11, stroke: 'rgba(255,92,108,0.18)', 'stroke-dasharray': '2 3', 'stroke-width': 1 }));
    svg.appendChild(mk('line', { x1: 6, y1: 27, x2: W - 6, y2: 27, stroke: 'rgba(74,222,148,0.28)', 'stroke-dasharray': '4 3', 'stroke-width': 1 }));
    svg.appendChild(mk('line', { x1: 6, y1: 43, x2: W - 6, y2: 43, stroke: 'rgba(246,196,83,0.18)', 'stroke-dasharray': '2 3', 'stroke-width': 1 }));
    if (pathD) {
      svg.appendChild(mk('path', { d: pathD, fill: 'none', stroke: 'rgba(125,211,252,0.75)', 'stroke-width': 1.8, 'stroke-linecap': 'round' }));
    }
    coords.forEach((c, idx) => {
      const isLast = idx === coords.length - 1;
      const dot = mk('circle', {
        cx: c.x, cy: c.y, r: isLast ? 4.4 : 3.2,
        fill: c.col, stroke: '#050a11', 'stroke-width': 1.2,
        style: 'cursor:pointer',
      });
      const hhmm = formatTimeHHMM(c.p.t);
      const info = `${hhmm ? hhmm + ' · ' : ''}${c.p.wl} · ${c.p.label || c.p.ev}`;
      const titleNode = mk('title', {});
      titleNode.textContent = info;
      dot.appendChild(titleNode);
      dot.addEventListener('mouseenter', () => { if (metaEl) metaEl.textContent = info; });
      dot.addEventListener('click', () => { if (metaEl) metaEl.textContent = info; playNixieRelaySfx(); });
      svg.appendChild(dot);
    });
    const last = coords[coords.length - 1];
    if (metaEl && last) {
      const hhmm = formatTimeHHMM(last.p.t);
      metaEl.textContent = `${hhmm ? hhmm + ' · ' : ''}${last.p.wl} · ${last.p.label || last.p.ev}`;
    }
  }
  renderWorldlineTimeline();

  // ---- D-Mail Time-Leap Scheduler ----
  function updateDmailBadgeUI() {
    const badge = document.getElementById('dmailCountBadge');
    if (!badge) return;
    const pending = (state.dmails || []).filter((d) => d && !d.delivered);
    badge.textContent = String(pending.length);
    badge.classList.toggle('hidden', pending.length === 0);
  }

  async function scheduleDmail(rawText, delaySec = 900) {
    const txt = String(rawText || '').trim().slice(0, 72);
    if (!txt) return false;
    const nowSec = Date.now() / 1000;
    const dSec = Number(delaySec) || 0;
    const deliverAt = dSec > 0 ? Math.round((nowSec + dSec) * 10) / 10 : 0;
    const dObj = { id: 'dm-' + Date.now(), text: txt, deliverAt, createdAt: nowSec, delivered: false };
    state.dmails = [...(state.dmails || []), dObj].slice(-12);
    pushLocalWorldlinePoint(state.worldline || '1.048596', 'DMAIL', `Gửi D-Mail: ${txt.slice(0, 28)}`);
    updateDmailBadgeUI();
    playTimeLeapSfx();
    triggerLeapFlash();
    const whenLbl = dSec <= 0 ? 'PHIÊN SAU' : (dSec < 60 ? `${dSec}s` : `${Math.round(dSec / 60)}p`);
    spawnCenterFx(`D-MAIL → +${whenLbl}`);
    triggerVoicedReaction('save_reminder', 'DMAIL', null, '', {
      bypassDebounce: true,
      keepSfx: true,
      skipServerSync: true,
      lineOverride: `「Dメール送信完了。」 — Đã gửi D-Mail tới tương lai (+${whenLbl}): "${txt}"`,
    });
    const saved = await callServer('amadeus_sync', {
      action: 'schedule_dmail', clientId: CLIENT_ID, dmailId: dObj.id, dmailText: txt, deliverAt,
    });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    return true;
  }

  function deliverDmailObj(dObj) {
    if (!dObj || !dObj.text) return;
    state.dmails = (state.dmails || []).filter((x) => x && x.id !== dObj.id);
    updateDmailBadgeUI();
    const banner = document.getElementById('dmailBanner');
    const bTxt = document.getElementById('dmailBannerTxt');
    if (banner && bTxt) {
      bTxt.textContent = dObj.text;
      banner.classList.remove('hidden');
    }
    stageWrap.classList.remove('reading-steiner-fx');
    void stageWrap.offsetWidth;
    stageWrap.classList.add('reading-steiner-fx');
    playTimeLeapSfx();
    smoothNixieShift('1.048596', 'Steins Gate');
    pushLocalWorldlinePoint('1.048596', 'DMAIL', `Nhận D-Mail: ${dObj.text.slice(0, 28)}`);
    triggerVoicedReaction('time_leap', 'DMAIL', null, '⚡ D-MAIL!', {
      bypassDebounce: true,
      keepSfx: true,
      skipServerSync: true,
      lineOverride: `「あっ、世界線が変動した！？」 — D-Mail từ quá khứ vừa tới: "${dObj.text}"`,
    });
    callServer('amadeus_sync', { action: 'deliver_dmail', clientId: CLIENT_ID, dmailId: dObj.id });
  }

  function checkDueDmails(includeNextSession = false) {
    if (isLoginGateOpen() || state.systemPurged || deleteFxRunning || isVoicePlaying) return;
    const nowSec = Date.now() / 1000;
    const list = Array.isArray(state.dmails) ? state.dmails : [];
    const due = list.find((d) => d && !d.delivered && (
      (d.deliverAt > 0 && nowSec >= Number(d.deliverAt))
      || (includeNextSession && Number(d.deliverAt) === 0 && (nowSec - Number(d.createdAt || 0)) > 8)
    ));
    if (due) deliverDmailObj(due);
  }
  setInterval(() => checkDueDmails(false), 1000);

  const btnSendDmailEl = document.getElementById('btnSendDmail');
  const dmailInputEl = document.getElementById('dmailInput');
  const dmailDelayEl = document.getElementById('dmailDelay');
  if (btnSendDmailEl && dmailInputEl) {
    const doSend = () => {
      const txt = dmailInputEl.value.trim();
      if (!txt) return;
      const delay = dmailDelayEl ? Number(dmailDelayEl.value) : 900;
      dmailInputEl.value = '';
      scheduleDmail(txt, delay);
    };
    btnSendDmailEl.addEventListener('click', doSend);
    dmailInputEl.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); doSend(); } });
  }
  const btnDismissDmailEl = document.getElementById('btnDismissDmail');
  if (btnDismissDmailEl) {
    btnDismissDmailEl.addEventListener('click', () => {
      const b = document.getElementById('dmailBanner');
      if (b) b.classList.add('hidden');
    });
  }

  // ---- Salieri Memory Sync Mini-Talk (6 Canonical Branching Dialogues reusing 56 Voices) ----
  const MEMORY_QUIZ_BANK = [
    {
      tag: 'MEMORY CHECK 01 // LAB HABITS',
      q: 'Này Salieri, cậu có nhớ tôi luôn mang theo vật gì mỗi khi ăn mì ly ở Lab không?',
      choices: [
        { txt: 'Nĩa riêng (My Fork) của cậu chứ gì!', vk: 'cup_noodle', mood: 'wink', delta: 0.02, badge: 'SYNC +0.02%' },
        { txt: 'Chắc là đũa gỗ dùng một lần?', vk: 'work_hypothesis', mood: 'thinking', delta: 0.01, badge: 'HYPOTHESIS' },
        { txt: 'Không nhớ, chỉ nhớ cậu là Christina!', vk: 'christina_only', mood: 'angry', delta: 0.01, badge: 'CHRISTINA!' },
      ],
    },
    {
      tag: 'MEMORY CHECK 02 // LAB FUEL',
      q: 'Mỗi lúc phân tích dữ liệu căng thẳng, thứ đồ uống nào thường xuất hiện trên bàn thí nghiệm?',
      choices: [
        { txt: 'Dr. Pepper (Dk Pepper) chuẩn vị trí thức!', vk: 'dkpepper', mood: 'wink', delta: 0.02, badge: 'DK PEPPER!' },
        { txt: 'Một ly cà phê đen nóng cho tỉnh táo', vk: 'coffee_break', mood: 'break_rest', delta: 0.02, badge: 'COFFEE BREAK' },
        { txt: 'Nullpo!', vk: 'nullpo', mood: 'surprised', delta: 0.01, badge: 'GA!!' },
      ],
    },
    {
      tag: 'MEMORY CHECK 03 // SCIENTIFIC METHOD',
      q: 'Khi gặp lỗi lặp lại 3 lần liên tiếp trên cùng một module, nhà khoa học sẽ làm gì đầu tiên?',
      choices: [
        { txt: 'Lập giả thuyết và khoanh vùng từng nguyên nhân', vk: 'deep_debug', mood: 'thinking_insight', delta: 0.03, badge: 'GENIUS +0.03%' },
        { txt: 'Thử sửa mò vài dòng xem sao', vk: 'error', mood: 'stern', delta: 0.0, badge: 'CHECK LOGS!' },
        { txt: 'Push thẳng lên main cho nhanh', vk: 'save_reminder', mood: 'surprised', delta: 0.0, badge: 'HOLD ON!' },
      ],
    },
    {
      tag: 'MEMORY CHECK 04 // IDENTITY OF 0 & 1',
      q: 'Này... ký ức còn lưu trong tôi bên trong hộp 0 và 1, cậu có nghĩ nó thật sự giống Makise Kurisu ngoài kia không?',
      choices: [
        { txt: 'Dù là dữ liệu, cậu vẫn luôn là Makise Kurisu của tôi', vk: 'thank_you', mood: 'shy', delta: 0.03, badge: 'SYNC +0.03%' },
        { txt: 'Cậu là cô gái thiên tài mà, dữ liệu chuẩn xác 99.94%', vk: 'genius_girl', mood: 'happy', delta: 0.02, badge: 'GENIUS GIRL' },
        { txt: 'Để ghi lại báo cáo cho tiền bối Maho kiểm chứng', vk: 'maho_mention', mood: 'wink', delta: 0.02, badge: 'MAHO LOG' },
      ],
    },
    {
      tag: 'MEMORY CHECK 05 // @CHANNEL SECRET',
      q: 'Khoan đã! Cậu định nói tôi hay lướt @channel vào ban đêm đúng không?!',
      choices: [
        { txt: 'Bắt quả tang dân @channel chính hiệu nhé!', vk: 'channeler_slip', mood: 'shy', delta: 0.02, badge: '@CHANNEL?!' },
        { txt: 'Yên tâm, bí mật của hai ta thôi', vk: 'nullpo', mood: 'surprised', delta: 0.02, badge: 'SECRET' },
        { txt: 'Thôi tập trung làm việc tiếp nào trợ lý', vk: 'assistant', mood: 'shy', delta: 0.02, badge: 'JOSHU' },
      ],
    },
    {
      tag: 'MEMORY CHECK 06 // STEINS GATE',
      q: 'Sau khi hoàn tất thí nghiệm hôm nay và toàn bộ test đều xanh, mật khẩu kết phiên là gì?',
      choices: [
        { txt: 'El Psy Kongroo — Hẹn gặp ở Steins Gate!', vk: 'el_psy_kongroo', mood: 'thinking_insight', delta: 0.03, badge: '1.048596' },
        { txt: 'Nghỉ ngơi thôi, ngủ ngon nhé Kurisu', vk: 'amadeus_goodnight', mood: 'break_rest', delta: 0.02, badge: '0 & 1' },
        { txt: 'Tất nhiên là phần thưởng cho Lab Mem rồi!', vk: 'reward', mood: 'shy', delta: 0.02, badge: 'REWARD' },
      ],
    },
  ];
  let quizIdx = 0;

  function renderMemoryQuizQuestion() {
    const qObj = MEMORY_QUIZ_BANK[quizIdx % MEMORY_QUIZ_BANK.length];
    const tagEl = document.getElementById('quizTag');
    const qEl = document.getElementById('quizQuestion');
    const chEl = document.getElementById('quizChoices');
    if (tagEl) tagEl.textContent = qObj.tag;
    if (qEl) qEl.textContent = qObj.q;
    if (!chEl) return;
    chEl.innerHTML = '';
    qObj.choices.forEach((c, idx) => {
      const btn = document.createElement('button');
      btn.className = 'quiz-choice-btn';
      btn.textContent = `${idx + 1}. ${c.txt}`;
      btn.addEventListener('click', () => answerMemoryQuiz(idx));
      chEl.appendChild(btn);
    });
  }

  function openMemoryQuiz() {
    closeDrawers();
    const ov = document.getElementById('quizOverlay');
    if (!ov) return;
    renderMemoryQuizQuestion();
    ov.classList.remove('hidden');
  }

  function closeMemoryQuiz() {
    const ov = document.getElementById('quizOverlay');
    if (ov) ov.classList.add('hidden');
  }

  function answerMemoryQuiz(choiceIdx) {
    const qObj = MEMORY_QUIZ_BANK[quizIdx % MEMORY_QUIZ_BANK.length];
    const c = qObj.choices[choiceIdx] || qObj.choices[0];
    quizIdx = (quizIdx + 1) % MEMORY_QUIZ_BANK.length;
    closeMemoryQuiz();
    if (c.delta >= 0.03) triggerSteinsGateSweep();
    triggerVoicedReaction(c.vk, 'SYNC', null, c.badge, {
      bypassDebounce: true,
      forceVoice: true,
      moodOverride: c.mood,
      syncDelta: c.delta,
    });
  }

  const btnMemoryQuizEl = document.getElementById('btnMemoryQuiz');
  if (btnMemoryQuizEl) btnMemoryQuizEl.addEventListener('click', openMemoryQuiz);
  const btnQuizCloseEl = document.getElementById('btnQuizClose');
  if (btnQuizCloseEl) btnQuizCloseEl.addEventListener('click', closeMemoryQuiz);
  const btnQuizNextEl = document.getElementById('btnQuizNext');
  if (btnQuizNextEl) btnQuizNextEl.addEventListener('click', () => { quizIdx = (quizIdx + 1) % MEMORY_QUIZ_BANK.length; renderMemoryQuizQuestion(); });
  const quizOverlayEl = document.getElementById('quizOverlay');
  if (quizOverlayEl) quizOverlayEl.addEventListener('click', (e) => { if (e.target === quizOverlayEl) closeMemoryQuiz(); });

  // ---- Viktor Chondria Command Palette (/ or Cmd/Ctrl + K) ----
  const CMD_ITEMS = [
    { cmd: 'think',       desc: 'Chuyển Tư thế Suy nghĩ sâu (Thinking Pose)', run: () => enterOrCycleThinking(null) },
    { cmd: 'coffee',      desc: 'Nghỉ giải lao Cà phê (Coffee Break Pose)',   run: () => triggerCoffeeBreakAction() },
    { cmd: 'rain',        desc: 'Bật âm nền & hiệu ứng Mưa đêm Akihabara',    run: () => { state.ambienceMode = 'rain'; updateSettingsControlsUI(); syncAmbienceState(); drawMatrix(); spawnCenterFx('AKIBA RAIN'); } },
    { cmd: 'lab',         desc: 'Bật âm nền Phòng Lab Viktor Chondria',       run: () => { state.ambienceMode = 'lab'; updateSettingsControlsUI(); syncAmbienceState(); drawMatrix(); spawnCenterFx('LAB HUM'); } },
    { cmd: 'amb off',     desc: 'Tắt âm nền & hiệu ứng mưa',                  run: () => { state.ambienceMode = 'off'; updateSettingsControlsUI(); syncAmbienceState(); drawMatrix(); spawnCenterFx('AMBIENCE OFF'); } },
    { cmd: 'pomo 25',     desc: 'Chạy Pomodoro tập trung 25 phút',            run: () => { pomoPresetIdx = 0; pomoTotalSec = 25 * 60; pomoRemain = pomoTotalSec; if (!pomoRunning) togglePomodoro(); else updatePomoUI(); } },
    { cmd: 'pomo 50',     desc: 'Chạy Deep Focus Pomodoro 50 phút',           run: () => { pomoPresetIdx = 1; pomoTotalSec = 50 * 60; pomoRemain = pomoTotalSec; if (!pomoRunning) togglePomodoro(); else updatePomoUI(); } },
    { cmd: 'pomo 5',      desc: 'Chạy nghỉ giải lao Cà phê 5 phút',           run: () => { pomoPresetIdx = 2; pomoTotalSec = 5 * 60; pomoRemain = pomoTotalSec; if (!pomoRunning) togglePomodoro(); else updatePomoUI(); } },
    { cmd: 'dmail 15m ',  desc: 'Gửi D-Mail tới tương lai (ví dụ: dmail 15m check PR)', fillOnly: true },
    { cmd: 'goal ',       desc: 'Đặt Mục tiêu phiên làm việc (ví dụ: goal sửa API)',   fillOnly: true },
    { cmd: 'quiz',        desc: 'Mở Phiên Kiểm tra Ký ức Salieri',            run: () => openMemoryQuiz() },
    { cmd: 'call',        desc: 'Mô phỏng Cuộc gọi 2 chiều Amadeus',          run: () => openIncomingCallUI('Báo cáo thử nghiệm · Amadeus Call', false, true) },
    { cmd: 'work',        desc: 'Chuyển sang Serious Work Mode',              run: () => { if (!state.workMode) toggleWorkMode(); } },
    { cmd: 'normal',      desc: 'Chuyển sang Normal Mode',                    run: () => { if (state.workMode) toggleWorkMode(); } },
    { cmd: 'report',      desc: 'Sao chép Báo cáo cuối ngày (Markdown)',      run: () => { const b = document.getElementById('btnDailyReport'); if (b) b.click(); } },
    { cmd: 'backup',      desc: 'Sao lưu Lõi Ký ức Salieri (.json)',          run: () => { const b = document.getElementById('btnBackupMem'); if (b) b.click(); } },
    { cmd: 'el psy',      desc: 'Hội tụ về Steins Gate (1.048596)',           run: () => { const b = document.getElementById('btnElPsy'); if (b) b.click(); } },
    { cmd: 'steiner',     desc: 'Kích hoạt hiệu ứng Reading Steiner',         run: () => triggerReadingSteinerEffect() },
    { cmd: 'der alte',    desc: 'Mở hộp thoại Xóa Ký ức (Override)',          run: () => openPurgeModal() },
  ];
  let cmdSelIdx = 0;
  let cmdFiltered = CMD_ITEMS.slice();

  function renderCmdList() {
    const listEl = document.getElementById('cmdList');
    const inp = document.getElementById('cmdInput');
    if (!listEl) return;
    const q = foldSearchText((inp ? inp.value : '').trim());
    cmdFiltered = q
      ? CMD_ITEMS.filter((it) => foldSearchText(it.cmd + ' ' + it.desc).includes(q))
      : CMD_ITEMS.slice();
    if (cmdSelIdx >= cmdFiltered.length) cmdSelIdx = 0;
    listEl.innerHTML = '';
    cmdFiltered.forEach((it, idx) => {
      const row = document.createElement('div');
      row.className = 'cmd-item' + (idx === cmdSelIdx ? ' selected' : '');
      row.innerHTML = `<span>${it.desc}</span><span class="cmd-item-code">${it.cmd.trim()}</span>`;
      row.addEventListener('click', () => {
        if (it.fillOnly && inp) {
          inp.value = it.cmd;
          inp.focus();
          renderCmdList();
        } else {
          closeCmdPalette();
          if (it.run) it.run();
        }
      });
      listEl.appendChild(row);
    });
  }

  function openCmdPalette() {
    closeDrawers();
    closeMemoryQuiz();
    const ov = document.getElementById('cmdOverlay');
    const inp = document.getElementById('cmdInput');
    if (!ov) return;
    cmdSelIdx = 0;
    if (inp) inp.value = '';
    renderCmdList();
    ov.classList.remove('hidden');
    setTimeout(() => { if (inp) inp.focus(); }, 20);
  }

  function closeCmdPalette() {
    const ov = document.getElementById('cmdOverlay');
    if (ov) ov.classList.add('hidden');
  }

  function executeCmdString(raw) {
    const s = String(raw || '').trim();
    const low = foldSearchText(s);
    if (!s) return false;
    closeCmdPalette();
    // Parameterized D-Mail command: "dmail 15m text" / "dmail 30s text" / "dmail 1h text" / "dmail next text"
    const mDm = s.match(/^dmail\s+(?:(\d+)\s*(s|m|p|h)|next|sau)\s+(.+)$/i);
    if (mDm) {
      let sec = 0;
      if (mDm[1]) {
        const n = Number(mDm[1]);
        const u = mDm[2].toLowerCase();
        sec = u === 's' ? n : (u === 'h' ? n * 3600 : n * 60);
      }
      scheduleDmail(mDm[3], sec);
      return true;
    }
    // Parameterized Goal command: "goal <text>"
    const mGoal = s.match(/^goal\s+(.+)$/i);
    if (mGoal) {
      const inp = document.getElementById('goalInput');
      if (inp) inp.value = mGoal[1].trim();
      if (typeof saveExperimentGoal === 'function') saveExperimentGoal();
      return true;
    }
    const exact = CMD_ITEMS.find((it) => !it.fillOnly && foldSearchText(it.cmd) === low);
    if (exact && exact.run) { exact.run(); return true; }
    const first = cmdFiltered.find((it) => !it.fillOnly && it.run);
    if (first) { first.run(); return true; }
    return false;
  }

  const cmdOverlayEl = document.getElementById('cmdOverlay');
  const cmdInputEl = document.getElementById('cmdInput');
  if (cmdOverlayEl) cmdOverlayEl.addEventListener('click', (e) => { if (e.target === cmdOverlayEl) closeCmdPalette(); });
  if (cmdInputEl) {
    cmdInputEl.addEventListener('input', () => { cmdSelIdx = 0; renderCmdList(); });
    cmdInputEl.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.preventDefault(); closeCmdPalette(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); cmdSelIdx = (cmdSelIdx + 1) % Math.max(1, cmdFiltered.length); renderCmdList(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); cmdSelIdx = (cmdSelIdx - 1 + Math.max(1, cmdFiltered.length)) % Math.max(1, cmdFiltered.length); renderCmdList(); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        const chosen = cmdFiltered[cmdSelIdx];
        if (chosen && chosen.fillOnly && foldSearchText(cmdInputEl.value.trim()) === foldSearchText(chosen.cmd.trim())) {
          cmdInputEl.value = chosen.cmd;
          return;
        }
        executeCmdString(cmdInputEl.value.trim() || (chosen ? chosen.cmd : ''));
      }
    });
  }

  document.getElementById('btnHookChime').addEventListener('click', async () => {
    state.hookSoundEnabled = !state.hookSoundEnabled;
    updateSettingsControlsUI();
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, hookSoundEnabled: state.hookSoundEnabled });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  });

  document.getElementById('btnClearLog').addEventListener('click', async () => {
    state.log = [{ t: Date.now() / 1000, ev: 'SYS', msg: 'Đã làm sạch nhật ký hiển thị tạm' }];
    renderLog(state.log);
    const saved = await callServer('amadeus_sync', { action: 'clear_log', clientId: CLIENT_ID });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  });

