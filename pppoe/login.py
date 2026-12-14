import getpass
import os
import pathlib
import subprocess
import tempfile

folder = pathlib.Path.home() / ".config/triggers-pppoe"
folder.mkdir(mode=0o700, parents=True, exist_ok=True)


def quote(value):
    if not value or any(c in value for c in "\r\n\0"):
        raise ValueError("Invalid PPPoE credentials")
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


user = quote(input("PPPoE user: "))
password = quote(getpass.getpass("PPPoE password: "))
with tempfile.NamedTemporaryFile(mode="w", dir=folder, delete=False) as f:
    f.write(f"user {user}\npassword {password}\n")
os.replace(f.name, folder / "peer")
subprocess.run(["docker", "compose", "up", "-d"], cwd=pathlib.Path(__file__).resolve().parent, check=True)
