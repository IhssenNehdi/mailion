import asyncio
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from routers.poll import PollRequest, poll_gmail


router = APIRouter()

auto_poll_task: Optional[asyncio.Task] = None
auto_poll_state = {
    "running": False,
    "interval_seconds": None,
    "poll_params": None,
    "last_result": None,
    "last_error": None,
}


class AutoPollStartRequest(BaseModel):
    interval_seconds: int = 300
    poll_params: PollRequest = PollRequest()


async def auto_poll_loop(interval_seconds: int, poll_params: PollRequest):
    while auto_poll_state["running"]:
        try:
            result = await poll_gmail(poll_params)
            auto_poll_state["last_result"] = result
            auto_poll_state["last_error"] = None

        except Exception as e:
            auto_poll_state["last_error"] = str(e)

        await asyncio.sleep(interval_seconds)


@router.post("/start")
async def start_auto_poll(req: AutoPollStartRequest):
    global auto_poll_task

    if auto_poll_state["running"]:
        return {
            "status": "already_running",
            "state": auto_poll_state,
        }

    auto_poll_state["running"] = True
    auto_poll_state["interval_seconds"] = req.interval_seconds
    auto_poll_state["poll_params"] = req.poll_params.model_dump()
    auto_poll_state["last_result"] = None
    auto_poll_state["last_error"] = None

    auto_poll_task = asyncio.create_task(
        auto_poll_loop(
            interval_seconds=req.interval_seconds,
            poll_params=req.poll_params,
        )
    )

    return {
        "status": "started",
        "state": auto_poll_state,
    }


@router.post("/stop")
async def stop_auto_poll():
    global auto_poll_task

    auto_poll_state["running"] = False

    if auto_poll_task:
        auto_poll_task.cancel()
        auto_poll_task = None

    return {
        "status": "stopped",
        "state": auto_poll_state,
    }


@router.get("/status")
async def get_auto_poll_status():
    return auto_poll_state