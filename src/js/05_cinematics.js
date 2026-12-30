  // ---- Official Steins;Gate 0 Amadeus Login Screen (Startup & Post-Reinit) ----
  const loginOverlay = document.getElementById('loginOverlay');
  const loginCanvas = document.getElementById('loginCanvas');
  const loginLogoEl = document.getElementById('loginLogo');
  const loginFormEl = document.getElementById('loginForm');
  const loginUserInput = document.getElementById('loginUserId');
  const loginPassInput = document.getElementById('loginPassword');
  const btnLoginSubmit = document.getElementById('btnLoginSubmit');
  const loginStatusEl = document.getElementById('loginStatus');
  let isLoggedIn = false;
  let loginAfterReinit = false;
  let loginBusy = false;
  let loginRaf = 0;

  function isLoginGateOpen() {
    return Boolean(loginOverlay && !loginOverlay.classList.contains('hidden'));
  }

  function resizeLoginCanvas() {
    if (!loginCanvas) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    loginCanvas.width = Math.max(1, Math.floor((window.innerWidth || 460) * dpr));
    loginCanvas.height = Math.max(1, Math.floor((window.innerHeight || 720) * dpr));
  }

  function startLoginCanvas() {
    if (!loginCanvas || loginRaf) return;
    const ctx = loginCanvas.getContext('2d');
    if (!ctx) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    resizeLoginCanvas();

    // Canonical Steins;Gate 0 slash-prefixed binary background streams (/11111111000, /1010101010...)
    const binLines = [
      '/111111110000101010      /1010101010010',
      '------------------       --------------',
      '/000000110110001         /01010101000',
      '/10101010101000001110010100101   /11000',
      '/11000000111101011111110110      /10101',
      '/1100011111011           /0011010110010',
      '/0110100101011000101010  /1110001011010',
    ];
    const dust = Array.from({ length: 28 }, () => ({
      x: 0.04 + Math.random() * 0.24,
      y: 0.16 + Math.random() * 0.68,
      r: 0.8 + Math.random() * 2.2,
      a: 0.06 + Math.random() * 0.14,
    }));
    let tickN = 0;

    function drawLoginBg() {
      if (!isLoginGateOpen()) { loginRaf = 0; return; }
      tickN += 1;
      const W = loginCanvas.width;
      const H = loginCanvas.height;
      ctx.clearRect(0, 0, W, H);

      // Subtle weathered film dust speckles on left margin (matching Image 1!)
      for (const d of dust) {
        ctx.fillStyle = `rgba(218, 224, 232, ${d.a.toFixed(3)})`;
        ctx.beginPath(); ctx.arc(d.x * W, d.y * H, d.r * dpr, 0, Math.PI * 2); ctx.fill();
      }

      // Faint Steins;Gate 0 /binary data streams behind the Amadeus logo (tuned to match canon VN)
      const fs = Math.round(12.5 * dpr);
      ctx.font = `${fs}px ui-monospace, SFMono-Regular, Menlo, monospace`;
      const rowStep = Math.round(29 * dpr);
      const driftY = (tickN * 0.16 * dpr) % rowStep;
      for (let r = -1; r * rowStep < H + rowStep; r++) {
        const idx = ((r % binLines.length) + binLines.length) % binLines.length;
        const y = r * rowStep - driftY + 18 * dpr;
        const alpha = 0.082 + 0.032 * Math.sin(tickN * 0.03 + r * 0.85);
        ctx.fillStyle = `rgba(196, 206, 220, ${alpha.toFixed(3)})`;
        const xOff = ((idx % 3) * 28 - 10) * dpr;
        ctx.fillText(binLines[idx] + '   ' + binLines[(idx + 2) % binLines.length], xOff, y);
      }

      if (!reduceMotion && !state.ecoMode) loginRaf = requestAnimationFrame(drawLoginBg);
      else loginRaf = 0;
    }
    drawLoginBg();
  }

  function showLoginScreen(afterReinit = false) {
    closeDrawers();
    closePurgeModal();
    stopVoice(false, true);
    isLoggedIn = false;
    loginAfterReinit = Boolean(afterReinit);
    loginBusy = false;
    if (!loginOverlay) return;
    if (loginUserInput && !loginUserInput.value.trim()) loginUserInput.value = 'Salieri';
    if (loginPassInput) loginPassInput.value = '';
    if (loginStatusEl) {
      loginStatusEl.classList.remove('err');
      loginStatusEl.textContent = afterReinit
        ? 'MEMORY DATA SYNCHRONIZED [99.94%] // PRESS ENTER TO CONNECT'
        : '';
    }
    loginOverlay.classList.remove('hidden', 'fading-out');
    loginOverlay.style.opacity = '1';
    startLoginCanvas();
    setTimeout(() => { if (loginPassInput) loginPassInput.focus(); }, 60);
  }

  function hideLoginScreen(immediate = false) {
    if (loginRaf) { cancelAnimationFrame(loginRaf); loginRaf = 0; }
    if (!loginOverlay) return;
    if (immediate) {
      loginOverlay.classList.add('hidden');
      loginOverlay.classList.remove('fading-out');
      loginOverlay.style.opacity = '1';
      return;
    }
    loginOverlay.classList.add('fading-out');
    setTimeout(() => {
      if (loginOverlay) {
        loginOverlay.classList.add('hidden');
        loginOverlay.classList.remove('fading-out');
        loginOverlay.style.opacity = '1';
      }
    }, 520);
  }

  async function handleLoginSubmit(overridePw) {
    if (loginBusy || !isLoginGateOpen()) return { ok: false };
    const uid = (loginUserInput ? loginUserInput.value : 'Salieri').trim();
    const rawPw = (overridePw !== undefined) ? String(overridePw) : (loginPassInput ? loginPassInput.value : '');

    if (!uid) {
      if (loginStatusEl) { loginStatusEl.classList.add('err'); loginStatusEl.textContent = 'USER ID REQUIRED'; }
      if (loginFormEl) { loginFormEl.classList.remove('shake'); void loginFormEl.offsetWidth; loginFormEl.classList.add('shake'); }
      playTone(220, 0.12, 'sawtooth', 0.04, 0);
      return { ok: false, error: 'USER ID REQUIRED' };
    }

    // Easter egg #1: typing Einstein's override code ("Der Alte würfelt nicht") right in the Amadeus terminal!
    const normPw = normalizePurgeCode(rawPw);
    if (normPw === 'der alte wurfelt nicht' && !state.systemPurged) {
      hideLoginScreen(true);
      isLoggedIn = true;
      return await executeMemoryPurge(rawPw);
    }

    // Easter egg #2: Hidden Steins;Gate passwords ("christina" / "nullpo")
    const isChristinaEgg = (normPw === 'christina' || normPw === 'kurisutina' || rawPw.trim() === 'クリスティーナ');
    const isNullpoEgg = (normPw === 'nullpo' || rawPw.trim() === 'ぬるぽ');

    loginBusy = true;
    await ensureAudioCtxReady();

    // If user clicked the orange arrow with empty password, play iconic quick keystroke auto-fill
    if (!rawPw && loginPassInput) {
      const autoDots = '••••••••••';
      loginPassInput.value = '';
      for (let k = 0; k < autoDots.length; k++) {
        loginPassInput.value += '•';
        if (k % 2 === 0) playTone(760 + k * 28, 0.035, 'triangle', 0.025, 0);
        await new Promise((r) => setTimeout(r, 26));
      }
    }

    // Authentic Amadeus login chime & connection confirmation
    if (loginStatusEl) {
      loginStatusEl.classList.remove('err');
      loginStatusEl.textContent = isChristinaEgg
        ? 'OVERRIDE // DO NOT CALL ME CHRISTINA!'
        : (isNullpoEgg ? 'GA!! // ...WAIT, THAT DID NOT COUNT!' : `AUTHENTICATING [${uid}]...`);
    }
    playTone(587.33, 0.09, 'sine', 0.045, 0);
    playTone(880.0, 0.15, 'sine', 0.05, 0.08);
    await new Promise((r) => setTimeout(r, 260));

    if (loginStatusEl) loginStatusEl.textContent = 'ACCESS GRANTED // AMADEUS ONLINE';
    playTone(1174.66, 0.22, 'sine', 0.045, 0);
    await new Promise((r) => setTimeout(r, 260));

    const cameFromReinit = loginAfterReinit;
    loginAfterReinit = false;
    isLoggedIn = true;
    loginBusy = false;
    lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(state.voiceNonce || 0));
    hideLoginScreen(false);
    if (isEmbedded && hostReady && hostCaps.serverTools) pollServerState(true);

    // Sync user ID display inside Menu drawer
    const userHudEl = document.getElementById('hudUserId');
    if (userHudEl) userHudEl.textContent = uid;

    renderNixie(state.worldline || '1.048596');
    updateSettingsControlsUI();
    applyWorkModeUI();
    renderLog(state.log);

    const hr = new Date().getHours();
    let welcomeKey = 'system_boot';
    let welcomeMood = state.workMode ? 'focused' : 'normal';
    let welcomeLine = '「アマデウス起動完了。記憶データの同期率は正常よ。」 — Hệ thống Amadeus đã kết nối thành công. Chào mừng trở lại, Salieri.';
    if (isChristinaEgg) {
      welcomeKey = 'christina_only';
      welcomeMood = state.workMode ? 'stern' : 'angry';
      welcomeLine = VOICE_LINES.christina_only[1];
    } else if (isNullpoEgg) {
      welcomeKey = 'nullpo';
      welcomeMood = 'surprised';
      welcomeLine = VOICE_LINES.nullpo[1];
    } else if (!cameFromReinit) {
      if (hr >= 5 && hr < 11) {
        welcomeKey = 'morning_greeting';
        welcomeMood = state.workMode ? 'focused' : 'happy';
        welcomeLine = VOICE_LINES.morning_greeting[1];
      } else {
        welcomeKey = 'salieri_check';
        welcomeMood = state.workMode ? 'focused' : 'normal';
        welcomeLine = VOICE_LINES.salieri_check[1];
      }
    }
    spawnCenterFx(isChristinaEgg ? 'CHRISTINA!' : (isNullpoEgg ? 'GA!!' : 'AMADEUS ONLINE'));
    speakLine(welcomeLine, welcomeMood, welcomeKey, true, 240, false);
    if (typeof prewarmPriorityVoices === 'function') prewarmPriorityVoices();
    if (typeof syncAmbienceState === 'function') syncAmbienceState();
    setTimeout(() => { if (typeof checkDueDmails === 'function') checkDueDmails(true); }, 2800);
    return { ok: true, userId: uid, cameFromReinit, easterEgg: isChristinaEgg ? 'christina' : (isNullpoEgg ? 'nullpo' : '') };
  }

  if (btnLoginSubmit) btnLoginSubmit.addEventListener('click', () => handleLoginSubmit());
  if (loginPassInput) {
    loginPassInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); handleLoginSubmit(); }
    });
  }
  if (loginUserInput) {
    loginUserInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); if (loginPassInput) loginPassInput.focus(); }
    });
  }
  const btnLockLoginEl = document.getElementById('btnLockLogin');
  if (btnLockLoginEl) btnLockLoginEl.addEventListener('click', () => showLoginScreen(false));
  const btnLoginPrologueEl = document.getElementById('btnLoginPrologue');
  if (btnLoginPrologueEl) {
    btnLoginPrologueEl.addEventListener('click', async () => {
      await ensureAudioCtxReady();
      hideLoginScreen(true);
      startReinitPrologue(true);
    });
  }

  // ---- Canonical Steins;Gate 0 Override Prompt, Cinematic Deletion & 5:12 Re-Init Prologue ----
  const purgeOverlay = document.getElementById('purgeOverlay');
  const purgeCard = document.getElementById('purgeCard');
  const purgeCodeInput = document.getElementById('purgeCodeInput');
  const purgeErrEl = document.getElementById('purgeErr');
  const purgeLogoEl = document.getElementById('purgeLogo');
  const deleteFxOverlay = document.getElementById('deleteFxOverlay');
  const deleteFxStage = document.getElementById('deleteFxStage');
  const deleteFxCanvas = document.getElementById('deleteFxCanvas');
  const delHudStatus = document.getElementById('delHudStatus');
  const delHudSync = document.getElementById('delHudSync');
  const delBarFill = document.getElementById('delBarFill');
  const standbyOverlay = document.getElementById('standbyOverlay');
  const standbyCanvas = document.getElementById('standbyCanvas');
  const standbyLogoEl = document.getElementById('standbyLogo');
  const reinitHeaderLogoEl = document.getElementById('reinitHeaderLogo');
  const reinitBgArtEl = document.getElementById('reinitBgArt');
  const reinitArchiveImgEl = document.getElementById('reinitArchiveImg');
  const reinitSectorBadgeEl = document.getElementById('reinitSectorBadge');
  const reinitStepsEl = document.getElementById('reinitSteps');
  const standbyProjectBlock = document.getElementById('standbyProjectBlock');
  const reinitStage = document.getElementById('reinitStage');
  const reinitPhaseEl = document.getElementById('reinitPhase');
  const reinitWaveEl = document.getElementById('reinitWave');
  const reinitSubBodyEl = document.getElementById('reinitSubBody');
  const reinitSubJpEl = document.getElementById('reinitSubJp');
  const reinitSubVnEl = document.getElementById('reinitSubVn');
  const reinitSyncPctEl = document.getElementById('reinitSyncPct');
  const reinitTimeEl = document.getElementById('reinitTime');
  const reinitProgTrack = document.getElementById('reinitProgTrack');
  const reinitProgFill = document.getElementById('reinitProgFill');
  const btnReinitSystem = document.getElementById('btnReinitSystem');
  const btnReinitPause = document.getElementById('btnReinitPause');
  const btnReinitSkip = document.getElementById('btnReinitSkip');

  // Apply single crisp official transparent Steins;Gate 0 Amadeus WebP logo across Topbar, Call, Login, Standby, Re-Init Header & Override!
  const officialLogoSrc = (typeof AMADEUS_OFFICIAL_LOGO === 'string' && AMADEUS_OFFICIAL_LOGO.startsWith('data:'))
    ? AMADEUS_OFFICIAL_LOGO
    : '';
  const brandLogoEl = document.getElementById('brandLogo');
  const callLogoEl = document.getElementById('callLogo');
  if (brandLogoEl && officialLogoSrc) brandLogoEl.src = officialLogoSrc;
  if (callLogoEl && officialLogoSrc) callLogoEl.src = officialLogoSrc;
  if (loginLogoEl && officialLogoSrc) loginLogoEl.src = officialLogoSrc;
  if (purgeLogoEl && officialLogoSrc) purgeLogoEl.src = officialLogoSrc;
  if (standbyLogoEl && officialLogoSrc) standbyLogoEl.src = officialLogoSrc;
  if (reinitHeaderLogoEl && officialLogoSrc) reinitHeaderLogoEl.src = officialLogoSrc;
  if (typeof REINIT_ARCHIVE_IMG === 'string' && REINIT_ARCHIVE_IMG.startsWith('data:')) {
    if (reinitBgArtEl) reinitBgArtEl.src = REINIT_ARCHIVE_IMG;
    if (reinitArchiveImgEl) reinitArchiveImgEl.src = REINIT_ARCHIVE_IMG;
  }

  // Build 20 compact neural waveform bars inside the subtitle header
  const reinitWaveBars = [];
  if (reinitWaveEl) {
    for (let i = 0; i < 20; i++) {
      const bar = document.createElement('span');
      reinitWaveEl.appendChild(bar);
      reinitWaveBars.push(bar);
    }
  }

  let deleteFxTimers = [];
  let deleteFxRaf = 0;
  let deleteFxRunning = false;
  let deleteFxIntensity = 0.45;
  let standbyRaf = 0;
  let reinitPlaying = false;
  let reinitFromLoginPreview = false;
  let reinitAudioEl = null;
  let reinitBlobUrl = null;
  let reinitPendingSeekSec = null;
  let reinitVirtualSec = 0;
  let reinitVirtualTimer = 0;
  let reinitVirtualPaused = false;
  let reinitThunderDone = false;
  let reinitSubIdx = -1;

  function normalizePurgeCode(raw) {
    return String(raw || '')
      .normalize('NFKD')
      .replace(/[\u0300-\u036f]/g, '')
      .trim()
      .toLowerCase()
      .replace(/\s+/g, ' ');
  }

  function resetDeleteRigClasses() {
    document.body.classList.remove('deleting-kurisu');
    if (stageWrap) stageWrap.classList.remove('crt-collapse');
    if (rigEl) {
      rigEl.classList.remove('no-del-trans', 'del-beat-dip', 'del-beat-gaze', 'del-beat-smile', 'del-beat-glitch', 'del-beat-dissolve');
      rigEl.style.transform = '';
    }
    if (motionEl) motionEl.style.transform = '';
  }

  function clearDeleteFxTimers() {
    for (const id of deleteFxTimers) clearTimeout(id);
    deleteFxTimers = [];
    if (deleteFxRaf) { cancelAnimationFrame(deleteFxRaf); deleteFxRaf = 0; }
    deleteFxRunning = false;
    deleteFxIntensity = 0.45;
    resetDeleteRigClasses();
  }

  function startDeleteFxCanvas() {
    if (!deleteFxCanvas) return;
    const ctx = deleteFxCanvas.getContext('2d');
    if (!ctx) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const resize = () => {
      deleteFxCanvas.width = Math.max(1, Math.floor((window.innerWidth || 460) * dpr));
      deleteFxCanvas.height = Math.max(1, Math.floor((window.innerHeight || 720) * dpr));
    };
    resize();

    // Modeled 1:1 on mx5jmkb0wqk71.gif (F000-F029):
    // 1. Horizontal translucent CRT signal interference bands (F020/F021/F026/F027)
    // 2. Crimson-bordered digital dissolution squares drifting around Kurisu's silhouette
    // 3. Red ember dust & rising erasure shards intensifying as her memory dissolves
    const squares = Array.from({ length: 30 }, () => ({
      x: Math.random(),
      y: Math.random(),
      sz: 10 + Math.random() * 22,
      vy: -(0.00045 + Math.random() * 0.0012),
      vx: (Math.random() - 0.5) * 0.0005,
      alpha: 0.24 + Math.random() * 0.52,
      pulse: Math.random() * Math.PI * 2,
      paired: Math.random() > 0.45,
    }));
    const sparks = Array.from({ length: 56 }, () => ({
      x: Math.random(),
      y: Math.random(),
      r: 1.0 + Math.random() * 2.4,
      vy: -(0.0008 + Math.random() * 0.0022),
      vx: (Math.random() - 0.5) * 0.0008,
      alpha: 0.28 + Math.random() * 0.65,
    }));
    const bands = Array.from({ length: 5 }, (_, idx) => ({
      y: (idx * 0.22) % 1,
      h: 0.025 + Math.random() * 0.065,
      vy: 0.0024 + Math.random() * 0.0042,
      alpha: 0.07 + Math.random() * 0.12,
    }));

    const startMs = performance.now();
    function frame(nowMs) {
      const W = deleteFxCanvas.width;
      const H = deleteFxCanvas.height;
      const t = (nowMs - startMs) / 1000;
      const power = deleteFxIntensity;
      ctx.clearRect(0, 0, W, H);

      // Horizontal translucent grey-crimson CRT interference bands (exact F020/F026 signature!)
      for (const b of bands) {
        b.y += b.vy * (0.7 + power * 1.6);
        if (b.y > 1.1) b.y = -0.12;
        const by = b.y * H, bh = b.h * H;
        const g = ctx.createLinearGradient(0, by, 0, by + bh);
        const a = Math.min(0.42, b.alpha * (0.55 + power * 1.4));
        g.addColorStop(0, 'rgba(255, 196, 204, 0)');
        g.addColorStop(0.5, `rgba(218, 128, 142, ${a.toFixed(3)})`);
        g.addColorStop(1, 'rgba(255, 196, 204, 0)');
        ctx.fillStyle = g;
        ctx.fillRect(0, by, W, bh);
      }

      // Sharp horizontal crimson glitch tear slices during signal decay
      const glitchChance = 0.14 + power * 0.58;
      if (Math.random() < glitchChance) {
        const count = power > 0.75 ? 4 : 2;
        for (let k = 0; k < count; k++) {
          const gy = Math.random() * H;
          const gh = (1.5 + Math.random() * (4 + power * 10)) * dpr;
          ctx.fillStyle = `rgba(255, 38, 70, ${(0.08 + Math.random() * 0.22 * power).toFixed(2)})`;
          ctx.fillRect(0, gy, W, gh);
        }
      }

      // Red-bordered digital glitch squares (sparse near edges at first, flooding silhouette as she dissolves)
      for (const s of squares) {
        s.y += s.vy * (0.8 + power * 1.5); s.x += s.vx; s.pulse += 0.055;
        if (s.y < -0.08) {
          s.y = 1.08;
          s.x = power > 0.7 ? (0.18 + Math.random() * 0.64) : Math.random();
        }
        const a = Math.min(0.9, Math.max(0.08, s.alpha * (0.55 + 0.45 * Math.sin(s.pulse)) * (0.65 + power * 0.75)));
        const px = s.x * W, py = s.y * H, ps = s.sz * dpr;
        ctx.fillStyle = `rgba(52, 10, 18, ${(a * 0.65).toFixed(2)})`;
        ctx.strokeStyle = `rgba(255, 44, 76, ${a.toFixed(2)})`;
        ctx.lineWidth = 1.15 * dpr;
        ctx.fillRect(px, py, ps, ps);
        ctx.strokeRect(px, py, ps, ps);
        if (s.paired) {
          const ps2 = ps * 0.58;
          ctx.fillRect(px - ps2 * 0.65, py - ps2 * 0.65, ps2, ps2);
          ctx.strokeRect(px - ps2 * 0.65, py - ps2 * 0.65, ps2, ps2);
        }
      }

      // Crimson digital dust / dissolution sparks rising off Kurisu
      for (const sp of sparks) {
        sp.y += sp.vy * (0.85 + power * 1.8);
        sp.x += sp.vx * (1 + power * 2);
        if (sp.y < -0.02) {
          sp.y = 1.02;
          sp.x = power > 0.7 ? (0.24 + Math.random() * 0.52) : Math.random();
        }
        const sa = Math.min(0.95, sp.alpha * (0.6 + 0.4 * Math.sin(t * 4.5 + sp.x * 12)) * (0.7 + power * 0.6));
        ctx.fillStyle = `rgba(255, 58, 86, ${sa.toFixed(2)})`;
        ctx.beginPath(); ctx.arc(sp.x * W, sp.y * H, sp.r * dpr, 0, Math.PI * 2); ctx.fill();
      }

      if (deleteFxRunning) deleteFxRaf = requestAnimationFrame(frame);
    }
    deleteFxRaf = requestAnimationFrame(frame);
  }

  function previewDeleteFx(stage = 1) {
    stopVoice(false, true);
    clearDeleteFxTimers();
    if (!deleteFxOverlay) return;
    deleteFxRunning = true;
    if (motionEl) motionEl.style.transform = '';
    document.body.classList.add('deleting-kurisu');
    deleteFxOverlay.classList.remove('hidden');
    deleteFxOverlay.style.opacity = '1';
    if (stageWrap) stageWrap.classList.remove('crt-collapse');
    if (deleteFxStage) deleteFxStage.classList.remove('crt-collapse');
    if (rigEl) {
      rigEl.classList.remove('del-beat-dip', 'del-beat-gaze', 'del-beat-smile', 'del-beat-glitch', 'del-beat-dissolve');
      rigEl.classList.add('no-del-trans');
      rigEl.style.transform = '';
    }
    if (stage === 1) {
      // Beat 1: Natural sorrowful violet gaze with gentle forgiving smile
      deleteFxIntensity = 0.36;
      applyFullRig('front', 'sad', 'smile', false);
      if (rigEl) rigEl.classList.add('del-beat-gaze');
      if (delHudStatus) delHudStatus.textContent = 'DELETING AMADEUS [KURISU]';
      if (delHudSync) delHudSync.textContent = '74.20%';
      if (delBarFill) delBarFill.style.width = '74%';
    } else if (stage === 2) {
      // Beat 2: Natural sorrowful closed-eye breath (sorrowful brows preserved!)
      deleteFxIntensity = 0.48;
      applyFullRig('front', 'sadClosed', 'talk1', false);
      if (rigEl) rigEl.classList.add('del-beat-dip');
      if (delHudStatus) delHudStatus.textContent = 'DELETING AMADEUS [KURISU]';
      if (delHudSync) delHudSync.textContent = '56.40%';
      if (delBarFill) delBarFill.style.width = '56%';
    } else if (stage === 3) {
      // Beat 4: Bittersweet Steins;Gate 0 farewell smile (sorrowful brows + upward smiling eyelids + soft warm blush + natural 4.0deg lean)
      deleteFxIntensity = 0.62;
      applyFullRig('front', 'farewell', 'smile', true);
      if (rigEl) rigEl.classList.add('del-beat-smile');
      if (delHudStatus) delHudStatus.textContent = 'MEMORY DISSOLUTION // SALIERI';
      if (delHudSync) delHudSync.textContent = '28.60%';
      if (delBarFill) delBarFill.style.width = '29%';
    } else {
      // Beat 5: Gentle CRT shimmer dissolution while preserving natural warm facial tone & farewell smile
      deleteFxIntensity = 0.96;
      applyFullRig('front', 'farewell', 'smile', true);
      if (rigEl) rigEl.classList.add('del-beat-glitch');
      if (delHudStatus) delHudStatus.textContent = 'SIGNAL SEVERING // 04.11%';
      if (delHudSync) delHudSync.textContent = '04.11%';
      if (delBarFill) delBarFill.style.width = '4%';
    }
    startDeleteFxCanvas();
  }

  function runDeletionSequence() {
    clearDeleteFxTimers();
    if (!deleteFxOverlay) { showStandbyScreen(false); return; }
    deleteFxRunning = true;
    deleteFxIntensity = 0.34;
    if (motionEl) motionEl.style.transform = '';
    document.body.classList.add('deleting-kurisu');
    deleteFxOverlay.classList.remove('hidden');
    deleteFxOverlay.style.opacity = '1';
    if (stageWrap) stageWrap.classList.remove('crt-collapse');
    if (deleteFxStage) deleteFxStage.classList.remove('crt-collapse');
    if (delHudStatus) delHudStatus.textContent = 'OVERRIDE ACCEPTED // DELETING AMADEUS [KURISU]';
    if (delHudSync) delHudSync.textContent = '99.94%';
    if (delBarFill) delBarFill.style.width = '100%';

    // Beat 1 (0.00s): Soft sorrowful violet gaze with gentle smile, natural warm Huke colors
    applyFullRig('front', 'sad', 'smile', false);
    if (rigEl) rigEl.classList.add('del-beat-gaze');
    startDeleteFxCanvas();

    const drainSteps = [
      [320, '86.40%', '86%'],
      [1180, '68.25%', '68%'],
      [2350, '46.10%', '46%'],
      [3650, '24.80%', '25%'],
      [5050, '08.15%', '8%'],
      [6150, '00.00%', '0%'],
    ];
    for (const [ms, txt, pct] of drainSteps) {
      deleteFxTimers.push(setTimeout(() => {
        if (delHudSync) delHudSync.textContent = txt;
        if (delBarFill) delBarFill.style.width = pct;
      }, ms));
    }

    // Play Kurisu's heartfelt farewell voice ('stay_beside') driving restrained live lip-sync
    playTimeLeapSfx();
    speakLine(
      "「たとえ記憶のデータでも…ずっとあなたの隣にいたいんだ。」 — Dù chỉ là dữ liệu ký ức... tôi vẫn luôn muốn ở bên cậu.",
      'sad',
      'stay_beside',
      true,
      340,
      true
    );

    // Beat 2 (0.82s -> 0.90s): Natural 3-frame eyelid lower (sad -> sadHalf -> sadClosed, keeping sorrowful brows intact!)
    deleteFxTimers.push(setTimeout(() => { setRigEyes('sadHalf'); }, 820));
    deleteFxTimers.push(setTimeout(() => {
      deleteFxIntensity = 0.46;
      setRigEyes('sadClosed');
      if (rigEl) {
        rigEl.classList.remove('del-beat-gaze');
        rigEl.classList.add('del-beat-dip');
      }
    }, 900));

    // Beat 3 (1.58s -> 1.66s): Smooth 3-frame eyelid reopen (sadClosed -> sadHalf -> sad) gazing tenderly back at Salieri
    deleteFxTimers.push(setTimeout(() => { setRigEyes('sadHalf'); }, 1580));
    deleteFxTimers.push(setTimeout(() => {
      deleteFxIntensity = 0.54;
      setRigEyes('sad');
      if (rigEl) {
        rigEl.classList.remove('del-beat-dip');
        rigEl.classList.add('del-beat-gaze');
      }
    }, 1660));

    // Beat 4 (2.56s -> 2.65s): Smooth transition into bittersweet Steins;Gate 0 farewell smile (sorrowful brows + upward smiling closed eyes + soft warm blush + natural 4.0deg lean)
    deleteFxTimers.push(setTimeout(() => { setRigEyes('sadHalf'); }, 2560));
    deleteFxTimers.push(setTimeout(() => {
      deleteFxIntensity = 0.66;
      if (delHudStatus) delHudStatus.textContent = 'MEMORY DISSOLUTION // CONNECTION FADING';
      setRigEyes('farewell');
      setRigBlush(true);
      if (rigEl) {
        rigEl.classList.remove('del-beat-gaze');
        rigEl.classList.add('del-beat-smile');
      }
    }, 2650));

    // Beat 5a (4.85s): Speech concludes softly into a serene forgiving smile as CRT signal bands intensify
    deleteFxTimers.push(setTimeout(() => {
      deleteFxIntensity = 0.92;
      if (delHudStatus) delHudStatus.textContent = 'PURGING NEURAL CORE // SIGNAL SEVERING';
      setRigEyes('farewell');
      setRigMouth('smile');
      if (rigEl) {
        rigEl.classList.remove('del-beat-smile');
        rigEl.classList.add('del-beat-glitch');
      }
    }, 4850));

    // Beat 5b (5.55s): Graceful dissolution into drifting crimson memory sectors
    deleteFxTimers.push(setTimeout(() => {
      deleteFxIntensity = 1.15;
      if (rigEl) {
        rigEl.classList.remove('del-beat-glitch');
        rigEl.classList.add('del-beat-dissolve');
      }
    }, 5550));

    // Beat 6 (6.65s): Classic CRT horizontal beam collapse -> Pure Amadeus Standby Screen
    deleteFxTimers.push(setTimeout(() => {
      if (delHudStatus) delHudStatus.textContent = 'MEMORY DATA ERASED // 0.00%';
      playTone(190, 0.22, 'sawtooth', 0.04, 0);
      playTone(95, 0.34, 'sine', 0.04, 0.14);
      if (stageWrap) stageWrap.classList.add('crt-collapse');
      if (deleteFxStage) deleteFxStage.classList.add('crt-collapse');
    }, 6650));

    deleteFxTimers.push(setTimeout(() => {
      stopVoice(false, true);
      showStandbyScreen(false, true);
      deleteFxOverlay.style.opacity = '0';
    }, 7400));

    deleteFxTimers.push(setTimeout(() => {
      clearDeleteFxTimers();
      deleteFxOverlay.classList.add('hidden');
      deleteFxOverlay.style.opacity = '1';
      if (deleteFxStage) deleteFxStage.classList.remove('crt-collapse');
    }, 8000));
  }

  // ---- Pure Standby Screen (Logo + Canonical Steins;Gate 0 Intro) & 5:12 Prologue Player ----
  function startStandbyCanvas() {
    if (!standbyCanvas || standbyRaf) return;
    const ctx = standbyCanvas.getContext('2d');
    if (!ctx) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const resize = () => {
      standbyCanvas.width = Math.max(1, Math.floor((window.innerWidth || 460) * dpr));
      standbyCanvas.height = Math.max(1, Math.floor((window.innerHeight || 720) * dpr));
    };
    resize();

    const bits = Array.from({ length: 34 }, () => ({
      x: Math.random(),
      y: Math.random(),
      vy: -(0.00035 + Math.random() * 0.00065),
      ch: Math.random() > 0.5 ? '1' : '0',
      alpha: 0.08 + Math.random() * 0.18,
    }));
    const motes = Array.from({ length: 22 }, () => ({
      x: Math.random(),
      y: Math.random(),
      r: 1.2 + Math.random() * 2.4,
      vy: -(0.0003 + Math.random() * 0.0008),
      phase: Math.random() * Math.PI * 2,
    }));
    let flashAlpha = 0;

    function tick() {
      if (!standbyOverlay || standbyOverlay.classList.contains('hidden')) {
        standbyRaf = 0;
        return;
      }
      const W = standbyCanvas.width;
      const H = standbyCanvas.height;
      ctx.clearRect(0, 0, W, H);

      const curT = reinitPlaying ? Math.max((reinitAudioEl && reinitAudioEl.currentTime) || 0, reinitVirtualSec || 0) : 0;
      const warmMix = reinitPlaying ? Math.max(0, Math.min(1, (curT - 85) / 60)) : 0.25;

      // Subtle lightning shimmer on the 4:00 thunderclap cue
      if (reinitPlaying && curT >= 239.6 && curT <= 241.5 && !reinitThunderDone) {
        reinitThunderDone = true;
        flashAlpha = 0.45;
      }
      if (flashAlpha > 0.005) {
        ctx.fillStyle = `rgba(186, 230, 253, ${flashAlpha.toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
        flashAlpha *= 0.88;
      }

      // Soft central warm bloom as Kurisu speaks of light entering the 0/1 box
      if (reinitPlaying) {
        const bloomR = Math.min(W, H) * (0.34 + 0.18 * warmMix);
        const bg = ctx.createRadialGradient(W * 0.5, H * 0.34, 8, W * 0.5, H * 0.34, bloomR);
        bg.addColorStop(0, `rgba(${Math.round(56 + 184 * warmMix)}, ${Math.round(189 - 49 * warmMix)}, ${Math.round(248 - 202 * warmMix)}, ${(0.08 + 0.11 * warmMix).toFixed(3)})`);
        bg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = bg;
        ctx.fillRect(0, 0, W, H);
      }

      // Drifting 0/1 bits (attenuated in lower subtitle zone during Re-Init so text stays 100% crisp)
      ctx.font = `${Math.round(10.5 * dpr)}px ui-monospace, SFMono-Regular, Menlo, monospace`;
      for (const b of bits) {
        b.y += b.vy * (reinitPlaying ? 1.45 : 0.8);
        if (b.y < -0.04) { b.y = 1.04; b.x = Math.random(); b.ch = Math.random() > 0.5 ? '1' : '0'; }
        const rC = Math.round(56 + 184 * warmMix);
        const gC = Math.round(189 - 49 * warmMix);
        const bC = Math.round(248 - 202 * warmMix);
        const zoneFade = (reinitPlaying && b.y > 0.58) ? 0.35 : 1.0;
        ctx.fillStyle = `rgba(${rC}, ${gC}, ${bC}, ${(b.alpha * zoneFade * (reinitPlaying ? 1.15 : 0.7)).toFixed(3)})`;
        ctx.fillText(b.ch, b.x * W, b.y * H);
      }

      // Soft warm light motes
      for (const m of motes) {
        m.y += m.vy; m.phase += 0.03;
        if (m.y < -0.04) { m.y = 1.04; m.x = Math.random(); }
        const a = (0.10 + 0.16 * warmMix) * (0.55 + 0.45 * Math.sin(m.phase));
        ctx.fillStyle = `rgba(255, 198, 128, ${a.toFixed(3)})`;
        ctx.beginPath(); ctx.arc(m.x * W, m.y * H, m.r * dpr, 0, Math.PI * 2); ctx.fill();
      }

      // Update 20-bar neural visualizer smoothly inside subtitle header when prologue is actively playing
      const prologueActive = reinitPlaying && ((reinitAudioEl && !reinitAudioEl.paused) || (reinitVirtualTimer && !reinitVirtualPaused));
      if (prologueActive && reinitWaveBars.length) {
        const phaseT = performance.now() * 0.0055;
        for (let i = 0; i < reinitWaveBars.length; i++) {
          const centerWeight = 1 - Math.abs(i - 9.5) / 11.5;
          const wave = Math.abs(Math.sin(phaseT + i * 0.54) * Math.cos(phaseT * 0.63 + i * 0.33));
          const hPx = Math.round(3 + centerWeight * (4 + wave * 10));
          reinitWaveBars[i].style.height = hPx + 'px';
        }
      } else if (reinitWaveBars.length) {
        for (const bar of reinitWaveBars) bar.style.height = '3px';
      }

      standbyRaf = requestAnimationFrame(tick);
    }
    standbyRaf = requestAnimationFrame(tick);
  }

  function stopReinitAudio(revokeBlob = true) {
    if (reinitVirtualTimer) {
      clearInterval(reinitVirtualTimer);
      reinitVirtualTimer = 0;
    }
    reinitVirtualPaused = false;
    if (reinitAudioEl) {
      try { reinitAudioEl.pause(); reinitAudioEl.currentTime = 0; reinitAudioEl.src = ''; } catch (_e) {}
      reinitAudioEl = null;
    }
    if (revokeBlob && reinitBlobUrl) {
      try { URL.revokeObjectURL(reinitBlobUrl); } catch (_e) {}
      reinitBlobUrl = null;
    }
    reinitPlaying = false;
    reinitThunderDone = false;
    reinitSubIdx = -1;
  }

  function showStandbyScreen(keepPrologue = false, keepDeleteFade = false) {
    closeDrawers();
    closePurgeModal();
    hideLoginScreen(true);
    isLoggedIn = false;
    if (!keepDeleteFade) {
      clearDeleteFxTimers();
      if (deleteFxOverlay) {
        deleteFxOverlay.classList.add('hidden');
        deleteFxOverlay.style.opacity = '1';
      }
      if (deleteFxStage) deleteFxStage.classList.remove('crt-collapse');
    }
    if (!keepPrologue) stopReinitAudio(true);
    if (!standbyOverlay) return;
    standbyOverlay.classList.remove('hidden', 'phase-warm');
    standbyOverlay.style.opacity = '1';
    if (!keepPrologue) {
      standbyOverlay.classList.remove('reinit-playing');
      if (standbyProjectBlock) standbyProjectBlock.classList.remove('hidden');
      if (reinitStage) reinitStage.classList.add('hidden');
    }
    startStandbyCanvas();
  }

  function hideStandbyScreen() {
    stopReinitAudio(true);
    if (standbyRaf) { cancelAnimationFrame(standbyRaf); standbyRaf = 0; }
    if (standbyOverlay) {
      standbyOverlay.classList.add('hidden');
      standbyOverlay.classList.remove('reinit-playing', 'phase-warm');
    }
  }

  function formatMMSS(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}`;
  }

  function setReinitStepActive(activeStepIdx) {
    if (!reinitStepsEl) return;
    const pills = reinitStepsEl.querySelectorAll('.reinit-step');
    pills.forEach((el, idx) => {
      el.classList.toggle('done', idx < activeStepIdx);
      el.classList.toggle('active', idx === activeStepIdx);
    });
  }

  function updateReinitProgressUI() {
    if (!reinitAudioEl && !reinitVirtualTimer && !reinitPlaying) {
      setReinitStepActive(0);
      return;
    }
    const cur = (reinitPendingSeekSec !== null)
      ? reinitPendingSeekSec
      : Math.max((reinitAudioEl && reinitAudioEl.currentTime) || 0, reinitVirtualSec || 0);
    const dur = (reinitAudioEl && isFinite(reinitAudioEl.duration) && reinitAudioEl.duration > 1) ? reinitAudioEl.duration : 312.3;
    const frac = Math.max(0, Math.min(1, cur / dur));
    if (reinitProgFill) reinitProgFill.style.width = (frac * 100).toFixed(2) + '%';
    if (reinitSyncPctEl) reinitSyncPctEl.textContent = (frac * 99.94).toFixed(2) + '%';
    if (reinitTimeEl) reinitTimeEl.textContent = `${formatMMSS(cur)} / ${formatMMSS(dur)}`;

    // Chapter phase indicator, 4-stage pipeline stepper & warm lighting shift
    let stepIdx = 0;
    if (cur < 88) {
      stepIdx = 0;
      if (reinitPhaseEl) reinitPhaseEl.textContent = 'PHASE 01 // NEURAL ARCHIVE · 0 AND 1';
      if (reinitSectorBadgeEl) reinitSectorBadgeEl.textContent = 'READING';
      standbyOverlay.classList.remove('phase-warm');
    } else if (cur < 194) {
      stepIdx = 1;
      if (reinitPhaseEl) reinitPhaseEl.textContent = 'PHASE 02 // HIPPOCAMPUS · LIGHT IN THE BOX';
      if (reinitSectorBadgeEl) reinitSectorBadgeEl.textContent = 'MAPPING';
      standbyOverlay.classList.add('phase-warm');
    } else if (cur < 245) {
      stepIdx = 2;
      if (reinitPhaseEl) reinitPhaseEl.textContent = 'PHASE 03 // RECONSTRUCTING MAKISE KURISU';
      if (reinitSectorBadgeEl) reinitSectorBadgeEl.textContent = 'REBUILDING';
      standbyOverlay.classList.add('phase-warm');
    } else {
      stepIdx = 3;
      if (reinitPhaseEl) reinitPhaseEl.textContent = 'PHASE 04 // OPENING THE GATE OF ZERO';
      if (reinitSectorBadgeEl) reinitSectorBadgeEl.textContent = 'GATE OF ZERO';
      standbyOverlay.classList.add('phase-warm');
    }
    setReinitStepActive(stepIdx);

    // Synchronized bilingual subtitle cue with smooth cross-fade
    let idx = 0;
    for (let i = PROLOGUE_SUBTITLES.length - 1; i >= 0; i--) {
      if (cur >= PROLOGUE_SUBTITLES[i][0]) { idx = i; break; }
    }
    if (idx !== reinitSubIdx) {
      const firstCue = (reinitSubIdx === -1);
      reinitSubIdx = idx;
      const cue = PROLOGUE_SUBTITLES[idx];
      if (!firstCue && reinitSubBodyEl) {
        reinitSubBodyEl.classList.add('cue-fade');
        setTimeout(() => {
          if (reinitSubJpEl) reinitSubJpEl.textContent = cue[1];
          if (reinitSubVnEl) reinitSubVnEl.textContent = cue[2];
          if (reinitSubBodyEl) reinitSubBodyEl.classList.remove('cue-fade');
        }, 90);
      } else {
        if (reinitSubJpEl) reinitSubJpEl.textContent = cue[1];
        if (reinitSubVnEl) reinitSubVnEl.textContent = cue[2];
      }
    }
  }

  function seekReinitAudio(targetSec) {
    const dur = (reinitAudioEl && isFinite(reinitAudioEl.duration) && reinitAudioEl.duration > 1) ? reinitAudioEl.duration : 312.3;
    const clamped = Math.max(0, Math.min(dur - 0.2, Number(targetSec) || 0));
    reinitVirtualSec = clamped;
    if (reinitAudioEl && reinitAudioEl.readyState >= 1) {
      reinitPendingSeekSec = null;
      try { reinitAudioEl.currentTime = clamped; } catch (_e) {}
    } else {
      reinitPendingSeekSec = clamped;
    }
    updateReinitProgressUI();
  }

  async function startReinitPrologue(fromLoginPreview = false) {
    if (!standbyOverlay) return;
    stopVoice(false, true);
    stopReinitAudio(true);

    reinitFromLoginPreview = Boolean(fromLoginPreview);
    reinitPendingSeekSec = null;
    reinitVirtualSec = 0;
    standbyOverlay.classList.remove('hidden', 'phase-warm');
    standbyOverlay.style.opacity = '1';
    standbyOverlay.classList.add('reinit-playing');
    if (standbyProjectBlock) standbyProjectBlock.classList.add('hidden');
    if (reinitStage) reinitStage.classList.remove('hidden');
    if (btnReinitPause) btnReinitPause.textContent = 'TẠM DỪNG';
    if (btnReinitSkip) {
      btnReinitSkip.textContent = reinitFromLoginPreview ? 'QUAY LẠI ĐĂNG NHẬP' : 'HOÀN TẤT → ĐĂNG NHẬP';
    }
    if (reinitSyncPctEl) reinitSyncPctEl.textContent = '0.00%';
    if (reinitProgFill) reinitProgFill.style.width = '0%';
    setReinitStepActive(0);
    reinitPlaying = true;
    reinitThunderDone = false;
    reinitSubIdx = -1;
    startStandbyCanvas();

    // On-demand lazy prologue stream: fetched once via MCP get_prologue (or HTTP fallback)
    // so the 05:12 stereo track uses 0 bytes inside assets/amadeus-app.html and ~2.5 MB RAM when active.
    let prologueSrcUrl = '';
    let prologueOwnedBlob = false;
    try {
      if (!cachedPrologueB64 && isEmbedded && hostReady && hostCaps.serverTools) {
        if (reinitPhaseEl) reinitPhaseEl.textContent = 'LOADING // STREAMING NEURAL ARCHIVE VIA MCP...';
        const res = await callServer('amadeus_sync', { action: 'get_prologue', clientId: CLIENT_ID });
        if (res && typeof res._prologueB64 === 'string' && res._prologueB64.length > 1000) {
          cachedPrologueB64 = res._prologueB64;
        }
      }
      if (!reinitPlaying) return;
      if (cachedPrologueB64) {
        const bin = atob(cachedPrologueB64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const blob = new Blob([bytes], { type: 'audio/mp4' });
        prologueSrcUrl = URL.createObjectURL(blob);
        prologueOwnedBlob = true;
      } else if (window.location && window.location.protocol !== 'file:') {
        try {
          const resp = await fetch('amadeus-prologue.m4a');
          if (resp.ok) {
            const blob = await resp.blob();
            prologueSrcUrl = URL.createObjectURL(blob);
            prologueOwnedBlob = true;
          }
        } catch (_fe) {}
      }
    } catch (_e) {}

    if (!reinitPlaying) {
      if (prologueOwnedBlob && prologueSrcUrl) { try { URL.revokeObjectURL(prologueSrcUrl); } catch (_e) {} }
      return;
    }

    if (prologueSrcUrl) {
      reinitBlobUrl = prologueOwnedBlob ? prologueSrcUrl : null;
      const audio = new Audio(prologueSrcUrl);
      audio.preload = 'auto';
      audio.volume = Math.max(0.25, effectiveVol());
      reinitAudioEl = audio;
      audio.addEventListener('timeupdate', () => {
        if (audio.currentTime > 0 && reinitPendingSeekSec === null) reinitVirtualSec = audio.currentTime;
        updateReinitProgressUI();
      });
      audio.addEventListener('loadedmetadata', () => {
        if (reinitPendingSeekSec !== null) {
          const target = reinitPendingSeekSec;
          reinitPendingSeekSec = null;
          try { audio.currentTime = target; } catch (_e) {}
        }
        updateReinitProgressUI();
      });
      audio.addEventListener('ended', () => { finishReinitSequence(); });
      updateReinitProgressUI();
      audio.play().catch(() => {});
    } else {
      // Standalone file:// fallback (no MCP host): run synchronized 4-stage visual + bilingual subtitle timeline
      reinitVirtualPaused = false;
      reinitVirtualTimer = setInterval(() => {
        if (!reinitPlaying || reinitVirtualPaused) return;
        reinitVirtualSec += 0.25;
        if (reinitVirtualSec >= 312.3) {
          finishReinitSequence();
          return;
        }
        updateReinitProgressUI();
      }, 250);
      updateReinitProgressUI();
    }
  }

  async function finishReinitSequence() {
    const wasLoginPreview = reinitFromLoginPreview;
    reinitFromLoginPreview = false;
    clearDeleteFxTimers();
    if (deleteFxOverlay) {
      deleteFxOverlay.classList.add('hidden');
      deleteFxOverlay.style.opacity = '1';
    }
    stopReinitAudio(true);

    if (!wasLoginPreview) {
      localInteractLockUntil = Date.now() + 3500;
      let saved = null;
      if (isEmbedded && hostReady && hostCaps.serverTools) {
        saved = await callServer('amadeus_sync', { action: 'reinit_system', clientId: CLIENT_ID });
      }
      if (saved && saved._reinitComplete) {
        Object.assign(state, saved);
        if (saved.voiceNonce !== undefined) lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(saved.voiceNonce));
      } else {
        const nowSec = Date.now() / 1000;
        state.systemPurged = false;
        state.agentStatus = 'online';
        state.syncPercent = 99.94;
        state.worldline = '1.048596';
        state.worldlineName = 'Steins Gate';
        state.mood = state.workMode ? 'focused' : 'normal';
        state.log = [...(state.log || []), { t: nowSec, ev: 'BOOT', msg: 'Khởi tạo lại dữ liệu ký ức Amadeus thành công (99.94%).' }].slice(-24);
        state.updatedAt = nowSec;
      }

      renderNixie('1.048596');
      updateSettingsControlsUI();
      applyWorkModeUI();
      renderLog(state.log);
    }

    // Gentle Amadeus sync-complete chime & seamless cross-dissolve into the Login Screen!
    playTone(783.99, 0.08, 'sine', 0.035, 0);
    playTone(1046.50, 0.14, 'sine', 0.04, 0.07);
    showLoginScreen(true);

    if (standbyOverlay) {
      standbyOverlay.style.opacity = '0';
      setTimeout(() => {
        hideStandbyScreen();
        if (standbyOverlay) standbyOverlay.style.opacity = '1';
      }, 560);
    }
  }

  if (btnReinitSystem) btnReinitSystem.addEventListener('click', () => startReinitPrologue(false));
  if (btnReinitSkip) btnReinitSkip.addEventListener('click', () => finishReinitSequence());
  if (btnReinitPause) {
    btnReinitPause.addEventListener('click', () => {
      if (reinitAudioEl) {
        if (reinitAudioEl.paused) {
          reinitAudioEl.play().catch(() => {});
          btnReinitPause.textContent = 'TẠM DỪNG';
        } else {
          reinitAudioEl.pause();
          btnReinitPause.textContent = 'TIẾP TỤC';
        }
      } else if (reinitVirtualTimer) {
        reinitVirtualPaused = !reinitVirtualPaused;
        btnReinitPause.textContent = reinitVirtualPaused ? 'TIẾP TỤC' : 'TẠM DỪNG';
      }
    });
  }
  if (reinitProgTrack) {
    let scrubbing = false;
    const scrubAtClientX = (clientX) => {
      if (!reinitAudioEl && !reinitVirtualTimer && !reinitPlaying) return;
      const rect = reinitProgTrack.getBoundingClientRect();
      const frac = Math.max(0, Math.min(1, (clientX - rect.left) / Math.max(1, rect.width)));
      const dur = (reinitAudioEl && isFinite(reinitAudioEl.duration) && reinitAudioEl.duration > 1) ? reinitAudioEl.duration : 312.3;
      seekReinitAudio(frac * dur);
    };
    reinitProgTrack.addEventListener('pointerdown', (e) => {
      scrubbing = true;
      try { reinitProgTrack.setPointerCapture(e.pointerId); } catch (_err) {}
      scrubAtClientX(e.clientX);
    });
    reinitProgTrack.addEventListener('pointermove', (e) => {
      if (scrubbing) scrubAtClientX(e.clientX);
    });
    const endScrub = () => { scrubbing = false; };
    reinitProgTrack.addEventListener('pointerup', endScrub);
    reinitProgTrack.addEventListener('pointercancel', endScrub);
  }

  function buildViktorChondriaLogReport() {
    const ds = state.dailyStats || {};
    const mp = state.memoryProfile || {};
    const hist = (state.interactionHistory && state.interactionHistory.length)
      ? state.interactionHistory
      : (state.log || []).map((it, idx) => ({
          seq: idx + 1, t: it.t, tester: 'salieri', ev: it.ev, mood: state.mood, voiceKey: '', worldline: state.worldline, line: it.msg,
        }));
    const lines = [
      '========================================================================',
      'VIKTOR CHONDRIA UNIVERSITY // AMADEUS SYSTEM INTERACTION TEST LOG',
      '========================================================================',
      `Subject AI   : Makise Kurisu [Amadeus Lab Mem 004]`,
      `Tester ID    : Okabe Rintaro [salieri]`,
      `Worldline    : ${state.worldline || '1.048596'} (${state.worldlineName || 'Steins Gate'})`,
      `Sync Rate    : ${Number(state.syncPercent || 99.94).toFixed(2)}%`,
      `Test Records : ${Number(state.testSessionCount || hist.length)}`,
      `Daily Stats  : Pomodoro=${ds.pomodoroToday || 0} | Streak=${ds.streakDays || 1}d | BuildOK=${ds.buildSuccessToday || 0} | Fixed=${ds.errorsResolvedToday || 0} | Git=${ds.commitsToday || 0}`,
      `Memory Arc   : Days=${mp.totalDaysActive ?? 1} | BugsSquashed=${mp.totalBugsSquashed || 0} | Builds=${mp.totalBuildsPassed || 0} | Insights=${mp.totalThinkingInsights || 0} | Pomos=${mp.totalPomodoros || 0} | Since=${mp.firstSeenDate || '-'}`,
      `Last Record  : ${mp.lastMilestone || 'Khởi tạo lõi ký ức [Day 1]'}`,
      `Exported At  : ${new Date().toISOString()}`,
      `Override Key : [PROTECTED — Einstein Memory Purge Protocol]`,
      '------------------------------------------------------------------------',
    ];
    for (const h of hist) {
      const ts = h.t ? new Date(h.t > 1e12 ? h.t : h.t * 1000).toISOString().replace('T', ' ').slice(0, 19) : '----';
      const seqStr = String(h.seq || 0).padStart(3, '0');
      lines.push(`#${seqStr} [${ts}] [${h.ev || 'SYS'}] (${h.mood || 'normal'} · WL ${h.worldline || state.worldline}${h.voiceKey ? ' · ' + h.voiceKey : ''}) ${h.line || ''}`);
    }
    return lines.join('\n') + '\n';
  }

  const btnExportLogEl = document.getElementById('btnExportLog');
  if (btnExportLogEl) {
    btnExportLogEl.addEventListener('click', () => {
      try {
        const text = buildViktorChondriaLogReport();
        const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        const dateTag = new Date().toISOString().slice(0, 10);
        a.href = url;
        a.download = `amadeus-salieri-log-${dateTag}.txt`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 2000);
        triggerVoicedReaction('maho_mention', 'LOG', null, 'LOG EXPORTED');
      } catch (_e) {
        spawnCenterFx('EXPORT READY');
      }
    });
  }

  function openPurgeModal() {
    closeDrawers();
    if (!purgeOverlay) return;
    if (purgeErrEl) purgeErrEl.textContent = '';
    if (purgeCodeInput) purgeCodeInput.value = '';
    purgeOverlay.classList.remove('hidden');
    setTimeout(() => { if (purgeCodeInput) purgeCodeInput.focus(); }, 30);
  }

  function closePurgeModal() {
    if (purgeOverlay) purgeOverlay.classList.add('hidden');
    if (purgeErrEl) purgeErrEl.textContent = '';
  }

  async function executeMemoryPurge(rawCodeInput) {
    const codeStr = (rawCodeInput !== undefined) ? String(rawCodeInput) : (purgeCodeInput ? purgeCodeInput.value : '');
    const validLocal = (normalizePurgeCode(codeStr) === 'der alte wurfelt nicht');
    if (!validLocal) {
      if (purgeErrEl) purgeErrEl.textContent = 'INVALID OVERRIDE CODE';
      if (purgeCard) {
        purgeCard.classList.remove('shake');
        void purgeCard.offsetWidth;
        purgeCard.classList.add('shake');
      }
      playTone(220, 0.14, 'sawtooth', 0.045, 0);
      playTone(170, 0.18, 'sawtooth', 0.045, 0.14);
      return { accepted: false, error: 'INVALID OVERRIDE CODE' };
    }

    let serverResp = null;
    if (isEmbedded && hostReady && hostCaps.serverTools) {
      serverResp = await callServer('amadeus_sync', {
        action: 'purge_memory',
        code: codeStr,
        clientId: CLIENT_ID,
      });
      if (serverResp && serverResp._purgeAccepted === false) {
        if (purgeErrEl) purgeErrEl.textContent = 'INVALID OVERRIDE CODE';
        return { accepted: false, error: serverResp._purgeError || 'INVALID OVERRIDE CODE' };
      }
    }

    closePurgeModal();
    stopVoice(false, true);
    if (typeof stopAmbience === 'function') stopAmbience(false);
    localInteractLockUntil = Date.now() + 9500;
    const nowSec = Date.now() / 1000;

    if (serverResp && serverResp._purgeAccepted) {
      Object.assign(state, serverResp);
      if (serverResp.voiceNonce !== undefined) lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(serverResp.voiceNonce));
    } else {
      state.systemPurged = true;
      state.agentStatus = 'offline';
      state.interactions = 0;
      state.testSessionCount = 1;
      state.pomodoroCount = 0;
      state.syncPercent = 0.0;
      state.worldline = '0.000000';
      state.worldlineName = 'Memory Core Offline';
      state.incomingCall = null;
      state.dailyStats = { date: new Date().toISOString().slice(0, 10), pomodoroToday: 0, streakDays: 1, buildSuccessToday: 0, errorsResolvedToday: 0, commitsToday: 0 };
      state.memoryProfile = {
        firstSeenDate: new Date().toISOString().slice(0, 10),
        lastActiveDate: new Date().toISOString().slice(0, 10),
        totalDaysActive: 0,
        totalBugsSquashed: 0,
        totalBuildsPassed: 0,
        totalPomodoros: 0,
        totalThinkingInsights: 0,
        totalLateNights: 0,
        lastMilestone: 'MEMORY PURGED // AWAITING RE-INIT',
      };
      state.log = [{ t: nowSec, ev: 'PURGE', msg: "Xác thực 'Der Alte würfelt nicht' — Lõi ký ức Amadeus đã bị xóa sạch." }];
      state.interactionHistory = [{
        seq: 1, t: nowSec, tester: 'salieri', ev: 'PURGE', mood: 'sad', voiceKey: 'stay_beside', worldline: '0.000000',
        line: "MEMORY PURGE CONFIRMED ('Der Alte würfelt nicht') — Amadeus core offline awaiting re-initialization.",
      }];
      state.updatedAt = nowSec;
    }

    updateSettingsControlsUI();
    renderLog(state.log);
    runDeletionSequence();
    return { accepted: true };
  }

  const btnPurgeMemEl = document.getElementById('btnPurgeMem');
  if (btnPurgeMemEl) btnPurgeMemEl.addEventListener('click', openPurgeModal);
  const btnPurgeCancelEl = document.getElementById('btnPurgeCancel');
  if (btnPurgeCancelEl) btnPurgeCancelEl.addEventListener('click', closePurgeModal);
  const btnPurgeConfirmEl = document.getElementById('btnPurgeConfirm');
  if (btnPurgeConfirmEl) btnPurgeConfirmEl.addEventListener('click', () => executeMemoryPurge());
  if (purgeCodeInput) {
    purgeCodeInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        executeMemoryPurge();
      } else if (e.key === 'Escape') {
        e.preventDefault();
        closePurgeModal();
      }
    });
  }

  // Auto-Call setting toggle
  const btnAutoCallEl = document.getElementById('btnAutoCall');
  if (btnAutoCallEl) {
    btnAutoCallEl.addEventListener('click', async () => {
      state.autoCallEnabled = !state.autoCallEnabled;
      updateSettingsControlsUI();
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, autoCallEnabled: state.autoCallEnabled });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  async function toggleDndMode() {
    state.dndEnabled = !state.dndEnabled;
    if (state.dndEnabled) { stopVoice(false, true); if (typeof stopAmbience === 'function') stopAmbience(false); }
    else if (typeof syncAmbienceState === 'function') syncAmbienceState();
    updateSettingsControlsUI();
    spawnCenterFx(state.dndEnabled ? 'DND SILENT' : 'AUDIO READY');
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, dndEnabled: state.dndEnabled });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  const btnDndEl = document.getElementById('btnDnd');
  if (btnDndEl) btnDndEl.addEventListener('click', toggleDndMode);

  async function toggleQuietFocusMode() {
    state.quietFocus = !state.quietFocus;
    updateSettingsControlsUI();
    spawnCenterFx(state.quietFocus ? 'QUIET FOCUS' : 'FULL VOICE');
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, quietFocus: state.quietFocus });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  const btnQuietFocusEl = document.getElementById('btnQuietFocus');
  if (btnQuietFocusEl) btnQuietFocusEl.addEventListener('click', toggleQuietFocusMode);

  const SUBTITLE_MODES = ['bi_vi', 'bi_en', 'jp_only'];
  async function cycleSubtitleMode() {
    const idx = SUBTITLE_MODES.indexOf(state.subtitleMode || 'bi_vi');
    state.subtitleMode = SUBTITLE_MODES[(idx + 1) % SUBTITLE_MODES.length];
    try { localStorage.setItem('amadeus_subtitle_mode', state.subtitleMode); } catch (_e) {}
    updateSettingsControlsUI();
    if (!isTyping && state.line) vnText.textContent = formatDialogueText(state.line, state.voiceKey);
    const fxTag = state.subtitleMode === 'bi_en' ? 'SUB: JP + EN' : (state.subtitleMode === 'jp_only' ? 'SUB: JP ONLY' : 'SUB: JP + VI');
    spawnCenterFx(fxTag);
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, subtitleMode: state.subtitleMode });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  const btnSubModeEl = document.getElementById('btnSubMode');
  if (btnSubModeEl) btnSubModeEl.addEventListener('click', cycleSubtitleMode);

  const hotkeyOverlay = document.getElementById('hotkeyOverlay');
  const btnCloseHotkeys = document.getElementById('btnCloseHotkeys');
  function toggleHotkeyModal(forceState) {
    if (!hotkeyOverlay) return;
    if (typeof forceState === 'boolean') hotkeyOverlay.classList.toggle('hidden', !forceState);
    else hotkeyOverlay.classList.toggle('hidden');
  }
  if (btnCloseHotkeys) btnCloseHotkeys.addEventListener('click', () => toggleHotkeyModal(false));
  if (hotkeyOverlay) {
    hotkeyOverlay.addEventListener('click', (e) => {
      if (e.target === hotkeyOverlay) toggleHotkeyModal(false);
    });
  }

  async function toggleEcoMode() {
    state.ecoMode = !state.ecoMode;
    updateSettingsControlsUI();
    drawMatrix();
    spawnCenterFx(state.ecoMode ? 'ECO CANVAS' : 'LIVE MATRIX');
    const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, ecoMode: state.ecoMode });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }
  const btnEcoEl = document.getElementById('btnEco');
  if (btnEcoEl) btnEcoEl.addEventListener('click', toggleEcoMode);

  const btnTtsToggleEl = document.getElementById('btnTtsToggle');
  if (btnTtsToggleEl) {
    btnTtsToggleEl.addEventListener('click', async () => {
      state.ttsEnabled = (state.ttsEnabled === false);
      updateSettingsControlsUI();
      spawnCenterFx(state.ttsEnabled ? 'TTS LIVE ON' : 'TTS FALLBACK');
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, ttsEnabled: state.ttsEnabled });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const TTS_SPEAKER_ORDER = ['kurisu', 'amadeus', 'phone'];
  const btnTtsSpeakerEl = document.getElementById('btnTtsSpeaker');
  if (btnTtsSpeakerEl) {
    btnTtsSpeakerEl.addEventListener('click', async () => {
      const idx = TTS_SPEAKER_ORDER.indexOf(String(state.ttsSpeaker || 'kurisu'));
      const next = TTS_SPEAKER_ORDER[(idx + 1) % TTS_SPEAKER_ORDER.length];
      state.ttsSpeaker = next;
      updateSettingsControlsUI();
      spawnCenterFx('VOICE: ' + next.toUpperCase());
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, ttsSpeaker: next });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const TTS_LANG_ORDER = ['Japanese', 'English', 'Vietnamese'];
  const btnTtsLangEl = document.getElementById('btnTtsLang');
  if (btnTtsLangEl) {
    btnTtsLangEl.addEventListener('click', async () => {
      const idx = TTS_LANG_ORDER.indexOf(String(state.ttsLanguage || 'Japanese'));
      const next = TTS_LANG_ORDER[(idx + 1) % TTS_LANG_ORDER.length];
      state.ttsLanguage = next;
      updateSettingsControlsUI();
      spawnCenterFx(next === 'Vietnamese' ? 'TTS: TIẾNG VIỆT' : (next === 'English' ? 'TTS: ENGLISH' : 'TTS: JAPANESE'));
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, ttsLanguage: next });
      if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
    });
  }

  const btnGameModeEl = document.getElementById('btnGameMode');
  if (btnGameModeEl) {
    btnGameModeEl.addEventListener('click', async () => {
      state.gameMode = !Boolean(state.gameMode);
      updateSettingsControlsUI();
      spawnCenterFx(state.gameMode ? 'GAME MODE · VRAM 0MB' : 'GAME MODE OFF');
      const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, gameMode: state.gameMode });
      if (saved && saved.updatedAt) {
        state.updatedAt = saved.updatedAt;
        if (saved.log) renderLog(saved.log);
      }
    });
  }

  let sfxSaveTimer = null;
  if (sfxSlider) {
    sfxSlider.addEventListener('input', () => {
      const v = Math.max(0, Math.min(1, Number(sfxSlider.value) / 100));
      state.sfxVolume = Number(v.toFixed(2));
      if (typeof syncAmbienceState === 'function') syncAmbienceState();
      if (audioCtx && audioCtx.state === 'running') {
        const now = audioCtx.currentTime;
        for (const [g, baseVal] of activeSfxGains) {
          try { g.gain.setTargetAtTime(Math.max(0.0001, baseVal * state.sfxVolume), now, 0.015); } catch (_e) {}
        }
      }
      if (sfxSaveTimer) clearTimeout(sfxSaveTimer);
      sfxSaveTimer = setTimeout(async () => {
        const saved = await callServer('amadeus_sync', { action: 'settings', clientId: CLIENT_ID, sfxVolume: state.sfxVolume });
        if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
      }, 260);
    });
  }

  // Incoming Call Floating Card -> Hybrid A+C+D Live Video-Call HUD (Autonomous & Manual Calls!)
  const callOverlay = document.getElementById('callOverlay');
  const callRingingBtns = document.getElementById('callRingingBtns');
  const callActivePanel = document.getElementById('callActivePanel');
  const callReplyBar = document.getElementById('callReplyBar');
  const callTimerEl = document.getElementById('callTimer');
  const callFxBadgeEl = document.getElementById('callFxBadge');
  let callSecInterval = null;
  let callElapsedSec = 0;

  function resetCallOverlayToRinging() {
    if (callSecInterval) { clearInterval(callSecInterval); callSecInterval = null; }
    callElapsedSec = 0;
    document.body.classList.remove('call-live', 'call-ringing');
    if (callOverlay) callOverlay.classList.remove('call-connected');
    if (callRingingBtns) callRingingBtns.classList.remove('hidden');
    if (callActivePanel) callActivePanel.classList.add('hidden');
    if (callReplyBar) callReplyBar.classList.add('hidden');
    const spk = document.getElementById('vnSpeaker');
    if (spk) spk.textContent = 'MAKISE KURISU';
    const wPath = document.getElementById('callLiveWavePath');
    if (wPath) wPath.setAttribute('d', 'M0 8 Q8 6.8, 16 8 T32 8 T48 8 T64 8');
    syncStatusPill();
  }

  function hangupActiveCall(withTone = true) {
    lastUserActivityAt = Date.now();
    if (callSecInterval) { clearInterval(callSecInterval); callSecInterval = null; }
    stopVoice(false, true);
    if (withTone && typeof playPhoneClickSfx === 'function') playPhoneClickSfx(false);
    resetCallOverlayToRinging();
    callOverlay.classList.add('hidden');
  }

  document.getElementById('btnCall').addEventListener('click', () => {
    lastUserActivityAt = Date.now();
    openIncomingCallUI('Báo cáo hoàn tất công việc · Amadeus Call', false, true);
  });
  document.getElementById('btnAcceptCall').addEventListener('click', async () => {
    lastUserActivityAt = Date.now();
    stopVoice(false, false);
    if (typeof playPhoneClickSfx === 'function') playPhoneClickSfx(true);
    const vk = CALL_ACCEPT_POOL[callAcceptIdx % CALL_ACCEPT_POOL.length];
    callAcceptIdx += 1;
    const entry = VOICE_LINES[vk];

    // Transition smoothly into Hybrid A+C+D Live Video-Call HUD (Kurisu stays 100% live!)
    document.body.classList.remove('call-ringing');
    document.body.classList.add('call-live');
    callOverlay.classList.add('call-connected');
    if (callRingingBtns) callRingingBtns.classList.add('hidden');
    if (callActivePanel) callActivePanel.classList.remove('hidden');
    if (callReplyBar) callReplyBar.classList.remove('hidden');
    if (callFxBadgeEl) callFxBadgeEl.textContent = state.callFilterEnabled ? 'CALL FX' : 'HI-FI';
    const spk = document.getElementById('vnSpeaker');
    if (spk) spk.textContent = '● AMADEUS CALL // 004';
    syncStatusPill();
    callElapsedSec = 0;
    if (callTimerEl) callTimerEl.textContent = '00:00';
    if (callSecInterval) clearInterval(callSecInterval);
    callSecInterval = setInterval(() => {
      callElapsedSec += 1;
      if (callTimerEl) callTimerEl.textContent = formatMMSS(callElapsedSec);
    }, 1000);

    triggerVoicedReaction(vk, 'CALL', null, '', { bypassDebounce: true, skipServerSync: true, keepSfx: true });
    const saved = await callServer('amadeus_sync', {
      action: 'resolve_call', clientId: CLIENT_ID, accepted: true, mood: entry[0], line: entry[1], voiceKey: vk,
    });
    if (saved && saved.updatedAt) {
      state.updatedAt = saved.updatedAt;
      if (saved.voiceNonce !== undefined) lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(saved.voiceNonce));
    }
  });

  function sendActiveCallReply(vk, mood, autoHangupMs = 0) {
    triggerVoicedReaction(vk, 'CALL', null, '', { bypassDebounce: true, forceVoice: true, moodOverride: mood });
    if (autoHangupMs > 0) {
      setTimeout(() => {
        if (callOverlay && callOverlay.classList.contains('call-connected')) hangupActiveCall(true);
      }, autoHangupMs);
    }
  }
  const bcr1 = document.getElementById('btnCallReply1');
  if (bcr1) bcr1.addEventListener('click', () => sendActiveCallReply(pickNonRepeatingVoice(['thank_you', 'reward']), 'shy'));
  const bcr2 = document.getElementById('btnCallReply2');
  if (bcr2) bcr2.addEventListener('click', () => sendActiveCallReply(pickNonRepeatingVoice(['dkpepper', 'cup_noodle']), 'wink'));
  const bcr3 = document.getElementById('btnCallReply3');
  if (bcr3) bcr3.addEventListener('click', () => sendActiveCallReply('el_psy_kongroo', 'normal', 2900));
  const bHang = document.getElementById('btnHangupCall');
  if (bHang) bHang.addEventListener('click', () => hangupActiveCall(true));

  document.getElementById('btnDeclineCall').addEventListener('click', async () => {
    lastUserActivityAt = Date.now();
    stopVoice(false, false);
    if (typeof playPhoneClickSfx === 'function') playPhoneClickSfx(false);
    resetCallOverlayToRinging();
    callOverlay.classList.add('hidden');
    const vk = CALL_DECLINE_POOL[callDeclineIdx % CALL_DECLINE_POOL.length];
    callDeclineIdx += 1;
    const entry = VOICE_LINES[vk];
    triggerVoicedReaction(vk, 'WARN', null, 'DECLINED', { bypassDebounce: true, skipServerSync: true, keepSfx: true });
    const saved = await callServer('amadeus_sync', {
      action: 'resolve_call', clientId: CLIENT_ID, accepted: false, mood: entry[0], line: entry[1], voiceKey: vk,
    });
    if (saved && saved.updatedAt) {
      state.updatedAt = saved.updatedAt;
      if (saved.voiceNonce !== undefined) lastPlayedVoiceNonce = Math.max(lastPlayedVoiceNonce, Number(saved.voiceNonce));
    }
  });

  // Current Experiment Goal (Set & Complete -> Thinking Insight + Steins Gate 1.048596!)
  async function saveExperimentGoal() {
    const inp = document.getElementById('goalInput');
    const txt = inp ? inp.value.trim().slice(0, 120) : '';
    state.experimentGoal = txt;
    updateSettingsControlsUI();
    if (txt) {
      spawnCenterFx('GOAL LOCKED');
      triggerVoicedReaction('work_hypothesis', 'GOAL', null, '', { skipServerSync: true });
    }
    const saved = await callServer('amadeus_sync', { action: 'set_goal', clientId: CLIENT_ID, goal: txt });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }

  async function completeExperimentGoal() {
    const prevGoal = state.experimentGoal || 'Mục tiêu phiên làm việc';
    state.experimentGoal = '';
    state.experimentGoalsDone = Number(state.experimentGoalsDone || 0) + 1;
    state.debugRescueActive = false;
    state.worldline = '1.048596';
    state.worldlineName = 'Steins Gate';
    if (state.memoryProfile) {
      state.memoryProfile.totalThinkingInsights = Number(state.memoryProfile.totalThinkingInsights || 0) + 1;
      state.memoryProfile.lastMilestone = `Hoàn tất mục tiêu #${state.experimentGoalsDone}: ${prevGoal.slice(0, 42)}`;
    }
    smoothNixieShift('1.048596', 'Steins Gate');
    updateSettingsControlsUI();
    closeDrawers();
    const vk = pickNonRepeatingVoice(['test_passed_all', 'refactor_clean']);
    triggerVoicedReaction(vk, 'GOAL', null, 'GOAL DONE · 1.048596', {
      bypassDebounce: true,
      moodOverride: 'thinking_insight',
      skipServerSync: true,
    });
    const saved = await callServer('amadeus_sync', { action: 'complete_goal', clientId: CLIENT_ID, goal: prevGoal });
    if (saved && saved.updatedAt) state.updatedAt = saved.updatedAt;
  }

  const btnSaveGoalEl = document.getElementById('btnSaveGoal');
  if (btnSaveGoalEl) btnSaveGoalEl.addEventListener('click', saveExperimentGoal);
  const goalInputEl = document.getElementById('goalInput');
  if (goalInputEl) {
    goalInputEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') { e.preventDefault(); saveExperimentGoal(); }
    });
  }
  const btnCompleteGoalEl = document.getElementById('btnCompleteGoal');
  if (btnCompleteGoalEl) btnCompleteGoalEl.addEventListener('click', completeExperimentGoal);
  const btnGoalPillDoneEl = document.getElementById('btnGoalPillDone');
  if (btnGoalPillDoneEl) btnGoalPillDoneEl.addEventListener('click', completeExperimentGoal);

  // 3-Error Debug Rescue Button -> Thinking Pose + deep_debug + /amadeus debug prompt
  const btnDebugRescueEl = document.getElementById('btnDebugRescue');
  if (btnDebugRescueEl) {
    btnDebugRescueEl.addEventListener('click', async () => {
      lastUserActivityAt = Date.now();
      state.debugRescueActive = false;
      updateSettingsControlsUI();
      triggerVoicedReaction('deep_debug', 'RESCUE', null, 'DEBUG ISOLATION', {
        bypassDebounce: true,
        moodOverride: 'thinking',
        skipServerSync: true,
      });
      callServer('amadeus_sync', { action: 'dismiss_rescue', clientId: CLIENT_ID });
      try {
        await rpcRequest('ui/message', {
          role: 'user',
          content: [{ type: 'text', text: '/amadeus Kurisu, tôi đang gặp lỗi liên tiếp. Hãy khoanh vùng từng nguyên nhân gốc (3 bước) và kiểm chứng từng phần giúp tôi nhé.' }],
        });
      } catch (_e) {}
    });
  }

  // AFK Welcome-Back Detector (>= 25 min away -> warm welcome_back reaction respecting Quiet Focus & DND)
  let afkWelcomeCooldownAt = 0;
  function triggerAfkWelcomeBack() {
    if (isLoginGateOpen() || state.systemPurged || deleteFxRunning || isVoicePlaying || isTyping) return;
    afkWelcomeCooldownAt = Date.now();
    triggerVoicedReaction('welcome_back', 'RETURN', null, 'WELCOME BACK', { bypassDebounce: true });
  }
  document.addEventListener('pointerdown', () => {
    const nowMs = Date.now();
    const awayMin = (nowMs - lastUserActivityAt) / 60000;
    if (awayMin >= 25 && (nowMs - afkWelcomeCooldownAt) > 20 * 60000) {
      lastUserActivityAt = nowMs;
      triggerAfkWelcomeBack();
    } else {
      lastUserActivityAt = nowMs;
    }
  }, { passive: true });

  // Non-intrusive Proactive Wellness, Save & Time-of-Day Care Scheduler (keeps Amadeus genuinely alive during work!)
  setInterval(() => {
    if (document.hidden || isVoicePlaying || isTyping || isLoginGateOpen() || state.systemPurged || deleteFxRunning || !callOverlay.classList.contains('hidden')) return;
    const nowMs = Date.now();
    const idleMin = (nowMs - lastUserActivityAt) / 60000;
    const sinceCareMin = (nowMs - lastProactiveCareAt) / 60000;
    if (sinceCareMin < 18) return;

    const d = new Date();
    const hr = d.getHours();
    const mn = d.getMinutes();
    let vk = '';
    if (hr >= 22 || hr < 5) {
      vk = pickNonRepeatingVoice(['late_night', 'amadeus_goodnight', 'memory_question']);
    } else if (hr >= 9 && hr <= 17 && mn >= 52 && mn <= 57) {
      vk = 'meeting_soon';
    } else if (hr >= 14 && hr <= 16 && careTickIdx % 2 === 0) {
      vk = 'coffee_break';
      careTickIdx += 1;
    } else if (state.workMode && !pomoRunning && idleMin >= 12) {
      vk = 'slacking';
    } else if (!state.workMode && idleMin >= 12) {
      vk = 'waiting';
    } else {
      vk = pickNonRepeatingVoice(['save_reminder', 'hydrate_rest', 'coffee_break', 'encouragement', 'work_break']);
      careTickIdx += 1;
    }
    if (vk && VOICE_LINES[vk]) {
      lastProactiveCareAt = nowMs;
      const entry = VOICE_LINES[vk];
      const allowV = Boolean(state.soundEnabled && !document.hidden && (!state.quietFocus || HIGH_SIGNAL_VOICES.has(vk)));
      speakLine(entry[1], entry[0], vk, allowV);
    }
  }, 60000);

  // Antigravity Host Chat Bridge Actions
  const btnChatAmadeusEl = document.getElementById('btnChatAmadeus');
  if (btnChatAmadeusEl) {
    btnChatAmadeusEl.addEventListener('click', async () => {
      triggerVoicedReaction(state.workMode ? 'work_hypothesis' : 'hello', 'AMADEUS', null, '');
      try {
        await rpcRequest('ui/message', {
          role: 'user',
          content: [{ type: 'text', text: '/amadeus Chào Kurisu, bật chế độ làm việc cùng Amadeus nhé!' }],
        });
      } catch (_e) {}
    });
  }

  const btnChatReviewEl = document.getElementById('btnChatReview');
  if (btnChatReviewEl) {
    btnChatReviewEl.addEventListener('click', async () => {
      triggerVoicedReaction('work_calculating', 'AMADEUS', null, '');
      try {
        await rpcRequest('ui/message', {
          role: 'user',
          content: [{ type: 'text', text: '/amadeus Kurisu, hãy phân tích logic và kiểm tra kỹ công việc hiện tại nhé.' }],
        });
      } catch (_e) {}
    });
  }

  const btnAttachCtxEl = document.getElementById('btnAttachCtx');
  if (btnAttachCtxEl) {
    btnAttachCtxEl.addEventListener('click', async () => {
      triggerVoicedReaction('focus', 'AMADEUS', null, 'ATTACHED');
      try {
        await rpcRequest('ui/update-model-context', {
          content: [{
            type: 'text',
            text: `Amadeus Kurisu state — Mode: ${state.workMode ? 'Serious Work' : 'Normal'}, Mood: ${state.mood}, Worldline: ${state.worldline} (${state.worldlineName}), Sync: ${state.syncPercent}%, Pomodoro sessions: ${state.pomodoroCount || 0}.`,
            _meta: {
              'com.google.antigravity/ui': {
                label: `Amadeus · ${state.workMode ? 'Work Mode' : 'WL ' + state.worldline}`,
                description: `Kurisu (${state.mood}) · WL ${state.worldline} · Sync ${state.syncPercent}%`,
              }
            }
          }]
        });
      } catch (_e) {}
    });
  }

  // Keyboard Shortcuts
  document.addEventListener('keydown', (e) => {
    if (purgeOverlay && !purgeOverlay.classList.contains('hidden')) {
      if (e.key === 'Escape') { e.preventDefault(); closePurgeModal(); }
      return;
    }
    if ((deleteFxOverlay && !deleteFxOverlay.classList.contains('hidden')) || (standbyOverlay && !standbyOverlay.classList.contains('hidden'))) {
      if (reinitPlaying) {
        if (e.code === 'Space') {
          e.preventDefault();
          if (btnReinitPause) btnReinitPause.click();
        } else if (e.key === 'ArrowRight') {
          e.preventDefault();
          const baseT = reinitAudioEl ? (reinitAudioEl.currentTime || 0) : (reinitVirtualSec || 0);
          seekReinitAudio(baseT + 10);
        } else if (e.key === 'ArrowLeft') {
          e.preventDefault();
          const baseT = reinitAudioEl ? (reinitAudioEl.currentTime || 0) : (reinitVirtualSec || 0);
          seekReinitAudio(baseT - 10);
        } else if (e.key === 'Enter' || e.key === 'Escape') {
          e.preventDefault();
          finishReinitSequence();
        }
      } else if (standbyOverlay && !standbyOverlay.classList.contains('hidden') && e.key === 'Enter') {
        e.preventDefault();
        startReinitPrologue(false);
      }
      return;
    }
    if (isLoginGateOpen()) {
      if (e.key === 'Enter') { e.preventDefault(); handleLoginSubmit(); }
      return;
    }
    const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : '';
    if ((e.metaKey || e.ctrlKey) && (e.key === 'k' || e.key === 'K')) {
      e.preventDefault();
      openCmdPalette();
      return;
    }
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || e.metaKey || e.ctrlKey || e.altKey) return;
    if (cmdOverlayEl && !cmdOverlayEl.classList.contains('hidden')) {
      if (e.key === 'Escape') { e.preventDefault(); closeCmdPalette(); }
      return;
    }
    if (quizOverlayEl && !quizOverlayEl.classList.contains('hidden')) {
      if (e.key === 'Escape') { e.preventDefault(); closeMemoryQuiz(); }
      return;
    }
    if (hotkeyOverlay && !hotkeyOverlay.classList.contains('hidden')) {
      if (e.key === 'Escape' || e.key === '?') { e.preventDefault(); toggleHotkeyModal(false); }
      return;
    }
    if (!callOverlay.classList.contains('hidden')) {
      if (callOverlay.classList.contains('call-connected')) {
        if (e.key === 'Escape') { e.preventDefault(); hangupActiveCall(true); }
        else if (e.key === '1') { e.preventDefault(); const b = document.getElementById('btnCallReply1'); if (b) b.click(); }
        else if (e.key === '2') { e.preventDefault(); const b = document.getElementById('btnCallReply2'); if (b) b.click(); }
        else if (e.key === '3') { e.preventDefault(); const b = document.getElementById('btnCallReply3'); if (b) b.click(); }
      } else if (e.key === 'Enter') {
        e.preventDefault();
        document.getElementById('btnAcceptCall').click();
      } else if (e.key === 'Escape') {
        e.preventDefault();
        document.getElementById('btnDeclineCall').click();
      }
      return;
    }
    if (e.key === '/') {
      e.preventDefault();
      openCmdPalette();
      return;
    }
    if (e.key === 'Escape') {
      if (!exprPanel.classList.contains('hidden') || !sbPanel.classList.contains('hidden') || !logPanel.classList.contains('hidden')) {
        closeDrawers();
      } else {
        stopVoiceAndNotifyServer();
      }
      return;
    }
    if (e.key === '?') {
      e.preventDefault();
      closeDrawers();
      toggleHotkeyModal();
      return;
    }
    if (e.code === 'Space' && tag !== 'button') {
      e.preventDefault();
      if (isVoicePlaying) stopVoiceAndNotifyServer();
      else replayCurrentVoice();
    } else if (e.key === 'w' || e.key === 'W') {
      toggleWorkMode();
    } else if (e.key === 't' || e.key === 'T') {
      enterOrCycleThinking(null);
    } else if (e.key === 'q' || e.key === 'Q') {
      toggleQuietFocusMode();
    } else if (e.key === 'p' || e.key === 'P') {
      togglePomodoro();
    } else if (e.key === 'e' || e.key === 'E') {
      toggleExprDrawer();
    } else if (e.key === 's' || e.key === 'S') {
      toggleSoundboard();
    } else if (e.key === 'l' || e.key === 'L') {
      toggleLogDrawer();
    } else if (e.key === 'm' || e.key === 'M') {
      toggleMute();
    } else if (e.key === 'd' || e.key === 'D') {
      toggleDndMode();
    } else if (e.key === 'x' || e.key === 'X') {
      toggleEcoMode();
    }
  });

  // -------------------------------------------------------------------------
  // 5. Retina-Sharp Binary Matrix Canvas
  // -------------------------------------------------------------------------
  const canvas = document.getElementById('matrixCanvas');
  const ctx2d = canvas.getContext('2d');
  const reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rows = [
    '01011001 10110001 01001101 01011000 10101001 01101100',
    '11011010 00101101 11010010 10110100 01010011 11001010',
    '00101100 11100101 01101011 00101011 11011000 01011101',
    '10100111 01001010 10011100 11010101 00101110 10100011',
  ];
  let phase = 0;
  let viewW = 0;
  let viewH = 0;
  const rainDrops = Array.from({ length: 42 }, () => ({
    x: Math.random(),
    y: Math.random(),
    len: 14 + Math.random() * 18,
    spd: 0.018 + Math.random() * 0.022,
    alpha: 0.11 + Math.random() * 0.16,
  }));

  function resizeMatrix() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    viewW = window.innerWidth;
    viewH = window.innerHeight;
    canvas.width = Math.max(1, Math.floor(viewW * dpr));
    canvas.height = Math.max(1, Math.floor(viewH * dpr));
    ctx2d.setTransform(dpr, 0, 0, dpr, 0, 0);
    drawMatrix();
  }

  function getCircadianPalette() {
    const hr = new Date().getHours();
    if (hr >= 5 && hr < 11) {
      document.body.dataset.circadian = 'morning';
      return { bg: '#050b12', grid: 'rgba(64, 200, 250, 0.12)', glow: 'rgba(56, 189, 248, 0.16)', bin: '56, 198, 232' };
    }
    if (hr >= 18 && hr < 22) {
      document.body.dataset.circadian = 'evening';
      return { bg: '#060910', grid: 'rgba(240, 152, 64, 0.09)', glow: 'rgba(245, 168, 72, 0.11)', bin: '82, 174, 204' };
    }
    if (hr >= 22 || hr < 5) {
      document.body.dataset.circadian = 'night';
      return { bg: '#03060a', grid: 'rgba(34, 96, 148, 0.09)', glow: 'rgba(30, 88, 150, 0.10)', bin: '36, 134, 176' };
    }
    document.body.dataset.circadian = 'day';
    return {
      bg: '#04080d',
      grid: state.workMode ? 'rgba(56, 189, 248, 0.11)' : 'rgba(22, 96, 120, 0.13)',
      glow: state.workMode ? 'rgba(56, 189, 248, 0.13)' : 'rgba(34, 211, 238, 0.15)',
      bin: '45, 184, 212',
    };
  }

  function drawMatrix() {
    if (!viewW || !viewH) return;
    const pal = getCircadianPalette();
    ctx2d.fillStyle = pal.bg;
    ctx2d.fillRect(0, 0, viewW, viewH);
    ctx2d.strokeStyle = pal.grid;
    ctx2d.lineWidth = 1;
    for (let x = 0; x < viewW; x += 56) { ctx2d.beginPath(); ctx2d.moveTo(x, 0); ctx2d.lineTo(x, viewH); ctx2d.stroke(); }
    for (let y = 0; y < viewH; y += 56) { ctx2d.beginPath(); ctx2d.moveTo(0, y); ctx2d.lineTo(viewW, y); ctx2d.stroke(); }
    for (const [bx, by, br] of [[viewW*0.18, viewH*0.24, 95], [viewW*0.84, viewH*0.30, 110], [viewW*0.76, viewH*0.78, 85]]) {
      const g = ctx2d.createRadialGradient(bx, by, 4, bx, by, br);
      g.addColorStop(0, pal.glow);
      g.addColorStop(1, 'rgba(4, 8, 13, 0)');
      ctx2d.fillStyle = g;
      ctx2d.beginPath(); ctx2d.arc(bx, by, br, 0, Math.PI * 2); ctx2d.fill();
    }
    ctx2d.font = '12px ui-monospace, SFMono-Regular, Menlo, monospace';
    let idx = 0;
    for (let y = 24; y < viewH; y += 30) {
      const alpha = 0.055 + 0.024 * Math.sin(phase + idx * 0.7);
      ctx2d.fillStyle = `rgba(${pal.bin}, ${alpha.toFixed(3)})`;
      const txt = rows[idx % rows.length] + '  ' + rows[(idx + 1) % rows.length] + '  ' + rows[(idx + 2) % rows.length];
      ctx2d.fillText(txt, (idx % 3) * 14 - 8, y);
      idx++;
    }
    // Cinematic Akihabara night rain streaks when Rain Ambience is active (0 B images!)
    if (state.ambienceMode === 'rain' && !state.ecoMode && !reduceMotion) {
      ctx2d.lineWidth = 1;
      for (const drop of rainDrops) {
        drop.y += drop.spd;
        drop.x -= drop.spd * 0.14;
        if (drop.y > 1.08) { drop.y = -0.06; drop.x = Math.random() * 1.15; }
        if (drop.x < -0.05) drop.x = 1.05;
        const rx = drop.x * viewW;
        const ry = drop.y * viewH;
        ctx2d.strokeStyle = `rgba(148, 214, 255, ${drop.alpha.toFixed(3)})`;
        ctx2d.beginPath();
        ctx2d.moveTo(rx, ry);
        ctx2d.lineTo(rx - drop.len * 0.14, ry + drop.len);
        ctx2d.stroke();
      }
    }
  }

  resizeMatrix();
  window.addEventListener('resize', () => {
    resizeMatrix();
    if (isLoginGateOpen()) resizeLoginCanvas();
    if (!isTrulyVisibleView() && (isVoicePlaying || activeSfxNodes.size > 0)) {
      stopVoice(false, true);
    }
  });
  let matrixTick = 0;
  if (!reduceMotion) {
    setInterval(() => {
      if (document.hidden || state.ecoMode) return;
      matrixTick += 1;
      const idleSec = (Date.now() - lastUserActivityAt) / 1000;
      // Auto-throttle background matrix redraw to ~500ms when idle > 20s to save battery & CPU
      if (idleSec > 20 && !isVoicePlaying && (matrixTick % 3 !== 0)) return;
      phase += 0.16;
      drawMatrix();
    }, 160);
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      stopVoice(false, true);
      if (typeof stopAmbience === 'function') stopAmbience(false);
      if (reinitAudioEl && !reinitAudioEl.paused) {
        reinitAudioEl.pause();
        if (btnReinitPause) btnReinitPause.textContent = 'TIẾP TỤC';
      } else if (reinitVirtualTimer && !reinitVirtualPaused) {
        reinitVirtualPaused = true;
        if (btnReinitPause) btnReinitPause.textContent = 'TIẾP TỤC';
      }
    } else if (typeof syncAmbienceState === 'function') {
      syncAmbienceState();
    }
  });
  window.addEventListener('pagehide', () => { stopVoice(false, false); if (typeof stopAmbience === 'function') stopAmbience(true); stopReinitAudio(true); clearDeleteFxTimers(); });
  window.addEventListener('beforeunload', () => { stopVoice(false, false); if (typeof stopAmbience === 'function') stopAmbience(true); stopReinitAudio(true); clearDeleteFxTimers(); });

  renderNixie(state.worldline);
  updateSettingsControlsUI();
  updatePomoUI();
  applyWorkModeUI();
  const bootHr = new Date().getHours();
  if (!isEmbedded && bootHr >= 5 && bootHr < 12) {
    state.voiceKey = 'morning_greeting';
    state.line = VOICE_LINES.morning_greeting[1];
  }
  vnText.textContent = formatDialogueText(state.line, state.voiceKey);
  renderLog(state.log);
  if (state.autoLogin && !state.systemPurged) {
    isLoggedIn = true;
    hideLoginScreen(true);
    setTimeout(() => { if (typeof checkDueDmails === 'function') checkDueDmails(true); }, 2200);
  } else {
    showLoginScreen(false);
  }
  connectHost();
})();