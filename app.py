#!/usr/bin/env python3
# file: app.py
"""Flask with relational db creation for the portfolio site."""

import secrets
from dotenv import load_dotenv
from datetime import datetime, timezone
from flask import (
    render_template,
    url_for,
    request,
    redirect,
    abort,
    flash,
    jsonify,
    make_response,
    render_template_string,
)
from flask_login import (
    login_required,
    current_user,
    login_user,
    logout_user,
    LoginManager,
)
from flask_mail import Message
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from functools import wraps
from flask_migrate import Migrate
from models import db, Project, app, User, mail, Score, TechnologyCategory, Technology

# or logical operator built-in sql
from sqlalchemy import or_
import os
import re

load_dotenv()


migrate = Migrate(app, db)

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.init_app(app)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

csrf = CSRFProtect(app)
limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="redis://localhost:6379/0",
)


def generate_reset_token(user):
    serializer = URLSafeTimeSerializer(app.config["SECRET_KEY"])
    return serializer.dumps(user.id, salt="password-reset")


def verify_reset_token(token):
    serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])

    try:
        user_id = serializer.loads(token, salt="password-reset", max_age=1800)
    except (SignatureExpired, BadSignature):
        return None

    return db.session.get(User, user_id)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def owner_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not current_user.is_owner:
            abort(403)
        return view(*args, **kwargs)

    return wrapped_view


def backup_function(func):
    @wraps(func)
    def wrapped_backup(*args, **kwargs):
        import shutil

        shutil.copy2("instance/projects.db", "instance/backup.db")
        return func(*args, **kwargs)

    return wrapped_backup


@app.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter(
            or_(User.username == username, User.email == username)
        ).first()

        if user and user.is_owner and user.check_password(password):
            login_user(user)
            return redirect(url_for("index"))

        return render_template(
            "login.html",
            error="Invalid username or password.",
        ), 401

    return render_template("login.html")


@app.route("/erp-launch", methods=["GET"])
@login_required
def erp_sso():
    if not current_user.is_owner:
        abort(403)

    email = (current_user.email or "").strip()
    if not email:
        abort(403)

    secret = os.getenv("ERP_SSO_SECRET")
    if not secret:
        abort(503)

    now = int(datetime.now(timezone.utc).timestamp())

    payload = {
        "sub": email,
        "aud": "erp-admin",
        "iss": "portfolio-flask",
        "iat": now,
        "exp": now + 60,
        "jti": secrets.token_hex(32),
    }

    serializer = URLSafeTimedSerializer(
        secret,
        salt="portfolio-erp-sso",
    )
    token = serializer.dumps(payload)

    response = make_response(
        render_template_string(
            """
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="referrer" content="no-referrer">
                <title>Opening ERP</title>
            </head>
            <body>
                <form id="erp-sso" method="POST"
                      action="/erp/auth/sso/consume">
                    <input type="hidden" name="token" value="{{ token }}">
                    <noscript>
                        <button type="submit">Continue to ERP</button>
                    </noscript>
                </form>
                <script>
                    document.getElementById("erp-sso").submit();
                </script>
            </body>
            </html>
            """,
            token=token,
        )
    )
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"

    return response


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/forgot-password", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()

        user = User.query.filter_by(email=email, is_owner=True).first()

        if user:
            token = generate_reset_token(user)

            reset_url = url_for("reset_password", token=token, _external=True)

            message = Message(
                subject="Password Reset - technobool", recipients=[user.email]
            )

            message.body = (
                f"To reset your password, visit:\n\n"
                f"{reset_url}\n\n"
                "This link expires in 30 minutes."
            )

            mail.send(message)

        return render_template(
            "forgot_password.html",
            message="If the account exists, a password reset link has been sent.",
        )

    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
@limiter.limit("5 per hour", methods=["POST"])
def reset_password(token):
    user = verify_reset_token(token)

    if not user or not user.is_owner:
        return render_template(
            "reset_password.html",
            error="This password reset link is invalid or expired.",
        )

    if request.method == "POST":
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not password:
            return render_template(
                "reset_password.html", error="Password cannot be empty."
            )

        if password != confirm_password:
            return render_template(
                "reset_password.html", error="Passwords do not match."
            )

        user.set_password(password)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("reset_password.html")


@app.route("/")
def index():
    """Render home page"""
    projects = Project.query.all()
    return render_template("index.html", projects=projects)


@app.route("/projects/new", methods=["POST"])
@login_required
@owner_required
@backup_function
def add_project():
    year_and_month = request.form.get("date")
    convert_string = datetime.strptime(year_and_month, "%Y-%m").date()

    technology_ids = request.form.getlist("technology_ids")

    selected_technologies = (
        db.session.execute(
            db.select(Technology).where(Technology.id.in_(technology_ids))
        )
        .scalars()
        .all()
    )

    new_project = Project(
        title=request.form.get("title"),
        created=convert_string,
        description=request.form.get("desc"),
        category=request.form.get("category"),
        summary=request.form.get("summary"),
        github_repo=request.form.get("github"),
    )

    new_project.technology_items = selected_technologies

    db.session.add(new_project)
    db.session.commit()

    return redirect(url_for("index"))


@app.route("/projects/new", methods=["GET"])
@login_required
@owner_required
def new_project():
    technology_categories = (
        db.session.execute(
            db.select(TechnologyCategory).order_by(TechnologyCategory.name)
        )
        .scalars()
        .all()
    )

    return render_template(
        "projectform.html",
        project=None,
        technology_categories=technology_categories,
    )


@app.route("/projects/<int:project_id>", methods=["GET"])
def project_detail(project_id):
    """Render detail per project id."""
    project = Project.query.get_or_404(project_id)
    projects = Project.query.all()
    return render_template("detail.html", project=project, projects=projects)


@app.route("/projects/<int:project_id>/edit", methods=["POST"])
@login_required
@owner_required
@backup_function
def project_edit(project_id):
    project = Project.query.get_or_404(project_id)

    year_and_month = request.form.get("date")
    convert_string = datetime.strptime(year_and_month, "%Y-%m").date()

    technology_ids = request.form.getlist("technology_ids")

    selected_technologies = (
        db.session.execute(
            db.select(Technology).where(Technology.id.in_(technology_ids))
        )
        .scalars()
        .all()
    )

    project.title = request.form.get("title")
    project.created = convert_string
    project.description = request.form.get("desc")
    # relationship
    project.technology_items = selected_technologies
    project.category = request.form.get("category")
    project.summary = request.form.get("summary")
    project.github_repo = request.form.get("github")

    db.session.commit()
    return redirect(url_for("index"))


@app.route("/projects/<int:project_id>/edit", methods=["GET"])
@login_required
@owner_required
def get_project(project_id):
    project = Project.query.get_or_404(project_id)

    technology_categories = (
        db.session.execute(
            db.select(TechnologyCategory).order_by(TechnologyCategory.name)
        )
        .scalars()
        .all()
    )

    return render_template(
        "editform.html",
        project=project,
        technology_categories=technology_categories,
    )


@app.route("/projects/<int:project_id>/delete", methods=["POST"])
@login_required
@owner_required
@backup_function
def project_delete(project_id):
    """Delete project from db and redirect to home."""
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/api/scores", methods=["POST"])
@csrf.exempt
@limiter.limit("10 per minute")
def submit_score():
    """should store the score in the projects.db table"""
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    player_name = data.get("player_name")
    attempts = data.get("attempts")

    if not isinstance(player_name, str) or not player_name.strip():
        return jsonify({"error": "Invalid player name"}), 400

    player_name = player_name.strip()

    if len(player_name) > 10:
        return jsonify({"error": "Player name must be 10 characters or fewer"}), 400

    if type(attempts) is not int or attempts < 1:
        return jsonify({"error": "Attempts must be a positive integer"}), 400

    score = db.session.execute(
        db.select(Score).where(Score.player_name == player_name)
    ).scalar_one_or_none()

    if score:
        if attempts < score.attempts:
            score.attempts = attempts
    else:
        score = Score(
            player_name=player_name,
            attempts=attempts,
        )
        db.session.add(score)
    db.session.commit()

    return jsonify(
        {
            "player_name": score.player_name,
            "attempts": score.attempts,
        }
    ), 200


@app.route("/api/leaderboard", methods=["GET"])
def get_leaderboard():
    scores = (
        db.session.execute(
            db.select(Score).order_by(Score.attempts.asc(), Score.id.asc()).limit(10)
        )
        .scalars()
        .all()
    )

    return jsonify(
        [
            {
                "player_name": score.player_name,
                "attempts": score.attempts,
            }
            for score in scores
        ]
    )

    return render_template("inventory_demo.html")


@app.route("/about")
def about():
    """About the site"""
    projects = Project.query.all()
    return render_template("about.html", projects=projects)


@app.route("/technologies")
def technologies():
    """Tech-Stack route"""
    projects = Project.query.all()
    return render_template("technologies.html", projects=projects)


@app.route("/contact", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def contact():
    projects = Project.query.all()

    if request.method == "POST":
        form_data = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "subject": request.form.get("subject", "").strip(),
            "country": request.form.get("country", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "message": request.form.get("message", "").strip(),
        }

        errors = {}
        general_errors = []

        required_fields = ["email", "message"]

        # Required field validation
        for field in required_fields:
            if not form_data[field]:
                errors[field] = "This field is required."

        # Email validation
        if form_data["email"] and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", form_data["email"]
        ):
            errors["email"] = "Please enter a valid email address."

        # Maximum field lengths
        max_lengths = {
            "name": 100,
            "email": 254,
            "subject": 150,
            "country": 50,
            "phone": 30,
            "message": 5000,
        }

        for field, maximum in max_lengths.items():
            if len(form_data[field]) > maximum:
                errors[field] = f"This field must not exceed {maximum} characters."

        # Subject header injection prevention
        if "\r" in form_data["subject"] or "\n" in form_data["subject"]:
            errors["subject"] = "Invalid subject."

        # Telephone validation
        phone = form_data["phone"]

        if phone and not re.fullmatch(r"(?=.*\d)[+\d().\-\s]{1,30}", phone):
            errors["phone"] = "Please enter a valid telephone number."

        # Return form with validation errors
        if errors:
            return render_template(
                "contact.html",
                projects=projects,
                form_data=form_data,
                errors=errors,
                general_errors=general_errors,
            ), 400

        # Check contact email configuration
        contact_email = app.config.get("CONTACT_EMAIL")

        if not contact_email:
            general_errors.append("Contact email is not configured.")

            return render_template(
                "contact.html",
                projects=projects,
                form_data=form_data,
                errors=errors,
                general_errors=general_errors,
            ), 500

        # Construct email
        email_message = Message(
            subject=f"Portfolio contact: {form_data['subject']}",
            recipients=[contact_email],
            reply_to=form_data["email"],
            body=(
                f"Name: {form_data['name']}\n"
                f"Email: {form_data['email']}\n"
                f"Country: {form_data['country']}\n"
                f"Telephone: {phone or 'Not provided'}\n\n"
                f"Message:\n{form_data['message']}"
            ),
        )

        # Send email
        try:
            mail.send(email_message)
            flash("Your message has been sent successfully!", "success")

        except Exception:
            app.logger.exception("Failed to send contact email.")
            flash("Unable to send your message. Please try again later.", "error")

        return redirect(url_for("contact"))

    return render_template(
        "contact.html",
        projects=projects,
        form_data={},
        errors={},
        general_errors=[],
    )


@app.route("/privacy_policy")
def privacy_policy():
    """copyrights policy"""
    projects = Project.query.all()
    return render_template("privacy_policy.html", projects=projects)


@app.route("/terms_of_use")
def terms_of_use():
    """terms and conditions"""
    projects = Project.query.all()
    return render_template("terms_of_use.html", projects=projects)


@app.errorhandler(404)
def not_found(error):
    """Render custom page not found error."""
    return render_template("404.html", msg=error), 404


@app.errorhandler(429)
def ratelimit_handler(error):
    return render_template(
        "429.html", error="Too many requests. Please try again later."
    ), 429
