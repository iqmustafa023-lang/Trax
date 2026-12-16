"""Trax web app: creates the FastAPI app and connects the controllers to it."""

from fastapi import FastAPI, Request

from app.controllers import analysis_controller, auth_controller, tracker_controller
from app.templating import templates

app = FastAPI(title="Trax")

# Each controller owns a group of pages. We plug them in here.
app.include_router(tracker_controller.router)
app.include_router(analysis_controller.router)
app.include_router(auth_controller.router)


@app.get("/")
def home(request: Request):
    """Show the home page."""
    return templates.TemplateResponse(request, "home.html", {"title": "Trax"})
