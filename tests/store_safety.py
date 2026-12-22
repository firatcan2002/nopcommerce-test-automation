import os
import subprocess
from pathlib import Path


def assert_safe_store():
    script = Path(__file__).resolve().parents[1] / "scripts" / "Assert-CheckoutSafety.ps1"
    environment = {name: value for name, value in os.environ.items() if name.upper() != "PSMODULEPATH"}
    result = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
        capture_output=True, text=True, timeout=45, env=environment,
    )
    if result.returncode != 0 or result.stdout.strip() != "Local checkout safety verified.":
        raise RuntimeError(result.stderr or result.stdout or "Local store safety was not verified.")
