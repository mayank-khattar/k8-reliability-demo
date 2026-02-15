from fastapi import FastAPI, Response
import time
import os
import threading

app = FastAPI()

# Internal readiness state
is_ready = True


@app.get("/ping")
def ping():
    return {"status": "ok"}


# Liveness probe
@app.get("/health/live")
def liveness():
    return {"status": "alive"}


# Readiness probe
@app.get("/health/ready")
def readiness():
    if not is_ready:
        return Response(status_code=503)
    return {"status": "ready"}


# Endpoints to toggle readiness (for experiments)
@app.post("/ready/off")
def mark_unready():
    global is_ready
    is_ready = False
    return {"ready": False}


@app.post("/ready/on")
def mark_ready():
    global is_ready
    is_ready = True
    return {"ready": True}


# Failure simulation
@app.get("/work")
def work(mode: str = "normal"):
    if mode == "slow":
        time.sleep(10)
        return {"result": "slow response"}

    if mode == "crash":
        os._exit(1)

    if mode == "cpu":
        def burn():
            while True:
                pass
        threading.Thread(target=burn).start()
        return {"result": "cpu burn started"}

    return {"result": "normal work"}
