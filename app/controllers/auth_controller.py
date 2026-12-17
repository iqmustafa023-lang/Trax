"""AuthController: register, log in, and manage linked handles.

OWNER: Nahel.      Stories: US-08 (register / log in), US-06 (linked handles)

Uses models.user_account. Never print or store a plain-text password (NFR-03).
Who is logged in is remembered in request.session (a signed cookie in the browser).
"""

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse

from app import config
from app.models import user_account
from app.templating import templates

router = APIRouter()

MIN_PASSWORD_LENGTH = 8


def validate_registration(email, password):
    """Return a message describing the first problem, or None if everything is fine."""
    if "@" not in email or "." not in email:
        return "Please enter a valid email address."
    if len(password) < MIN_PASSWORD_LENGTH:
        return "The password must have at least " + str(MIN_PASSWORD_LENGTH) + " characters."
    return None


def log_in(request, user):
    """Remember in the session that this user is logged in."""
    request.session["user_id"] = user["id"]
    request.session["email"] = user["email"]


@router.get("/register")
def register_page(request: Request):
    """Show the registration form."""
    context = {"title": "Register", "error": None}
    return templates.TemplateResponse(request, "register.html", context)


@router.post("/register")
def register(request: Request, email: str = Form(""), password: str = Form("")):
    """Create an account and log the new user in (US-08)."""
    problem = validate_registration(email, password)
    if problem is None:
        try:
            user = user_account.create_user(email, password)
        except ValueError as error:  # the email is already registered
            problem = str(error)

    if problem is not None:
        context = {"title": "Register", "error": problem}
        return templates.TemplateResponse(request, "register.html", context, status_code=400)

    log_in(request, user)
    return RedirectResponse("/handles", status_code=303)


@router.get("/login")
def login_page(request: Request):
    """Show the login form."""
    return templates.TemplateResponse(request, "login.html", {"title": "Log in", "error": None})


@router.post("/login")
def login(request: Request, email: str = Form(""), password: str = Form("")):
    """Log in with email and password (US-08)."""
    if not user_account.check_password(email, password):
        context = {"title": "Log in", "error": "Wrong email or password."}
        return templates.TemplateResponse(request, "login.html", context, status_code=401)

    log_in(request, user_account.find_user_by_email(email))
    return RedirectResponse("/handles", status_code=303)


@router.get("/logout")
def logout(request: Request):
    """Forget the logged-in user and go back to the home page."""
    request.session.clear()
    return RedirectResponse("/", status_code=303)


def handles_page(request, error=None, status_code=200):
    """Show the page with the user's linked handles."""
    context = {
        "title": "My chess handles",
        "handles": user_account.find_handles(request.session["user_id"]),
        "platforms": config.SUPPORTED_PLATFORMS,
        "error": error,
    }
    return templates.TemplateResponse(request, "handles.html", context, status_code=status_code)


@router.get("/handles")
def handles(request: Request):
    """Show the linked handles (US-06). You must be logged in."""
    if "user_id" not in request.session:
        return RedirectResponse("/login", status_code=303)
    return handles_page(request)


@router.post("/handles/add")
def add_handle(request: Request, platform: str = Form(""), username: str = Form("")):
    """Link a chess handle to the logged-in user (US-06)."""
    if "user_id" not in request.session:
        return RedirectResponse("/login", status_code=303)

    if platform not in config.SUPPORTED_PLATFORMS or username.strip() == "":
        return handles_page(request, "Choose a platform and type a username.", 400)

    user_account.link_handle(request.session["user_id"], platform, username)
    return RedirectResponse("/handles", status_code=303)


@router.post("/handles/remove")
def remove_handle(request: Request, platform: str = Form(""), username: str = Form("")):
    """Remove a linked handle (US-06)."""
    if "user_id" not in request.session:
        return RedirectResponse("/login", status_code=303)

    user_account.unlink_handle(request.session["user_id"], platform, username)
    return RedirectResponse("/handles", status_code=303)
