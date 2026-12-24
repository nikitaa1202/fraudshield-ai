"""Start the backend and open the API page in Chrome."""
import subprocess
import threading

import uvicorn

URL = "http://127.0.0.1:8000/docs"


def open_chrome() -> None:
    subprocess.run(["cmd", "/c", "start", "chrome", URL])


if __name__ == "__main__":
    # wait 3 seconds so the server can start first
    threading.Timer(3, open_chrome).start()
    uvicorn.run("app.main:app", app_dir="backend", reload=True)