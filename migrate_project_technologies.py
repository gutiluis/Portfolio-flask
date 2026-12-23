from models import app, db, Project, TechnologyCategory, Technology

PROJECT_TECHNOLOGIES = {
    1: {
        "Infrastructure & Deployment": ["OCI", "Ubuntu", "Gunicorn", "Nginx"],
        "Backend": ["Python", "Flask", "REST API"],
        "Frontend": [
            "JavaScript",
            "HTML5",
            "CSS",
            "Tailwind CSS",
            "DOM",
            "LocalStorage",
        ],
        "Database": ["SQLite"],
        "Caching": ["Redis"],
        "Security": ["HTTPS/TLS", "Flask-Limiter"],
        "Development Tools": ["CLI", "Git", "GitHub"],
        "Python Standard Library": ["Random module"],
        "ORM & Data Access": ["SQLAlchemy"],
    },
    2: {
        "Backend": ["Python"],
        "Development Tools": ["CLI"],
    },
    3: {
        "Backend": ["Python"],
        "Development Tools": ["CLI"],
    },
    4: {
        "Infrastructure & Deployment": ["OCI", "Gunicorn", "Nginx"],
        "Backend": ["Python", "Flask"],
        "ORM & Data Access": ["SQLAlchemy"],
        "Frontend": [
            "JavaScript",
            "HTML5",
            "CSS",
            "Tailwind CSS",
            "LocalStorage",
            "Chart.js",
        ],
        "Database": ["SQL"],
        "Development Tools": ["CLI", "Git", "GitHub", "npm"],
        "Data Formats": ["CSV"],
        "Security": ["HTTPS/TLS"],
    },
    5: {
        "Infrastructure & Deployment": ["OCI", "Ubuntu"],
        "Backend": ["Python", "Flask", "Flask-Login"],
        "Frontend": ["HTML5"],
        "Database": ["MySQL"],
        "Payments & Integrations": ["Stripe"],
        "Development Tools": ["Bash"],
    },
}


def migrate():
    with db.session.begin():
        projects = {
            project.id: project
            for project in db.session.execute(db.select(Project)).scalars()
        }

        missing = set(PROJECT_TECHNOLOGIES) - set(projects)
        if missing:
            raise ValueError(f"Missing project IDs: {sorted(missing)}")

        categories = {
            category.name: category
            for category in db.session.execute(db.select(TechnologyCategory)).scalars()
        }

        added_categories = 0
        added_technologies = 0
        added_associations = 0

        for project_id, groups in PROJECT_TECHNOLOGIES.items():
            project = projects[project_id]

            for category_name, technology_names in groups.items():
                category = categories.get(category_name)

                if category is None:
                    category = TechnologyCategory(name=category_name)
                    db.session.add(category)
                    db.session.flush()
                    categories[category_name] = category
                    added_categories += 1

                for technology_name in technology_names:
                    technology = db.session.execute(
                        db.select(Technology).where(
                            Technology.category_id == category.id,
                            Technology.name == technology_name,
                        )
                    ).scalar_one_or_none()

                    if technology is None:
                        technology = Technology(
                            name=technology_name,
                            category=category,
                        )
                        db.session.add(technology)
                        db.session.flush()
                        added_technologies += 1

                    if technology not in project.technology_items:
                        project.technology_items.append(technology)
                        added_associations += 1

        print(f"Categories added: {added_categories}")
        print(f"Technologies added: {added_technologies}")
        print(f"Associations added: {added_associations}")


if __name__ == "__main__":
    with app.app_context():
        migrate()

        print("\nMigration completed.")
        print(
            "Total categories:",
            db.session.query(TechnologyCategory).count(),
        )
        print(
            "Total technologies:",
            db.session.query(Technology).count(),
        )
        print(
            "Total associations:",
            db.session.execute(
                db.select(db.func.count()).select_from(
                    db.Table("project_technology", db.metadata)
                )
            ).scalar_one(),
        )
