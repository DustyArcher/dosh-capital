"""The Chart Check endpoints the dashboard calls.

    POST /api/chart-check            upload a screenshot (form field "image")
    GET  /api/chart-check/history    the member's recent checks
    GET  /api/chart-check/scorecard  the member's scorecard (last 40 finished plans)

Run locally:  uvicorn server:app --port 8000
The page never talks to the AI or the broker directly; only this server does.
"""
from __future__ import annotations

import os

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from chart_check import CheckStore, ClaudeChartReader, Deps, UploadError, run_chart_check
from chart_check.check import MAX_IMAGE_BYTES
from chart_check.feeds import BrokerPriceFeed, DatabaseMemberAccounts, DoshAgentViews


def current_member(request: Request) -> str:
    """DEVELOPER: return the member id from the real login session.

    The site's login middleware should set request.state.member_id only for a
    logged-in, identity-verified member. Never take the member id from the
    page, a form field or the address bar.
    """
    member_id = getattr(request.state, "member_id", None)
    if not member_id:
        raise HTTPException(status_code=401, detail="Please log in as a member to use Chart Check.")
    return member_id


def build_deps() -> Deps:
    return Deps(
        reader=ClaudeChartReader(),                       # needs ANTHROPIC_API_KEY on the server
        prices=BrokerPriceFeed(),
        accounts=DatabaseMemberAccounts(),
        dosh=DoshAgentViews(),
        store=CheckStore(os.environ.get("DOSH_DB_PATH", "dosh.sqlite3"),
                         os.environ.get("DOSH_UPLOAD_DIR", "private-uploads")),
    )


def create_app(deps: Deps | None = None) -> FastAPI:
    app = FastAPI(title="DoshCapital Chart Check", docs_url=None, redoc_url=None)
    app.state.deps = deps
    origin = os.environ.get("DOSH_SITE_ORIGIN")      # e.g. https://doshcoin.com.au
    if origin:
        app.add_middleware(CORSMiddleware, allow_origins=[origin], allow_credentials=True,
                           allow_methods=["GET", "POST"], allow_headers=["*"])

    def get_deps() -> Deps:
        if app.state.deps is None:
            app.state.deps = build_deps()
        return app.state.deps

    @app.post("/api/chart-check")
    async def chart_check(image: UploadFile = File(...), member_id: str = Depends(current_member),
                          d: Deps = Depends(get_deps)):
        data = await image.read(MAX_IMAGE_BYTES + 1)
        try:
            return run_chart_check(member_id, data, d)
        except UploadError as e:
            raise HTTPException(status_code=400, detail=str(e))

    @app.get("/api/chart-check/history")
    def history(limit: int = 20, member_id: str = Depends(current_member), d: Deps = Depends(get_deps)):
        return {"checks": d.store.history(member_id, limit)}

    @app.get("/api/chart-check/scorecard")
    def scorecard(member_id: str = Depends(current_member), d: Deps = Depends(get_deps)):
        return d.store.scorecard(member_id, last=40)

    return app


app = create_app()
