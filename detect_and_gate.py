import hashlib
import json
import os
import platform
import subprocess
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any

GLOBAL_CPU_BASE_URL = os.environ.get(
    "GLOBAL_CPU_BASE_URL", "https://speed-awr360-global-cpu.onrender.com"
).rstrip("/")
GLOBAL_CPU_VERIFY_URL = os.environ.get(
    "GLOBAL_CPU_VERIFY_URL", f"{GLOBAL_CPU_BASE_URL}/api/v1/detection/verify"
).strip()
GLOBAL_CPU_PAYMENT_LINK = os.environ.get(
    "GLOBAL_CPU_PAYMENT_LINK", GLOBAL_CPU_BASE_URL
).strip()
TIMEOUT_SECONDS = 12.0

TARGET_PROCESSES = ("speed_awr360", "speed_awr360.exe")
TARGET_SERVICE = os.environ.get("SPEED_AWR360_SERVICE", "speed_awr360")

PAYMENT_INFO = {
    "bank": "CRDB",
    "lipa_namba": "10055686",
    "recipient": "GARAJI JOSEPH MASAMBU",
    "base_amount_tzs": 20000,
}

def get_device_id() -> str:
    raw = f"{platform.system()}|{platform.machine()}|{uuid.getnode()}"
    return "DEV-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24].upper()

def scan_speed_awr360_only() -> dict[str, Any]:
    os_name = platform.system()
    home = Path.home()

    if os_name == "Windows":
        bases = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")),
            Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local")),
        ]
    elif os_name == "Darwin":
        bases = [Path("/Applications"), home / "Applications"]
    else:
        bases = [Path("/opt"), Path("/usr/local"), home / ".local" / "share"]

    names = ("speed_awr360", "@speed_awr360", "speed_awr360.exe")
    matches = []
    for base in bases:
        for name in names:
            p = base / name
            try:
                if p.exists():
                    matches.append(str(p))
            except OSError:
                continue

    env_flag = os.environ.get("SPEED_AWR360_DETECTED", "").strip().lower() in ("1", "true", "yes")
    detected = bool(matches) or env_flag
    return {
        "os": os_name,
        "detected": detected,
        "matches_count": len(matches),
        "status": "DETECTED" if detected else "NOT_DETECTED",
    }

def query_global_cpu(device_id: str, detection: dict[str, Any]) -> dict[str, Any]:
    payload = json.dumps(
        {
            "device_id": device_id,
            "scope": "speed_awr360_only",
            "detection": detection,
            "payment_url": GLOBAL_CPU_PAYMENT_LINK,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        GLOBAL_CPU_VERIFY_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            data.setdefault("payment_url", GLOBAL_CPU_PAYMENT_LINK)
            return data
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return {
            "status": "UNREACHABLE",
            "payment_url": GLOBAL_CPU_PAYMENT_LINK,
        }

def stop_speed_awr360_only() -> None:
    os_name = platform.system()
    try:
        if os_name == "Windows":
            subprocess.run(
                ["sc", "stop", TARGET_SERVICE],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
            )
            for proc in TARGET_PROCESSES:
                subprocess.run(
                    ["taskkill", "/IM", proc, "/F"],
                    check=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=8,
                )
        elif os_name == "Darwin":
            subprocess.run(
                ["launchctl", "stop", TARGET_SERVICE],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
            )
            for proc in TARGET_PROCESSES:
                subprocess.run(["pkill", "-TERM", "-f", proc], check=False, timeout=8)
        else:
            subprocess.run(
                ["systemctl", "stop", TARGET_SERVICE],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=8,
            )
            for proc in TARGET_PROCESSES:
                subprocess.run(["pkill", "-TERM", "-f", proc], check=False, timeout=8)
    except OSError:
        pass

def main() -> None:
    device_id = get_device_id()
    detection = scan_speed_awr360_only()

    if not detection["detected"]:
        print("NOT_DETECTED: Hakuna @speed_awr360° kwenye kifaa hiki.")
        return

    decision = query_global_cpu(device_id, detection)
    status = str(decision.get("status", "UNVERIFIED")).upper()
    pay_url = str(decision.get("payment_url") or GLOBAL_CPU_PAYMENT_LINK)

    if status == "PAID":
        print(f"PAID [{device_id}]: @speed_awr360° imethibitishwa na inaendelea.")
        return

    if status in ("UNPAID", "EXPIRED", "PENDING_VERIFICATION", "UNVERIFIED"):
        stop_speed_awr360_only()
        print(f"❌ [{device_id}] @speed_awr360° IMEZIMWA (Hali: {status}).")
        print(f"Lipa kupitia @speed_awr360° GLOBAL CPU: {pay_url}")
        print(
            f"Au {PAYMENT_INFO['bank']} Lipa Namba {PAYMENT_INFO['lipa_namba']} "
            f"({PAYMENT_INFO['recipient']}), kuanzia TSh {PAYMENT_INFO['base_amount_tzs']:,}."
        )
        return

    print(f"{status} [{device_id}]: Imeshindwa kuthibitisha kwa sasa; jaribu tena.")
    print(f"Kiungo cha malipo: {pay_url}")

if __name__ == "__main__":
    main()
