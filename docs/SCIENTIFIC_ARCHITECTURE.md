<div align="center">

# Kiến trúc Khoa học: Âm thanh, Điểm ảnh & Tương tác

**Tài liệu Đặc tả Kỹ thuật Chuyên sâu — Amadeus Kurisu (*Steins;Gate 0*) v7.4.0**

[![Quay lại README](https://img.shields.io/badge/←_Quay_lại-README.md-4cc2ff?style=flat-square)](../README.md)
[![Contributing](https://img.shields.io/badge/Kỹ_thuật-CONTRIBUTING.md-4ade94?style=flat-square)](../CONTRIBUTING.md)
[![Code of Conduct](https://img.shields.io/badge/Nguyên_tác-CODE__OF__CONDUCT.md-93a4b8?style=flat-square)](../CODE_OF_CONDUCT.md)
[![Content License](https://img.shields.io/badge/Docs_License-CC_BY--NC_4.0-ffd280?style=flat-square)](../LICENSE-CONTENT)
[![Runtime Spec](https://img.shields.io/badge/MCP_App-SEP--1865_%2F_3.69_MiB-f08c2e?style=flat-square)](../assets/amadeus-app.html)
[![Audio DSP](https://img.shields.io/badge/Web_Audio-56_Clips_%2B_Lazy_5%3A12_Prologue-ffd280?style=flat-square)](#chương-i--kiến-trúc-âm-thanh--xử-lý-tín-hiệu-số-dsp)
[![Retina Rig](https://img.shields.io/badge/SVG_Space-300×498_at_2x_WebP-4ade94?style=flat-square)](#chương-ii--hình-học-điểm-ảnh--hệ-tọa-độ-retina-2)

[Tổng quan hệ thống](#tổng-quan-kiến-trúc-đa-tầng) · [Chương I: Âm thanh & DSP](#chương-i--kiến-trúc-âm-thanh--xử-lý-tín-hiệu-số-dsp) · [Chương II: Điểm ảnh Retina 2×](#chương-ii--hình-học-điểm-ảnh--hệ-tọa-độ-retina-2) · [Chương III: Tương tác & FSM](#chương-iii--mô-hình-tương-tác-sinh-học-hành-vi--máy-trạng-thái-fsm) · [Chương IV: Tài nguyên & Kiểm định](#chương-iv--hồ-sơ-tài-nguyên-bảo-mật-sandbox--kiểm-định-định-lượng)

</div>

---

## Tổng quan Kiến trúc Đa tầng

Hệ thống **Amadeus Kurisu** vận hành theo mô hình tách biệt **3 tầng tiến trình** không phụ thuộc thư viện ngoài mạng (`zero-dependency`), giao tiếp đồng bộ qua tệp trạng thái khóa nguyên tử POSIX `fcntl.flock` và cầu nối JSON-RPC 2.0 theo chuẩn **SEP-1865 (MCP Apps)**:

```mermaid
flowchart TB
  subgraph HOST["1. Tầng Host & Lifecycle Hooks (Google Antigravity)"]
    TH["UI Theme: future-gadget-lab.json (Contrast 16.4:1 - 18.2:1)"]
    SK["Skill /amadeus (skills/amadeus/SKILL.md)"]
    HK["Lifecycle Hook (hooks/amadeus-hook.py): SessionStart / PreInvocation / PreToolUse / PostToolUse / Stop"]
  end

  subgraph IPC["2. Tầng Đồng bộ & Phân xử Đơn-khách (bin/amadeus-mcp-server.py)"]
    FL["POSIX fcntl.flock + Atomic Replace (amadeus_state.json)"]
    LS["Single-Consumer Lease: activeClientId / activeClientSeenAt / claimedVoiceNonce / claimedCallNonce"]
    HIST["Viktor Chondria Log Ring Buffer (max 120 interactionHistory entries)"]
  end

  subgraph UI["3. Tầng Trình diễn Self-Contained WebView (assets/amadeus-app.html · 3.69 MiB)"]
    LG["Auth Gate & Living Terminal: LoginOverlay + Command Palette (/ / Cmd+K) + D-Mail + Memory Quiz"]
    RIG["Visual Rig: 4 Retina 2x Poses (50 WebP layers + Micro-Saccades + SVG Steam + Akihabara Rain + Spring Physics)"]
    DSP["Audio DSP: 56 Clips Formant EMA + 2-Way Active CallFX + 0-Byte Lab/Rain Ambience"]
    MEM["Memory Loader & Worldline SVG: On-Demand MCP get_prologue (05:12) + 14-Point Worldline Attractor Graph"]
  end

  HK -->|"Cập nhật sự kiện & hook afplay (macOS)"| FL
  SK -->|"tools/call: amadeus_react / open_amadeus"| FL
  FL <--> LS
  FL --> HIST
  LS <-->|"SEP-1865 postMessage JSON-RPC 2.0 (Adaptive Poll 1.6s-4.0s + forceFocus)"| DSP
  LG --> RIG
  DSP --> RIG
  LG --> MEM
```

---

## Chương I — Kiến trúc Âm thanh & Xử lý Tín hiệu Số (DSP)

### 1.1 Bài toán Tranh chấp Đa khung & Giải thuật Cấp quyền Đơn-khách (`Single-Consumer Lease`)

Khi chạy dưới dạng plugin MCP App trong Antigravity, cùng một tài liệu UI có thể đồng thời tồn tại ở **hai `<iframe>` độc lập** (`aux_pane` bên phải và `global` ở thanh Sidebar bên trái), đồng thời tiến trình `hooks/amadeus-hook.py` cũng có thể kích hoạt phát âm thanh hệ thống trên macOS (`afplay`). Nếu không có cơ chế phân xử tập trung, ba nguồn này sẽ gây **chồng âm / lặp giọng (`echo`)**.

Hệ thống giải quyết triệt để qua **4 lớp khóa liên hoàn**:

1. **Định danh phiên bản WebView (`CLIENT_ID`) & Bộ đếm thế hệ cục bộ (`playGen`, `sfxGen`):** Mỗi iframe khởi tạo một `CLIENT_ID` ngẫu nhiên; mọi yêu cầu `stopVoice()` lập tức tăng `playGen` để hủy ngay các `Promise` giải mã hoặc timer đang chờ (`voiceDelayTimer`).
2. **Bầu chọn chủ sở hữu duy nhất (`activeClientId`) dưới `fcntl.flock`:** Mỗi chu kỳ Adaptive Poll (`1600ms` khi hoạt động ↔ `4000ms` khi nhàn rỗi `> 60s`) hoặc khi nhận kết quả công cụ (`fromToolResult -> pollServerState(true)`), `amadeus-mcp-server.py` thực thi quy tắc bầu chọn đơn-khách:

$$\text{grantOwner}(\text{client}) \iff (\text{curOwner} = \varnothing) \lor (\text{curOwner} = \text{client}) \lor \text{hasFocus} \lor (t_{\text{now}} - \text{curSeen} > 4.0\text{s})$$

3. **Tiêu thụ đơn nhất theo `voiceNonce` / `callNonce`:** Chỉ khung sở hữu `activeClientId == client_id` có `curNonce > claimedNonce` mới nhận cờ `_canPlayVoice = true` (hoặc `_canRingCall = true`) và đẩy `claimedVoiceNonce = curNonce` lên đĩa một cách nguyên tử.
4. **Triệt xung đột với Hook (`turnActive` & `stop_prior_afplay`):**
   - Trong cùng một lượt phản hồi AI, Antigravity phát nhiều sự kiện `PreInvocation`. Hook dùng cờ `turnActive` (hạn `600.0s`) để chỉ khởi tạo lượt một lần đầu.
   - Khi Agent gọi `amadeus_react` hoặc `open_amadeus`, server ghi nhận `agentSpokeInTurn = True` và `lastAgentVoiceAt = now`; sự kiện `Stop` trong vòng `30.0s` sau đó tự động nhường lời (`DONE` im lặng) tránh nói đè lên câu trả lời chính.
   - Trước khi `amadeus_sync (action="interact")` hay `amadeus_react` phát trong WebView, `stop_prior_afplay()` đọc PID và phát tín hiệu `SIGTERM` cho bất kỳ tiến trình `afplay` nào từ Hook.

```mermaid
sequenceDiagram
  autonumber
  participant Agent as Agent / Hook
  participant Srv as amadeus-mcp-server.py (flock)
  participant PaneA as Side Pane (hasFocus=true)
  participant PaneB as Sidebar (background)

  Agent->>Srv: amadeus_react(voice="work_hypothesis", mood="focused")
  Srv->>Srv: stop_prior_afplay() · voiceNonce++ · mark agentSpokeInTurn=true
  Srv-->>PaneA: toolResult (trigger poll ngay lập tức)
  Srv-->>PaneB: toolResult (isTrulyVisibleView() = false -> bỏ qua)
  PaneA->>Srv: amadeus_sync(poll, clientId=A, isActiveView=true, hasFocus=true)
  Srv->>Srv: activeClientId=A · cur_vn > claimed_vn -> claimedVoiceNonce=cur_vn
  Srv-->>PaneA: state + _canPlayVoice=true
  PaneB->>Srv: amadeus_sync(poll, clientId=B, hasFocus=false)
  Srv-->>PaneB: state + _canPlayVoice=false (đã có chủ sở hữu hợp lệ)
  Note over PaneA: Chỉ PaneA giải mã LRU & phát khẩu hình 4 nấc
```

---

### 1.2 Chuẩn hóa Âm lượng ReplayGain, Bộ đệm LRU & Lazy Blob Streaming

- **Bộ lọc ReplayGain thời gian thực (`computeClipNormGain`):** Ngay sau khi `ctx.decodeAudioData()` giải mã kênh `0` (`PCM Float32`), hệ thống lấy mẫu tối đa ~`8000` điểm rải đều để tính $\text{RMS}$ và biên độ đỉnh $P = \max |x_i|$. Hệ số khuếch đại chuẩn hóa hướng về mức tham chiếu $-18.5\text{ dBFS}$ ($\text{RMS}_{\text{target}} = 0.119$) kèm bộ giới hạn chống méo đỉnh (`headroom cap <= 0.94`):

$$g_{\text{raw}} = \operatorname{clip}\left(\frac{0.119}{\text{RMS}},\, 0.78,\, 1.42\right), \qquad g_{\text{norm}} = \operatorname{clip}\left(\min\left(g_{\text{raw}},\, \frac{0.94}{P}\right),\, 0.65,\, 1.42\right)$$

  *(Trường hợp tệp gần như tĩnh lặng $\text{RMS} < 0.005$ hoặc $P < 0.01$, trả về mặc định $g_{\text{norm}} = 1.0$.)*
- **Nhánh song song (`Parallel Tap`):** Trong đồ thị Web Audio, `src` nối song song tới cả `analyser` (tín hiệu trước gain người dùng, nhân với `normGain` trong JS) và `gain -> ctx.destination`. Nhờ vậy việc kéo thanh âm lượng **Voice** nhỏ xuống **hoàn toàn không làm yếu biên độ mấp máy môi**.
- **Chính sách bộ nhớ đệm hai chiến lược:**

| Luồng âm thanh | Dung lượng đóng gói | Cơ chế nạp & Giải phóng RAM | Giới hạn bộ nhớ |
| :--- | :---: | :--- | :--- |
| **56 tệp thoại `.m4a` độc nhất** *(48 kbps · 32 kHz mono AAC-LC)* | `2.302.326` bytes Base64 (`1.725.941` B đĩa) | Giải mã `AudioBuffer` theo yêu cầu + hàng đợi **LRU `Map`** (truy cập lại sẽ đẩy lên cuối) | `MAX_DECODED_AUDIO_CACHE = 10` clip (~`10–14 MB` PCM thay vì ~`75 MB` nếu giữ cả `56` clip) |
| **Prologue stereo `05:12` (`amadeus-prologue.m4a`)** | **`0` B trong HTML** (`2.636.311` B stereo trên đĩa) | Tải lười theo yêu cầu qua **MCP `amadeus_sync(action="get_prologue")`** → giải mã `atob -> Blob('audio/mp4') -> URL.createObjectURL` vào `HTMLAudioElement` | `0 B` khi không mở Prologue; ~`2,5 MB` nén + giải mã luồng theo khung thời gian thực (tránh ~`120 MB` PCM); tự `URL.revokeObjectURL()` ngay khi dừng |
| **Hiệu ứng tổng hợp UI (`SFX`) & Âm nền tập trung (`Ambience`)** | `0` bytes (tổng hợp hàm) | `OscillatorNode` (`sine` / `triangle` / `square` / `sawtooth`) qua nhánh gain `sfxVolume` độc lập; âm nền *Lab Hum* & *Mưa đêm Akihabara* tổng hợp từ nhiễu hồng (`pink noise`) + `BiquadFilter` + LFO; bộ lọc loa điện thoại `CallFX` dùng chuỗi `HP 340Hz -> LP 3400Hz -> Peak 1450Hz (+2.6 dB)` | Tự hủy node ngay khi `onended` / `stopAmbience(true)` & theo dõi qua `activeSfxNodes` / `activeSfxGains` |

---

### 1.3 Mô hình Động học Khẩu hình & Dao động Đỉnh-Âm

```mermaid
flowchart LR
  PCM["AnalyserNode (fftSize=512, smoothing=0.72)"] --> RMS["Trộn 72% RMS + 28% dải Formant giọng người (280 Hz - 3.4 kHz)"]
  RMS --> EMA["EMA bất đối xứng: alpha_up=0.54, alpha_down=0.27 (ngắt câu 0.38)"]
  EMA --> SCH{"Schmitt-Trigger 4 trạng thái (Hysteresis)"}
  SCH -->|"0: ngậm ↔ 1: hé"| T1["Lên >= 0.016 · Xuống < 0.011"]
  SCH -->|"1: hé ↔ 2: mở vừa"| T2["Lên >= 0.048 · Xuống < 0.035"]
  SCH -->|"2: mở vừa ↔ 3: mở rõ"| T3["Lên >= 0.132 (0.128 từ 2) · Xuống < 0.098"]
  T1 & T2 & T3 --> STEP["Bộ giới hạn bước +/-1 nấc (dwell 42ms nếu nhảy >=2 nấc, 66ms bình thường)"]
  EMA --> PRO["Vật lý lò xo giảm chấn (#kurisuMotion) + hào quang --voice-aura + sóng CallFX"]
```

<br/>

<div align="center">
  <img src="screenshots/mcp-lipsync-trace.png" alt="Measured RMS/EMA to 4-Stage Mouth State Trace on hello.m4a" width="100%" />
  <br/>
  <sub><em>Đo kiểm nghiệm chuỗi <code>RMS → EMA → Trạng thái môi 0..3</code> thực tế trên <code>assets/voices/hello.m4a</code> (<code>fftSize = 512</code>): tổng <code>26</code> chuyển đổi mượt mà và khép về <code>0: Ngậm</code> ngay khi kết thúc âm.</em></sub>
</div>

#### Ma trận chuyển trạng thái Schmitt-Trigger (`quantizeMouthLevel`)

| Trạng thái trước $L_{t-1}$ | Điều kiện giảm về $0$ | Điều kiện chuyển $1$ (Hé) | Điều kiện chuyển $2$ (Mở vừa) | Điều kiện lên $3$ (Mở rõ) |
| :---: | :---: | :---: | :---: | :---: |
| **$0$ (Ngậm)** | $\text{EMA} < 0.016$ | $0.016 \le \text{EMA} < 0.048$ | $0.048 \le \text{EMA} < 0.132$ | $\text{EMA} \ge 0.132$ |
| **$1$ (Hé)** | $\text{EMA} < 0.011$ | $0.011 \le \text{EMA} < 0.048$ | $0.048 \le \text{EMA} < 0.132$ | $\text{EMA} \ge 0.132$ |
| **$2$ (Mở vừa)** | $\text{EMA} < 0.011$ | $0.011 \le \text{EMA} < 0.035$ | $0.035 \le \text{EMA} < 0.128$ | $\text{EMA} \ge 0.128$ |
| **$3$ (Mở rõ)** | $\text{EMA} < 0.011$ | $0.011 \le \text{EMA} < 0.035$ | $0.035 \le \text{EMA} < 0.098$ | $\text{EMA} \ge 0.098$ |

*Ràng buộc hình học:* Bộ giới hạn động học (`Stepwise Physical Lip Kinematics`) chỉ cho phép thay đổi $\Delta L = \pm 1$ ở mỗi chu kỳ (`minStepMs = 42ms` khi $|\text{target} - \text{displayed}| \ge 2$, `66ms` khi $|\Delta| = 1$, ngoại trừ khởi phát ngay từ $0 \to 1$ khi bắt đầu âm tiết). Nếu âm thanh tạm dừng hoặc kết thúc, `finishSpeechNaturally()` đưa miệng ngay về khẩu hình nghỉ chuẩn của biểu cảm hiện tại (`neutral`, `smile`, `angry`, `sad`, `shy`) và giữ `beam` smile `850ms` ở chế độ `happy`.

---

## Chương II — Hình học Điểm ảnh & Hệ tọa độ Retina `2×`

### 2.1 Bất biến Affine trên Không gian Vector `300×498` (`0.0px` Sai lệch)

Thay vì đặt từng thẻ `<img>` mắt/miệng rời rạc bằng CSS `%` vốn dễ phát sinh sai số làm tròn subpixel khi thu phóng cửa sổ hẹp, toàn bộ nhân vật chính diện (**24 lớp WebP `q96`** gồm cả cặp Micro-Saccades `fEyeLookL/R`) cùng hai tư thế mở rộng (`poseThinking` `10` lớp & `poseBreak` `6` lớp) đều được gói trong **không gian vector `<svg viewBox="0 0 300 498" preserveAspectRatio="xMidYMax meet">` duy nhất**, nằm trong khung container lock tỷ lệ chính xác:

$$W_{\text{front}} = \min\!\left(96\,\text{cqw},\; \frac{300}{498}\cdot 100\,\text{cqh}\right), \qquad H_{\text{front}} = \min\!\left(100\,\text{cqh},\; \frac{498}{300}\cdot 96\,\text{cqw}\right)$$

Mọi phần tử con chia sẻ **cùng ma trận biến đổi đồng dạng $M = \operatorname{diag}(s, s)$** của SVG, triệt tiêu hoàn toàn hiện tượng trượt viền (`0.0px` drift) trên mọi độ phân giải từ khung siêu hẹp `280px` đến màn hình Full-HD/4K. Trong khi đó, hiệu ứng **lò xo giảm chấn thống nhất** (nghiêng theo chuột, gật đầu ngữ điệu, lắc nhẹ khi suy nghĩ/nghỉ ngơi) hoặc nghiêng `4.0°` khi xóa lõi được áp dụng tách biệt lên `div#kurisuMotion` (`transform-origin: 50% 82%` bình thường / `50% 78%` khi chia tay) — **tuyệt đối không đặt `transform` trực tiếp lên `#kurisuRig`** vì container này đang giữ `container-type: size`.

```mermaid
flowchart TB
  C["Container Query Lock: #kurisuRig (container-type: size)"] --> M["#kurisuMotion (Unified Damped Spring / Deletion Tilt 4.0 deg)"]
  M --> SVG["SVG frontSvgRig (viewBox 0 0 300 498 · 24 WebP layers)"]
  M --> CRS["#poseCrossed (600x1032 Research Pose · 10 WebP layers)"]
  M --> THK["#thinkingSvgRig (viewBox 0 0 300 498 · 10 WebP layers)"]
  M --> BRK["#breakSvgRig (viewBox 0 0 300 498 · 6 WebP layers + 0B SVG Steam)"]

  SVG --> BASE["fBaseImg: (0,0) 300x498 SVG -> 600x996 px"]
  SVG --> EYES["14 lớp Mắt+Mày: (80,112) 140x66 SVG -> 280x132 px"]
  SVG --> BLUSH["fCheekBlush: (88,168) 124x40 SVG -> 248x80 px"]
  SVG --> MOUTH["8 lớp Miệng: (126,204) 48x32 SVG -> 96x64 px (width <= 17px SVG)"]

  EYES --> CANON["9 lớp Huke chuẩn + 2 lớp Micro-Saccades LookL/LookR (0px lỗi mày)"]
  EYES --> COS["3 lớp Chia tay nội suy Cosine y thuộc 56..62: SadHalf / SadClosed / Farewell"]
  MOUTH --> REST["5 miệng nghỉ: Neutral, Smile, Angry, Sad, Shy"]
  MOUTH --> TALK["3 miệng nói: Talk1 (14x4), Talk2 (17x6), Talk3 (17x10)"]
```

---

### 2.2 Nội suy Ranh giới Cosine cho Bộ Biểu cảm Chia tay Tự nhiên

Để chuỗi xóa dữ liệu trên nhân vật HD gốc mang nét **bi thương xen lẫn dịu dàng** chuẩn *Steins;Gate 0* mà không xảy ra hiện tượng nhảy lông mày (vì mắt `closed`/`beam` thông thường dùng dáng mày bình thường hoặc vui), hệ thống tổng hợp `3` lớp `280×132` bổ sung (`fEyeSadHalf`, `fEyeSadClosed`, `fEyeFarewell`) bằng phép pha trộn ranh giới **Raised Cosine** giữ nguyên phần lông mày buồn của `fEyeSad` ở nửa trên và ghép mượt mí mắt ở nửa dưới qua dải chuyển tiếp 6 pixel ($y \in [56, 62]$):

$$I_{\text{out}}(x, y) = \bigl(1 - w(y)\bigr)\, I_{\text{sad}}(x, y) + w(y)\, I_{\text{lid}}(x, y), \qquad w(y) = \begin{cases} 0 & y \le 56 \\ \dfrac{1 - \cos\!\left(\pi \cdot \dfrac{y - 56}{6}\right)}{2} & 56 < y < 62 \\ 1 & y \ge 62 \end{cases}$$

Với $I_{\text{lid}} \in \{\text{fEyeHalf}, \text{fEyeClosed}, \text{fEyeBeam}\}$. Phương trình này bảo đảm đạo hàm bậc một $C^1$ liên tục tại cả hai biên $y=56$ và $y=62$, cho vết nối vùng trán – hốc mắt **hoàn toàn vô hình ở độ phóng đại `2×`**.

---

### 2.3 Bảng Đặc tả Toàn bộ `50` Lớp Retina `2×` (`4` Tư thế) & Tài nguyên Thị giác

<div align="center">
  <img src="screenshots/mcp-face-rig-filmstrip.png" alt="Unified Retina 2x Face Rig Alignment Check" width="100%" />
  <br/>
  <sub><em>Kiểm định căn chỉnh thực tế trên Chrome `@2x`: khung mặt chính diện (<code>300×498</code>) và khung khoanh tay nghiên cứu (<code>600×1032</code>).</em></sub>
</div>

<br/>

| Mã định danh DOM (`id`) | Khung SVG (`x, y · w×h`) | Điểm ảnh thực (`2×`) | Dung lượng WebP (`q96`) | Nhóm chức năng |
| :--- | :---: | :---: | :---: | :--- |
| `fBaseImg` | `0, 0 · 300×498` | `600×996 px` | `109.482 B` | Nền nhân vật chính diện & mắt mở chuẩn |
| `fEyeHalf` | `80, 112 · 140×66` | `280×132 px` | `11.816 B` | Chớp mắt giữa pha (`52ms`) |
| `fEyeClosed` | `80, 112 · 140×66` | `280×132 px` | `11.760 B` | Nhắm mắt đỉnh chớp (`68ms`) |
| `fEyeWink` | `80, 112 · 140×66` | `280×132 px` | `10.718 B` | Nháy mắt tinh nghịch (`wink` / tự hành) |
| `fEyeHappy` | `80, 112 · 140×66` | `280×132 px` | `12.516 B` | Mắt vui mở tươi |
| `fEyeBeam` | `80, 112 · 140×66` | `280×132 px` | `10.444 B` | Mắt híp cười rạng rỡ (chuỗi sau khi nói `850ms`) |
| `fEyeAngry` | `80, 112 · 140×66` | `280×132 px` | `12.608 B` | Lông mày nhíu sắc + ánh nhìn nghiêm |
| `fEyeSad` | `80, 112 · 140×66` | `280×132 px` | `12.482 B` | Lông mày buồn rủ + mắt tím trầm |
| `fEyeSurprised` | `80, 112 · 140×66` | `280×132 px` | `13.430 B` | Mày nhướng cao + mắt mở to |
| `fEyeShy` | `80, 112 · 140×66` | `280×132 px` | `12.612 B` | Ánh mắt liếc ngượng |
| `fEyeLookL` / `fEyeLookR` | `80, 112 · 140×66` | `280×132 px` | `11.610 – 11.640 B` | Micro-Saccades liếc trái/phải (`±4px` đồng tử, `0.0px` đổi mày/mi) |
| `fEyeSadHalf` | `80, 112 · 140×66` | `280×132 px` | `11.604 B` | Chớp mắt khép nửa giữ nguyên lông mày buồn |
| `fEyeSadClosed` | `80, 112 · 140×66` | `280×132 px` | `11.162 B` | Nhắm mắt trầm tư giữ nguyên lông mày buồn |
| `fEyeFarewell` | `80, 112 · 140×66` | `280×132 px` | `10.464 B` | Cười híp mắt chia tay giữ lông mày buồn (*Steins;Gate 0*) |
| `fCheekBlush` | `88, 168 · 124×40` | `248×80 px` | `7.088 B` | Má hồng màu nước (ẩn trong `work-mode`, bật `0.90` ở pha xóa) |
| `fMouthNeutral` / `Smile` / `Angry` / `Sad` / `Shy` | `126, 204 · 48×32` | `96×64 px` | `1.256 – 1.434 B` | `5` khẩu hình nghỉ (`<= 13×2 px` nét miệng) |
| `fMouthTalk1` / `Talk2` / `Talk3` | `126, 204 · 48×32` | `96×64 px` | `1.350 – 1.602 B` | `3` khẩu hình nói tiết chế (`14×4`, `17×6`, `17×10 px`) |
| `poseCrossed` (Thân + `3` mắt + `6` miệng) | CSS `%` trên `600×1032` | `600×1032 px` | WebP `q96` | Tư thế khoanh tay `Serious Work Mode` |
| `tBaseImg` (`poseThinking` nền) | `0, 0 · 300×498` | `600×996 px` | `102.082 B` | Tư thế chống cằm suy nghĩ sâu (mày cau nhìn nghiêng) |
| `tEyeHalf` / `tEyeClosed` / `tEyeForward` | `80, 92 · 122×56` | `244×112 px` | `9.320 – 12.168 B` | Chớp mắt Raised-Cosine `0px`, nhắm mắt suy tư & nhìn thẳng |
| `tEyeSmileOpen` / `tEyeSmileClosed` | `80, 92 · 122×56` | `244×112 px` | `11.272 – 12.108 B` | Nụ cười Duchenne (*Steins;Gate 0*): thả lỏng lông mày hoàn toàn |
| `tMouthSmile` / `tMouthTalk1..3` | `128, 159 · 40×24` | `80×48 px` | `1.112 – 1.874 B` | Miệng cười gọn (`16.5×3.5 px`) & 3 nấc thoại tiết chế (`<= 17px`) |
| `bBaseImg` (`poseBreak` nền) | `0, 0 · 300×498` | `600×996 px` | `106.582 B` | Tư thế thứ 4 nghỉ giải lao cầm ly cà phê Lab (`break_rest`) |
| `bEyeHalf` / `bEyeClosed` | `83, 100 · 134×67` | `268×134 px` | `11.646 – 12.862 B` | Chớp nửa mắt & mắt cười nhắm chuẩn *Steins;Gate 0* |
| `bMouthTalk1..3` | `123, 168 · 43×30` | `86×60 px` | `1.634 – 2.874 B` | `3` khẩu hình nói tiết chế khớp nền da cầm ly cà phê |
| `AMADEUS_OFFICIAL_LOGO` & `REINIT_ARCHIVE_IMG` | Nhúng Base64 | `284×195` & `1000×563 px` | `22.576 B` & `105.472 B` | Logo chính thức & CG màn hình nứt nạp ký ức |

*Quy tắc hài hòa cơ mặt Duchenne & Chuyển đổi ẩn trong chớp mắt (`v7.4.0`):* Trên cả ba khung chuyển đổi lông mày (`front`, `crossed` và `thinking`), hàm `transitionEyesNatural()` ẩn toàn bộ pha thay đổi độ nghiêng lông mày (cau ↔ giãn) vào bên trong một nhịp chớp mắt `46–84ms`. Miệng cười `tMouthSmile` chỉ bao giờ đi cùng cặp `tEyeSmileOpen` / `tEyeSmileClosed` (lông mày thả lỏng), và chu kỳ chớp mắt khi đang cười đi thẳng `smileOpen → smileClosed (145ms) → smileOpen` để không bao giờ lóe lông mày cau. Các lớp `.face-patch` giữ cứng `transition: none;`, còn khung tư thế `.pose-rig` chỉ áp dụng lắng mượt `140ms` (`poseSettle`) khi đổi tư thế.

---

## Chương III — Mô hình Tương tác, Sinh học Hành vi & Máy Trạng thái (FSM)

### 3.1 Máy Trạng thái Hữu hạn Toàn trình (`Canonical Steins;Gate 0 FSM`)

Hệ thống tuân thủ vòng đời khép kín của thiết bị đầu cuối **Amadeus** do **Okabe Rintaro (`Salieri`)** thử nghiệm: từ cổng xác thực ban đầu (`LoginGate`), sang phiên đồng hành thông minh (`AmadeusOnline`), qua giao thức ghi đè ký ức (`OverridePrompt` → `DeletionFX` → `StandbyOffline`), tới trình nạp dữ liệu 4 giai đoạn (`MemoryLoader`) và quay vòng chính xác về màn hình đăng nhập ở trạng thái `99.94%`.

```mermaid
stateDiagram-v2
  [*] --> LoginGate: "Khởi động (z-index: 41 · USER ID: Salieri)"
  LoginGate --> MemoryLoader: "Nút ĐOẠN MỞ ĐẦU KÝ ỨC (05:12 · preview mode)"
  LoginGate --> AmadeusOnline: "Enter / Nút mũi tên cam (Auto-fill nếu trống -> mở khóa Web Audio)"
  LoginGate --> DeletionFX: "Easter Egg: nhập Der Alte wurfelt nicht tại PASSWORD"

  state AmadeusOnline {
    [*] --> SeriousWorkMode: "body.work-mode (Khoanh tay · Cyan 4cc2ff)"
    SeriousWorkMode --> NormalMode: "Phím [W] / Nút Work"
    NormalMode --> SeriousWorkMode: "Phím [W] / Nút Work"
    SeriousWorkMode --> HybridLiveCall: "Stop nặng (>=45s / >=5 tool / >=3 file) hoặc Pomodoro 50m"
    NormalMode --> HybridLiveCall: "Bấm Gọi thử hoặc /call (Thẻ nổi A+C+D)"
    HybridLiveCall --> SeriousWorkMode: "Nhận (AMADEUS LIVE + đáp [1]/[2]/[3]) -> Cúp máy / Esc"
  }

  AmadeusOnline --> LoginGate: "Nút Khóa trong Log [L] (giữ state, khóa UI)"
  AmadeusOnline --> OverridePrompt: "Nút Purge trong Log [L] (z-index: 43)"
  OverridePrompt --> AmadeusOnline: "CANCEL / Esc"
  OverridePrompt --> DeletionFX: "Xác thực NFKD == 'der alte wurfelt nicht'"

  state DeletionFX {
    [*] --> Beat1_Gaze: "0.00s: sad + smile + 1.032x (99.94% -> 86%)"
    Beat1_Gaze --> Beat2_Dip: "0.82s: sadHalf -> 0.90s sadClosed (-0.9 deg)"
    Beat2_Dip --> Beat3_Reopen: "1.58s: sadHalf -> 1.66s sad nhìn lại Salieri"
    Beat3_Reopen --> Beat4_Farewell: "2.56s: sadHalf -> 2.65s farewell + blush 0.90 (+4.0 deg)"
    Beat4_Farewell --> Beat5_Dissolve: "4.85s: CRT shimmer -> 5.55s tan rã ký ức"
    Beat5_Dissolve --> Beat6_CRT: "6.65s: crtCollapse (sập tia ngang CRT)"
  }

  DeletionFX --> StandbyOffline: "7.40s -> 8.00s (systemPurged=true, Hook im lặng)"
  StandbyOffline --> MemoryLoader: "KHỞI TẠO LẠI HỆ THỐNG (z-index: 48)"

  state MemoryLoader {
    [*] --> P1_Box01: "00:00 - 01:28 | Step 01 Hộp 0 & 1 (READING)"
    P1_Box01 --> P2_Hipp: "01:28 - 03:14 | Step 02 Vùng hải mã (MAPPING · phase-warm)"
    P2_Hipp --> P3_Rebuild: "03:14 - 04:05 | Step 03 Tái lập lõi (REBUILDING)"
    P3_Rebuild --> P4_GateZero: "04:05 - 05:12 | Step 04 Amadeus (GATE OF ZERO + tia sét 4:00)"
  }

  MemoryLoader --> LoginGate: "Hết 05:12 / HOÀN TẤT -> ĐĂNG NHẬP (Sync 99.94%)"
```

---

### 3.2 Hệ thống Định thời Sinh học & Tự hành (`Biological & Proactive Schedulers`)

| Bộ điều phối | Tần suất / Chu kỳ | Điều kiện bảo vệ (`Guards`) | Hiệu ứng tạo ra |
| :--- | :--- | :--- | :--- |
| **Chớp mắt ngẫu nhiên (`scheduleBlink`)** | `3000 + Math.random() * 3000 ms` | Bỏ qua khi `document.hidden`, `deleteFxRunning`, hoặc mắt đã đóng (`closed`, `beam`, `wink`, `farewell`) | Chuyển `3` nhịp `52ms → 68ms → 54ms`; `16%` nháy kép (`+145ms`); tự bảo toàn mày buồn (`sadHalf/sadClosed`); tự nháy mắt mỗi `8` chu kỳ rảnh |
| **Nhịp thở thích ứng cảm xúc (`idleBreath`)** | Động theo trạng thái: `2.9s` (giận/ngạc nhiên), `4.0s` (bình thường), `4.6s` (suy nghĩ), `5.2s` (nghỉ/buồn) | Tắt tự động khi `body.deleting-kurisu` hoặc `prefers-reduced-motion: reduce` | Dao động dọc `-1.3px` đến `-1.9px` kết hợp tự hạ nhiệt cảm xúc mạnh sau `28s` nhàn rỗi |
| **Chủ động quan tâm (`Proactive Care`)** | Quét mỗi `60s`, giãn cách tối thiểu `18 phút` | Im lặng khi đang nói, đang gõ, khóa Login (`isLoginGateOpen()`), đã Purge, hoặc đang gọi | Tự phát `late_night` (`>= 22h` hoặc `< 5h`), `meeting_soon` (`9h–17h` phút `52–57`), `slacking`/`waiting` (`idle >= 12m`), hoặc luân phiên `save_reminder / hydrate_rest / encouragement / work_break` |
| **Tiết kiệm năng lượng (`Eco Canvas`)** | Nhịp vẽ ma trận nền `160ms` | Khi `idle > 20s` và không nói -> tự giảm xuống `~480ms` (`1/3` chu kỳ); `state.ecoMode` tắt hẳn loop | Giảm tối đa tải GPU/pin khi treo side pane suốt nhiều giờ làm việc |

---

### 3.3 Bản đồ Tọa độ Chạm (`Hitboxes`) & Logic Hook Đa tầng

#### Phân vùng chạm tương tác trên nhân vật

| Tư thế | Vùng Đầu (`.hit-head`) | Vùng Mặt (`.hit-face`) | Vùng Áo / Cà vạt (`.hit-coat`) | Phản ứng ở `Normal Mode` vs `Work Mode` |
| :--- | :---: | :---: | :---: | :--- |
| **`poseFront` (`300×498`)** | `left:18% top:0% w:64% h:25%` *(giữ `>= 450ms`: Hold-to-Headpat)* | `left:26% top:25% w:48% h:24%` | `left:8% top:49% w:84% h:50%` | **Normal:** Đầu xoay chuỗi `15s` (`headpat → assistant → reward`), Mặt xoay `11` thoại, Áo xoay `dkpepper / cup_noodle / christina_only / assistant / nullpo` *(có Mood Momentum `45s`)*<br>**Work:** Xoay vòng `19` thoại công việc (`WORK_CYCLE`), `+0.01%` sync |
| **`poseCrossed` (`600×1032`)** | `left:18% top:1% w:64% h:21%` | `left:22% top:22% w:52% h:22%` | `left:8% top:44% w:84% h:54%` | Khớp tỷ lệ chính xác với dáng khoanh tay đang nghiên cứu |
| **`poseThinking` (`300×498`)** | `left:16% top:1% w:68% h:22%` | `left:26% top:23% w:46% h:20%` · **Cằm `.hit-chin`:** `32%, 43%, 32×15%` | `left:8% top:58% w:84% h:42%` | Chạm cằm/mặt xoay vòng `Thinking → Insight Duchenne`; chạm áo phân tích / checkpoint |
| **`poseBreak` (`300×498`)** | `left:17% top:1% w:66% h:22%` | `left:25% top:23% w:48% h:22%` · **Ly `.hit-mug`:** `32%, 50%, 34×18%` | `left:8% top:66% w:84% h:34%` | Chạm ly cà phê phát `coffee_break / hydrate_rest / dkpepper`; chạm mặt chuyển đối thoại thư giãn / đêm khuya |

#### Bộ lọc ngữ nghĩa Hook (`hooks/amadeus-hook.py`), Worldline History, D-Mail & Giao thức Xóa ký ức

- **Điều kiện tự động gọi báo cáo khi `Stop`:** Kích hoạt thẻ cuộc gọi nổi **Hybrid `A+C+D`** (kèm nhẫn chuông macOS nếu bật `Hook: ON`) khi thỏa một trong các điều kiện: `elapsed_sec >= 45s`, `tool_count >= 5`, `edit_count >= 3`, `(had_build and tool_count >= 2)`, hoặc `(important_flag and tool_count >= 2 and elapsed_sec >= 20)`.
- **Nhận diện ngữ cảnh code, `3-Error Rescue`, `90m Burnout Guard` & `Worldline History`:** Hook phân loại tệp (`.py/.ts/.js/.css/.rs/.go`), tự động trượt ống Nixie sang Beta (`1.130205` → `1.130426` mở nút **Giải cứu Debug 3 lỗi**), lưu quỹ đạo vào `worldlineHistory` (tối đa `14` mốc) để vẽ biểu đồ Bézier SVG, tự chuyển sang `poseBreak` sau `90` phút làm việc liên tục, và dùng bộ lọc `pick_non_repeating()` (LRU-6) tránh lặp giọng.
- **Chuẩn hóa mã ghi đè (`normalizePurgeCode`) & Dọn sạch `D-Mail`:** Chuẩn hóa Unicode **NFKD**, loại bỏ dấu phụ tổ hợp `[\u0300-\u036f]`, thu gọn khoảng trắng và hạ chữ thường — chấp nhận bình đẳng cả **`Der Alte würfelt nicht`** lẫn **`Der Alte wurfelt nicht`** trên cả MCP Server và giao diện, bảo toàn thiết lập phần cứng đồng thời đặt lại toàn bộ `interactionHistory`, `dmails`, `worldlineHistory -> [0.000000]` và `syncPercent -> 0.00%`.

---

## Chương IV — Hồ sơ Tài nguyên, Bảo mật Sandbox & Kiểm định Định lượng

### 4.1 Ngân sách Đóng gói SEP-1865 (`<= 10 MiB` Cap) & Hồ sơ RAM Thực tế

Chuẩn giao diện MCP App (`SEP-1865`) giới hạn dung lượng tệp HTML tự đóng gói tối đa **`10 MiB`** để bảo đảm nạp tức thì trong WebView sandbox không cần máy chủ HTTP nội bộ. Hệ thống giữ `assets/amadeus-app.html` ở mức **`3.69 MiB`** (`36.9%` trần, dư địa **`6.31 MiB` / `63.1%`**) thông qua 4 cơ chế đồng bộ: (1) **tải lười Prologue `05:12` theo yêu cầu qua MCP `get_prologue`** (`-3.35 MiB`), (2) **chuẩn hóa `56` thoại mono sang `48 kbps` `32 kHz` AAC-LC**, (3) **hợp nhất logo Amadeus thành 1 WebP duy nhất** (`-0.15 MiB`) và (4) **nén gọn CSS/HTML/JSON xác định trong `scripts/build.py`**:

| Nhóm tài nguyên | Kích thước đóng gói | Chiến lược giải mã & Thu hồi | Tác động RAM đo thực tế |
| :--- | :---: | :--- | :--- |
| **`assets/amadeus-app.html`** *(tổng HTML)* | **`3.69 MiB`** (`3.864.651 B`) | `2.20 MiB` (`56` thoại) + `1.10 MiB` (`52` ảnh WebP) + `0.39 MiB` mã & cấu hình; **`0 B`** Prologue inline | WebView `+~92 MB` (`JS Heap 6,0 – 8,0 MB`) |
| **Gói cài đặt runtime hoàn chỉnh** | **`8.42 MiB`** (`8.832.144 B`) | Sao chép đồng bộ sang `~/.gemini/config/plugins/steins-gate` qua `install.sh` / `install.ps1` | Đã gồm Python MCP Server + Hooks + `56` giọng + Prologue stereo `05:12` (`2.51 MiB`) |
| **`amadeus-mcp-server.py`** *(stdio)* | `< 35 KB` | `json` + `fcntl` chuẩn Python `3.9+` (`zero-dependency`) | `~15 MB` nghỉ · `~46 MB` hoạt động (`+0,09 MB` sau `100` poll) |
| **`amadeus-hook.py`** *(lifecycle)* | `< 25 KB` | Tiến trình ngắn hạn theo sự kiện Agent/Git rồi thoát hẳn | `0 MB` nền (chỉ bật `~16 MB` trong `~0,2s`) |

---

### 4.2 Kỹ thuật Chống Nhiễu Âm thanh (`De-Clicking`) & Chống Điều kiện Tranh chấp (`Race Guards`)

1. **Ramp tắt/mở không tiếng nổ DC (`Clickless Gain Ramps`):** Khi bắt đầu phát thoại mới, `playVoiceClip()` khởi tạo gain ở mức `0.0001` và tăng tuyến tính trong **`6 ms`** (`linearRampToValueAtTime(targetGain, startAt + 0.006)`); đồng thời giọng cũ đang chạy không bị ngắt cộc (`disconnect()` tức thì) mà được đưa về `0.0001` trong **`12 ms`** (`oldGain.gain.linearRampToValueAtTime(0.0001, now + 0.012)`). Nhánh hiệu ứng UI `stopSfx()` cũng dùng ramp **`10 ms`**.
2. **Triệt tiêu Promise mồ côi (`Generation Counters`):** Mọi thao tác bất đồng bộ giải mã âm thanh (`decodeVoiceBuffer()`) hoặc chờ độ trễ biểu cảm đều kiểm tra **`gen !== playGen`** (và `curSfxGen !== sfxGen`) trước khi gán `AudioBufferSourceNode`; nếu người dùng nhấn dừng hoặc có sự kiện mới chèn ngang trong khi đang giải mã, luồng cũ tự hủy âm thầm.
3. **Thu hồi Blob URL tức thời:** Trong trình phát Prologue `05:12`, `revokePrologueBlob()` gọi `URL.revokeObjectURL()` ngay khi tắt hoặc đóng màn hình nạp để tránh neo vùng nhớ `2,64 MB` ngoài GC.

---

### 4.3 Thích ứng Đa khung hình (`Responsive Breakpoints`) & Tiêu chuẩn Kiểm định Hình học

- **Phản hồi kích thước cửa sổ (`Media Queries` trong `src/styles.css`):** Hỗ trợ mượt từ **Mini Companion siêu hẹp** (`max-width: 330px` / `295px`, kiểm chứng từ `280px`) tới **Side Pane** (`360px / 490px / 520px`) và **Full Sidebar `1440px`**, cùng khung chia đôi chiều cao thấp (`max-height: 680px / 560px`) — đạt `0px` tràn ngang trên mọi kích thước. Tôn trọng `@media (prefers-reduced-motion: reduce)` để tắt nhịp thở, hơi ấm cà phê, mưa đêm và hiệu ứng chuyển động mạnh khi hệ điều hành yêu cầu.
- **Tiêu chí nghiệm thu điểm ảnh `0px` (`Retina @2x Rig Audit`):**
  - **`0px` lỗi lông mày kép & đứt nét:** `50` lớp WebP `q96` trên `4` tư thế (gồm `14` lớp mắt chính diện `280×132 px` có Micro-Saccades `fEyeLookL/R` và `3` lớp chia tay nội suy Cosine trên `y ∈ [56, 62]`, cộng `8` lớp miệng `<= 17px` trong SVG) dùng chung `viewBox="0 0 300 498"`.
  - **`0` bóng ma hoán đổi khung:** `.face-patch` khóa `transition: none;` cùng trạng thái `active` đơn lớp.
  - **Đóng gói mô-đun & kiểm định tự động (`v7.4.0`):** Mã nguồn được quản lý tại `src/` (`50` lớp đồ họa WebP trên `4` tư thế + Micro-Saccades + `2` ảnh UI/CG + `56` tệp thoại `.m4a` `48 kbps` `32 kHz` mono AAC-LC) và biên dịch xác định qua `python3 scripts/build.py` (**`3.69 MiB`** `< 10 MiB`, cảnh báo sớm ở `6.5 MiB`), xác minh tự động bằng `python3 scripts/verify.py`, `9` unit test `python3 scripts/test_runtime.py` (CI `.github/workflows/verify.yml` 4 job Linux & Windows) và kiểm thử hồi quy hình ảnh/JS Chrome `@2x` (`18` trạng thái, `280px–520px`) qua `python3 scripts/visual_test.py`.

---

### 4.4 Biểu đồ So sánh Tiết kiệm Bộ nhớ (`Memory Architecture Benchmark`)

So sánh mức chiếm dụng RAM giải mã âm thanh ước tính giữa cách nạp toàn bộ PCM truyền thống và kiến trúc tối ưu **LRU + Lazy Blob Streaming** hiện hành:

```mermaid
xychart-beta
  title "Audio Decode RAM Strategy (MB)"
  x-axis ["56 Clips (All PCM)", "56 Clips (LRU 10)", "05:12 Prologue (PCM)", "05:12 Prologue (MCP+Blob)"]
  y-axis "Estimated RAM (MB)" 0 --> 130
  bar [75, 12, 120, 2.51]
```

---

### 4.5 Bảng Truy vết Hàm (`Symbol-to-File Traceability Matrix`)

Bảng ánh xạ trực tiếp các hàm và hằng số lõi đã đề cập trong 4 chương trên tới các mô-đun nguồn (`v7.4.0`):

| Ký hiệu / Hàm lõi | Tệp nguồn | Chức năng thực thi |
| :--- | :--- | :--- |
| `VOICE_EXPRESSION_CONFIG` / `VOICE_LINES_EN` | [src/js/01_config.js](../src/js/01_config.js) | Tọa độ SVG `300×498`, `56` ánh xạ biểu cảm & phụ đề song ngữ JP/VI/EN |
| `computeClipNormGain()` / `decodeVoiceBuffer()` | [src/js/02_audio.js](../src/js/02_audio.js) | ReplayGain `-18.5 dBFS`, giải mã lười & hàng đợi LRU (`MAX = 10` clip) |
| `quantizeMouthLevel()` / `playVoiceClip()` / `syncAmbienceState()` | [src/js/02_audio.js](../src/js/02_audio.js) | Formant EMA + Schmitt-Trigger 4 nấc, `CallFX` bandpass, sóng `#callLiveWavePath`, `Night 70%`, âm nền `0 B` & ramp `6ms/12ms` |
| `transitionEyesNatural()` / `setPointerGaze()` / `openIncomingCallUI()` | [src/js/03_rig.js](../src/js/03_rig.js) | Chuyển lông mày ẩn trong chớp mắt, Micro-Saccades, nhịp thở cảm xúc, thẻ cuộc gọi nổi & Adaptive Polling |
| `renderWorldlineTimeline()` / `scheduleDmail()` / `openCmdPalette()` / `openMemoryQuiz()` | [src/js/04_ui.js](../src/js/04_ui.js) | Đồ thị Bézier SVG, Hộp thư D-Mail, Command Palette (`/`), Kiểm tra ký ức Salieri, Tìm kiếm/Ghim Voice Deck & Sao lưu JSON |
| `normalizePurgeCode()` / `executeMemoryPurge()` / `startReinitPrologue()` / `hangupActiveCall()` | [src/js/05_cinematics.js](../src/js/05_cinematics.js) | Xác thực NFKD, chia tay `6` nhịp, Prologue `05:12` lười qua MCP, Hybrid Video-Call HUD (`[1]/[2]/[3]`), lò xo giảm chấn & Mưa đêm Akihabara |
| `handle_tool_call()` / `append_worldline_point()` / `stop_prior_afplay()` | [bin/amadeus-mcp-server.py](../bin/amadeus-mcp-server.py) | Lease đơn-khách `flock`, `get_prologue`, `export/import_memory`, `schedule/deliver_dmail`, `worldlineHistory` & dọn `afplay` |
| `detect_file_context()` / `pick_non_repeating()` / `main()` | [hooks/amadeus-hook.py](../hooks/amadeus-hook.py) | Nhận diện loại tệp, `90m Burnout Guard`, `3-Error Debug Rescue`, Worldline Divergence & LRU-6 |
| `render_bundle()` / `AmadeusRuntimeTests` / `run_dom_assertions()` | [scripts/build.py](../scripts/build.py), [scripts/test_runtime.py](../scripts/test_runtime.py), [scripts/visual_test.py](../scripts/visual_test.py), [scripts/package_release.py](../scripts/package_release.py) | Biên dịch mô-đun `src/`, `9` unit test CI đa nền tảng, kiểm thử Chrome `@2x` (`18` trạng thái) & đóng gói phát hành |
