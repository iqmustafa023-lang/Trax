"""Trax web app: creates the FastAPI app and connects the controllers to it."""

from fastapi import FastAPI, Request
from starlette.middleware.sessions import SessionMiddleware
from app import config

from app.controllers import (
    analysis_controller, auth_controller, compare_controller, tracker_controller
)
from app.templating import templates

app = FastAPI(title="Trax")

# Sessions remember who is logged in (a signed cookie in the browser).
app.add_middleware(SessionMiddleware, secret_key=config.SECRET_KEY)

# Each controller owns a group of pages. We plug them in here.
app.include_router(tracker_controller.router)
app.include_router(analysis_controller.router)
app.include_router(auth_controller.router)
app.include_router(compare_controller.router)


@app.get("/")
def home(request: Request):
    """Show the home page."""
    return templates.TemplateResponse(request, "home.html", {"title": "Trax"})
