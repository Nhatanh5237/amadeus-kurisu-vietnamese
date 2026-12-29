  // -------------------------------------------------------------------------
  // 4. Interactions, Floating Drawers (Expressions / Voices / Log), Pomodoro
  // -------------------------------------------------------------------------
  stageWrap.addEventListener('pointermove', (e) => {
    if (deleteFxRunning) return;
    const rect = stageWrap.getBoundingClientRect();
    const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 2;
    const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 2;
    setPointerParallaxTarget(nx, ny);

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

  async function triggerVoicedReaction(voiceKey, evLabel, fxPos, fxBadge, opts = {}) {
    const nowMs = Date.now();
    if (!opts.bypassDebounce && nowMs - lastClickAt < 180) return;
    lastClickAt = nowMs;
    const entry = VOICE_LINES[voiceKey] || VOICE_LINES.hello;
    const vCfg = VOICE_EXPRESSION_CONFIG.voices[voiceKey];
    const cfgMood = (!state.workMode && vCfg) ? vCfg.expression : entry[0];
    const mood = opts.moodOverride || cfgMood;
    const line = opts.lineOverride || entry[1];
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

  function renderSoundboard() {
    sbEl.innerHTML = '';
    for (const [k, info] of Object.entries(VOICE_LINES)) {
      const cat = info[3] || 'normal';
      if (sbFilter !== 'all' && cat !== sbFilter) continue;
      const cls = cat === 'work' ? ' work-item' : (cat === 'call' ? ' call-item' : '');
      const btn = document.createElement('button');
      btn.className = 'sb-btn' + cls + (activePlayingKey === k ? ' playing' : '');
      btn.dataset.voiceKey = k;
      btn.textContent = info[2];
      btn.title = info[1];
      btn.addEventListener('click', () => triggerVoicedReaction(k, cat === 'work' ? 'WORK' : (cat === 'call' ? 'CALL' : 'VOICE'), null, '', { forceVoice: true }));
      sbEl.appendChild(btn);
    }
  }
  renderSoundboard();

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

  // Character Hit-Zones (100% reachability across Work, Normal, Thinking & Break modes)
  document.querySelectorAll('.hit-zone').forEach((zone) => {
    zone.addEventListener('click', (e) => {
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
    triggerMotion();
    playVoiceClip(key);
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
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, soundEnabled: state.soundEnabled });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  document.getElementById('btnSound').addEventListener('click', toggleMute);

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

