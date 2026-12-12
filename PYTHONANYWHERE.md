# Hosting StudyBuddy on PythonAnywhere

Push the deployment changes to `upgrade/flask` before cloning. In a new
PythonAnywhere Bash console, run the following once. Use a Python version
available on your account and select the same version in the Web tab.

```bash
git clone --single-branch --branch upgrade/flask --depth 1 https://github.com/kaaath-i/studybuddy-webapp.git
cd ~/studybuddy-webapp
mkvirtualenv --python=/usr/bin/python3.13 studybuddy
python -m pip install -r requirements.txt
python -c 'import secrets; print(secrets.token_hex(32))'
```

Keep the generated key private. Copy it into the server configuration below.
For a fresh installation only, initialize the sample data. The command
resets existing tables, so the guard skips it if the database exists.

```bash
test -e instance/flaskauu.sqlite || python -m flask --app flask_auu init-db
```

In **Web → Add a new web app → Manual configuration**, select Python 3.13
and enter `studybuddy` under **Virtualenv**. Open the WSGI configuration
file linked in the Web tab. Replace its contents with the following code,
substituting the generated key. Keep this configuration outside Git.

```python
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "studybuddy-webapp"))
os.environ["FLASK_SECRET_KEY"] = "PASTE_GENERATED_KEY_HERE"

from wsgi import application
```

Click **Reload** and open the URL in the Web tab. Check the home page,
styling, login and library search. Use demo data only.

## Publish later changes

Push changes to the same branch, then run these commands on PythonAnywhere
when you want the live site to change.

```bash
workon studybuddy
cd ~/studybuddy-webapp
git pull --ff-only
python -m pip install -r requirements.txt
```

Click **Reload** again. Keep the same secret key and skip database
initialization. Back up the database before any future schema changes.
