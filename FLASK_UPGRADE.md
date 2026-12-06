# StudyBuddy Flask upgrade

## Version selection

The original `flask_auu/` application has no dependency manifest, lockfile,
or recorded runtime version. Its proxy comment points to Flask 2.2.x and
its source dates to March 2023. The exact original deployment version is
unknown. Flask 2.2.3 and Werkzeug 2.2.3 were used as the local baseline.
[Flask 2.2.3 release notes](https://flask.palletsprojects.com/en/stable/changes/#version-2-2-3)

The read-only reference declares `3.2.0.dev` in
`flask-newest-version/pyproject.toml`. Its `uv.lock` records the local
development package as `3.2.0.dev0`, and its changelog marks 3.2.0
unreleased. The Flask 2.3.2 pin in its Celery example belongs to that
example. The repository has no separate project-start date, so this
upgrade uses **9 November 2026**, the date of the initial commit
`6ae388b`, as the proxy. The exact target is **Flask 3.1.3**, released
18 February 2026 and listed by Pallets as the latest stable release.
[Pallets release](https://github.com/pallets/flask/releases/tag/3.1.3)

Flask 3.1.3 requires Python 3.9 or later. Verification used Python
**3.12.6** on macOS, with Werkzeug **3.1.9** and Click **8.5.1**.
The normal entry point is `flask_auu.create_app`, discovered with
`python -m flask --app flask_auu`. The app uses Python's built-in SQLite
driver and has no Flask extensions.

## Changes by file

- **`requirements.txt`** adds the first application dependency manifest.
  Flask is pinned at 3.1.3. Werkzeug and Click are direct imports, so the
  manifest declares the minimum versions required by Flask 3.1.
  Werkzeug 3.1 replaces the 2.2-series baseline for proxy middleware and
  password hashing. Existing seeded PBKDF2 hashes still verify. New
  registrations use Werkzeug's current default, scrypt. Jinja, MarkupSafe,
  ItsDangerous, and Blinker resolve transitively through Flask.
- **`flask_auu/__init__.py`** applies the supplied `test_config`. The
  previous condition called `from_mapping` only when there was no mapping
  to apply. Normal startup now reads Flask's `FLASK_` environment
  overrides, which lets the regular CLI run against a separate database
  and signing key. The existing factory defaults still apply when no
  overrides are supplied.
- **`flask_auu/db.py`** wraps the existing Click `init-db` command with
  Flask's `with_appcontext`. The previous directly registered command
  worked from the top-level Flask CLI but the Flask 3.1 test CLI runner
  initially raised `Working outside of application context`. The wrapper
  provides the context that `get_db()` needs for `current_app` and `g`.
  The command still executes the same schema and seed scripts.

The replaced implementation is retained in Python comments immediately
above the active code. The new dependency manifest has no predecessor.
There are no inline-preservation exceptions. Routes, templates, session
logic, the SQLite schema, seed data, and the bundled Bootstrap 5.1.3
assets were reviewed and needed no changes.

## Clean local startup

From the repository root, using Python 3.12:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m flask --version

studybuddy_data=$(mktemp -d)
export FLASK_DATABASE="$studybuddy_data/flaskauu.sqlite"
export FLASK_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
python -m flask --app flask_auu init-db
python -m flask --app flask_auu run
```

Open `http://127.0.0.1:5000/`. Run `init-db` only against a fresh,
disposable database. Its initialization SQL drops the user table before
recreating it and inserts seed data.

## Verification

| Command or check | Outcome |
| --- | --- |
| `git archive HEAD flask_auu\|tar -x -C "$T/original"`, then `python -m pip install 'Flask==2.2.3' 'Werkzeug==2.2.3'` in the baseline venv | Ran the original code and initialized SQLite in a disposable copy. The baseline ignored an explicit database override. |
| `python -m pip install -r requirements.txt`, `python -m pip check`, `python -m flask --version` in the clean target venv | Installed Flask 3.1.3. Pip found no broken requirements. Public PyPI access was needed after the sandboxed install returned no candidates. |
| `python -m flask --app flask_auu routes`, compared with `diff -bu` | Endpoint names, methods, and URL rules matched the baseline. |
| `python -m flask --app flask_auu init-db` and `app.test_cli_runner().invoke(args=['init-db'])` | Both initialized disposable SQLite databases. The test runner also confirmed that explicit test configuration selects its own database. |
| `PYTHONPATH=. python "$T/smoke.py"` in the baseline and target environments | Checked rendered home, login, and registration pages, protected-route redirects, static assets, 404 handling, invalid-password feedback, legacy seeded login, logout, guest and student exams, search on both library routes, borrow and return with SQLite assertions, and successful registration and login. |
| `python -m flask --app flask_auu run --port 58425` and `curl --noproxy '*' -fsS http://127.0.0.1:58425/` | The development server returned HTTP 200 on loopback. An earlier startup was delayed by the host's reverse DNS lookup. |
| `python -m flask --app flask_auu run --host "unix://$T/flask.sock"`, then `curl --unix-socket "$T/flask.sock"` | Checked the home and login HTML, compared served Bootstrap CSS byte-for-byte, and confirmed the protected exams route returned HTTP 302 to login. |
| `python -m unittest discover -s flask_auu -p 'test*.py'` | Collected zero tests and exited with code 5. The reference's upstream Flask tests are separate from the application. |
| `git diff --check` and `git status --porcelain -- flask-newest-version` | The diff passed its whitespace check and the reference directory had no changes. |

`$T` above was the temporary verification directory
`/tmp/studybuddy-flask.m9TUyW`. The smoke script and databases were kept
outside the working tree. All repository work stayed local on
`upgrade/flask`.

Duplicate registration still raises an `AttributeError` due to the
existing `db.IntegrityErrror` typo. The same failure was reproduced on
both Flask versions. The hosted demo was inaccessible during verification,
so no live-deployment or browser screenshot comparison was performed.
