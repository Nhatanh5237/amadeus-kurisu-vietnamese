"""Zero-dependency Windows heavy-game & GPU VRAM pressure detector for Amadeus Local TTS."""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wt
import os
import subprocess
import sys

# Background launchers, overlays, and non-game tools inside game libraries that must NOT trigger Game Mode
_EXCLUDED_PATH_PARTS = (
    "\\wallpaper_engine\\",
    "\\riot client\\",
    "\\riot vanguard\\",
    "\\steam\\bin\\",
    "\\steamapps\\common\\steamworks",
    "\\steamapps\\common\\lossless scaling\\",
    "\\steamapps\\common\\soundpad\\",
    "\\steamapps\\common\\borderless gaming\\",
    "\\steamapps\\common\\vtube studio\\",
    "\\steamapps\\common\\obs studio\\",
    "\\steamapps\\common\\crosshair",
    "\\epic games\\launcher\\",
    "\\ubisoft game launcher\\upc",
    "\\electronic arts\\ea desktop\\",
    "\\microsoft gameinput\\",
    "\\xboxservice\\",
    "\\windowsapps\\",
)

_EXCLUDED_EXE_EXACT = {
    "steam.exe",
    "steamwebhelper.exe",
    "steamservice.exe",
    "gameoverlayui.exe",
    "wallpaper32.exe",
    "wallpaper64.exe",
    "webwallpaper32.exe",
    "ui32.exe",
    "riotclientservices.exe",
    "riotclientcrashhandler.exe",
    "riotclientux.exe",
    "riotclientuxrender.exe",
    "vgtray.exe",
    "vgc.exe",
    "epicgameslauncher.exe",
    "epicwebhelper.exe",
    "eosoverlayrenderer-win64-shipping.exe",
    "eosoverlayrenderer-win32-shipping.exe",
    "battle.net.exe",
    "agent.exe",
    "eadesktop.exe",
    "eabackgroundservice.exe",
    "upc.exe",
    "ubisoftconnect.exe",
    "goggalaxy.exe",
    "galaxyclient.exe",
    "galaxyclientservice.exe",
    "losslessscaling.exe",
    "soundpad.exe",
    "wand.exe",
    "wandauxiliaryservice.exe",
    "parsecd.exe",
    "launcher.exe",
    "setup.exe",
    "install.exe",
}

_EXCLUDED_EXE_SUBSTRINGS = (
    "crashhandler",
    "crashreporter",
    "cefsubprocess",
    "vcredist",
    "dxsetup",
    "redist",
    "updater",
    "unins000",
    "uninstall",
    "easyanticheat_setup",
    "beservice",
)

# Directories where actual game binaries live (after applying exclusions above)
_GAME_PATH_MARKERS = (
    "\\steamapps\\common\\",
    "\\epic games\\",
    "\\riot games\\",
    "\\xboxgames\\",
    "\\ea games\\",
    "\\origin games\\",
    "\\ubisoft game launcher\\games\\",
    "\\gog galaxy\\games\\",
    "\\hoyoverse\\",
    "\\hoyoplay\\games\\",
    "\\genshin impact\\",
    "\\star rail\\",
    "\\zenlesszonezero\\",
    "\\wuthering waves\\",
)

# Popular heavy 3D games and GPU-intensive apps regardless of install path
_HEAVY_EXE_EXACT = {
    "valorant-win64-shipping.exe",
    "league of legends.exe",
    "cs2.exe",
    "csgo.exe",
    "dota2.exe",
    "gta5.exe",
    "gta5_enhanced.exe",
    "rdr2.exe",
    "cyberpunk2077.exe",
    "eldenring.exe",
    "sekiro.exe",
    "armoredcore6.exe",
    "genshinimpact.exe",
    "starrail.exe",
    "zenlesszonezero.exe",
    "client-win64-shipping.exe",
    "tslgame.exe",
    "r5apex.exe",
    "r5apex_dx12.exe",
    "overwatch.exe",
    "forzahorizon5.exe",
    "forzahorizon4.exe",
    "bg3.exe",
    "bg3_dx11.exe",
    "witcher3.exe",
    "b1-win64-shipping.exe",
    "palworld-win64-shipping.exe",
    "helldivers2.exe",
    "monsterhunterwilds.exe",
    "monsterhunterworld.exe",
    "monsterhunterrise.exe",
    "re4.exe",
    "hogwartslegacy.exe",
    "fc24.exe",
    "fc25.exe",
    "narakabladepoint.exe",
    "marvel-win64-shipping.exe",
    "deltaforceclient-win64-shipping.exe",
    "deadlock.exe",
    "rustclient.exe",
    "escapefromtarkov.exe",
    "cod.exe",
    "destiny2.exe",
    "warframe.x64.exe",
    "ffxiv_dx11.exe",
    "blender.exe",
    "unrealeditor.exe",
    "davinci resolve.exe",
}


def _iter_windows_processes() -> list[tuple[str, str]]:
    """Fast (<2ms) zero-subprocess Win32 process enumeration returning (exe_name, full_path)."""
    if sys.platform != "win32":
        return []
    TH32CS_SNAPPROCESS = 0x00000002
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", wt.DWORD),
            ("cntUsage", wt.DWORD),
            ("th32ProcessID", wt.DWORD),
            ("th32DefaultHeapID", ctypes.c_void_p),
            ("th32ModuleID", wt.DWORD),
            ("cntThreads", wt.DWORD),
            ("th32ParentProcessID", wt.DWORD),
            ("pcPriClassBase", wt.LONG),
            ("dwFlags", wt.DWORD),
            ("szExeFile", wt.WCHAR * 260),
        ]

    results: list[tuple[str, str]] = []
    try:
        k32 = ctypes.windll.kernel32
        snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap == wt.HANDLE(-1).value:
            return []
        try:
            pe = PROCESSENTRY32W()
            pe.dwSize = ctypes.sizeof(pe)
            buf = ctypes.create_unicode_buffer(1024)
            if k32.Process32FirstW(snap, ctypes.byref(pe)):
                while True:
                    exe_name = pe.szExeFile
                    full_path = exe_name
                    h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pe.th32ProcessID)
                    if h:
                        try:
                            sz = wt.DWORD(1024)
                            if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(sz)):
                                full_path = buf.value
                        finally:
                            k32.CloseHandle(h)
                    results.append((exe_name, full_path))
                    if not k32.Process32NextW(snap, ctypes.byref(pe)):
                        break
        finally:
            k32.CloseHandle(snap)
    except Exception:
        return []
    return results


def detect_running_game(extra_names: set[str] | None = None) -> str | None:
    """Return the executable name of a detected running heavy game/3D app, or None."""
    if sys.platform != "win32":
        return None

    custom_raw = os.environ.get("TTS_GAME_PROCESSES", "").strip()
    extra = set(extra_names or set())
    if custom_raw:
        for item in custom_raw.split(","):
            s = item.strip().lower()
            if s:
                extra.add(s)

    for exe_raw, path_raw in _iter_windows_processes():
        exe = exe_raw.strip().lower()
        path = path_raw.strip().lower().replace("/", "\\")
        if not exe:
            continue
        if exe in _EXCLUDED_EXE_EXACT:
            continue
        if any(sub in exe for sub in _EXCLUDED_EXE_SUBSTRINGS):
            continue
        if any(part in path for part in _EXCLUDED_PATH_PARTS):
            continue

        # 1. Exact match on known heavy games / user-configured process names
        if exe in _HEAVY_EXE_EXACT or exe in extra:
            return exe_raw

        # 2. Any Unreal Engine 4/5 shipping game binary
        if exe.endswith("-win64-shipping.exe"):
            return exe_raw

        # 3. Any binary launched from a known game library directory
        if any(marker in path for marker in _GAME_PATH_MARKERS):
            # Ignore small helper/launcher sub-binaries inside game dirs
            if not any(tok in exe for tok in ("launcher", "helper", "service", "overlay", "webview", "report")):
                return exe_raw

    return None


def query_gpu_vram_pressure(timeout: float = 2.0) -> tuple[int, int, int] | None:
    """Query NVIDIA dedicated VRAM (free_mib, total_mib, gpu_util_pct) via nvidia-smi without a console window."""
    kwargs: dict = {
        "capture_output": True,
        "text": True,
        "timeout": timeout,
    }
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
    try:
        res = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=memory.free,memory.total,utilization.gpu",
                "--format=csv,noheader,nounits",
            ],
            **kwargs,
        )
        if res.returncode != 0 or not res.stdout.strip():
            return None
        first_line = res.stdout.strip().splitlines()[0]
        parts = [p.strip() for p in first_line.split(",")]
        if len(parts) < 3:
            return None
        return int(float(parts[0])), int(float(parts[1])), int(float(parts[2]))
    except Exception:
        return None
