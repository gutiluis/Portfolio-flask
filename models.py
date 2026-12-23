# file: models.py

"""admin user model, querying projects model, gaming scores model"""

import datetime
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Text, String, Date, Integer, ForeignKey, UniqueConstraint
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///projects.db"
db = SQLAlchemy(app)

app.config.update(
    MAIL_SERVER=os.environ.get("MAIL_SERVER", "smtp.gmail.com"),
    MAIL_PORT=int(os.environ.get("MAIL_PORT", 587)),
    MAIL_USE_TLS=os.environ.get("MAIL_USE_TLS", "true").lower() == "true",
    MAIL_USERNAME=os.environ.get("MAIL_USERNAME"),
    MAIL_PASSWORD=os.environ.get("MAIL_PASSWORD"),
    MAIL_DEFAULT_SENDER=os.environ.get("MAIL_DEFAULT_SENDER"),
    CONTACT_EMAIL=os.environ.get("CONTACT_EMAIL"),
)

mail = Mail(app)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_owner = db.Column(db.Boolean, default=False, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# association table. junction table or bridge table. many-to-many relationship between 2 tables
project_technology = db.Table(
    "project_technology",
    db.Column(
        "project_id",
        db.Integer,
        db.ForeignKey("projects.id"),
        primary_key=True,
    ),
    db.Column(
        "technology_id",
        db.Integer,
        db.ForeignKey("technologies.id"),
        primary_key=True,
    ),
)


class Project(db.Model):
    """Project base model"""

    __tablename__ = "projects"
    # primary_key is implicitly nullable=False
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    created: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=True)
    summary: Mapped[str] = mapped_column(String, nullable=True)
    # association table relationship
    technology_items = db.relationship(
        "Technology",
        secondary=project_technology,
        back_populates="projects",
    )
    github_repo: Mapped[str] = mapped_column(Text, unique=True, nullable=False)

    def __repr__(self):
        # uses !r to display the string representation of each value
        return f"<Project(title={self.title!r}, category={self.category!r})>"


class TechnologyCategory(db.Model):
    __tablename__ = "technology_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)

    technologies = db.relationship(
        "Technology",
        back_populates="category",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<TechnologyCategory(name={self.name!r})>"


# association table model
class Technology(db.Model):
    __tablename__ = "technologies"

    __table_args__ = (
        UniqueConstraint(
            "category_id",
            "name",
            name="uq_technology_category_name",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("technology_categories.id"),
        nullable=False,
    )

    category = db.relationship(
        "TechnologyCategory",
        back_populates="technologies",
    )

    projects = db.relationship(
        "Project",
        secondary=project_technology,
        back_populates="technology_items",
    )

    def __repr__(self):
        return f"<Technology(name={self.name!r})>"


class Score(db.Model):
    """Global scores persistency"""

    __tablename__ = "scores"
    id: Mapped[int] = mapped_column(primary_key=True)
    player_name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False)
