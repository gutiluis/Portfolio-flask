# Application Routes

## Home Pages

| Endpoint         | Method    | URL               | Template              |
| ---------------- | --------- | ----------------- | --------------------- |
| `index`          | GET       | `/`               | `index.html`          |
| `about`          | GET       | `/about`          | `about.html`          |
| `technologies`   | GET       | `/technologies`   | `technologies.html`   |
| `contact`        | GET, POST | `/contact`        | `contact.html`        |
| `privacy_policy` | GET       | `/privacy_policy` | `privacy_policy.html` |
| `terms_of_use`   | GET       | `/terms_of_use`   | `terms_of_use.html`   |

## Projects

| Endpoint         | Method | URL                                 | Template               |
| ---------------- | ------ | ----------------------------------- | ---------------------- |
| `new_project`    | GET    | `/projects/new`                     | `projects/new.html`    |
| `add_project`    | POST   | `/projects/new`                     | None (form processing) |
| `project_detail` | GET    | `/projects/<int:project_id>`        | `projects/detail.html` |
| `get_project`    | GET    | `/projects/<int:project_id>/edit`   | `projects/edit.html`   |
| `project_edit`   | POST   | `/projects/<int:project_id>/edit`   | None (form processing) |
| `project_delete` | POST   | `/projects/<int:project_id>/delete` | None (form processing) |

## Guessing Number Game API

| Endpoint          | Method | URL                | Response |
| ----------------- | ------ | ------------------ | -------- |
| `get_leaderboard` | GET    | `/api/leaderboard` | JSON     |
| `submit_score`    | POST   | `/api/scores`      | JSON     |

## Authentication

| Endpoint          | Method    | URL                       | Template                    |
| ----------------- | --------- | ------------------------- | --------------------------- |
| `login`           | GET, POST | `/login`                  | `auth/login.html`           |
| `logout`          | POST      | `/logout`                 | None (redirect)             |
| `forgot_password` | GET, POST | `/forgot-password`        | `auth/forgot_password.html` |
| `reset_password`  | GET, POST | `/reset-password/<token>` | `auth/reset_password.html`  |

## Static Files

| Endpoint | Method | URL                       | Purpose                                          |
| -------- | ------ | ------------------------- | ------------------------------------------------ |
| `static` | GET    | `/static/<path:filename>` | CSS, JavaScript, images, and other static assets |
