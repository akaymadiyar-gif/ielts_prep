import os
import subprocess
from datetime import datetime


def make_backup():
    os.makedirs("backups", exist_ok=True)
    file_name = "backups/ielts_prep_" + datetime.now().strftime("%Y-%m-%d_%H-%M") + ".sql"

    env = os.environ.copy()
    env["PGPASSWORD"] = os.environ.get("PG_PASSWORD")

    result = subprocess.run(
        [
            os.environ.get("PG_DUMP_PATH"),
            "-h", os.environ.get("PG_HOST"),
            "-p", os.environ.get("PG_PORT"),
            "-U", os.environ.get("PG_USER"),
            "-f", file_name,
            os.environ.get("PG_DB"),
        ],
        env=env,
        capture_output=True,
        text=True,
        errors="replace",
    )

    if result.returncode != 0:
        print(result.stderr)
        return None
    return file_name