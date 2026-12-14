# MalaysiaCrime

MalaysiaCrime is a website where people can report crimes on a map of Malaysia, comment on them, and get email alerts for an area they choose. The original application was built between 2009 and 2011 with Python 2.7 and Django 1.3.1.

Our group's repository, https://github.com/yy-y22/malaysiacrime, is a fork of [Sinar/malaysiacrime](https://github.com/Sinar/malaysiacrime), which is archived now. We are 8 students maintaining it for WIF3005 Software Maintenance and Evolution at Universiti Malaya.

## Migration status

The `master` branch preserves the legacy application. The `modernise` branch is the in-place migration to Python 3.13 and Django 5.2 LTS. M1 establishes the modern Django foundation; the crime, feed, and monitor features will be enabled as their work packages are ported.

The pre-M1 baseline at commit `3d58b30` built and started in Docker, returned HTTP 200 on the home page, and passed all 58 tests. The legacy feature tests will be rerun as those apps are ported to the modern branch.

## Run the modernise branch with Docker

You need Git and Docker Desktop with the Docker engine running.

1. Clone the repository and switch to the migration branch:

   ```powershell
   git clone https://github.com/yy-y22/malaysiacrime.git
   Set-Location malaysiacrime
   git switch modernise
   ```

2. Set a local development secret in the terminal where you will run Docker. Set it again in any other terminal where you run Compose commands.

   PowerShell:

   ```powershell
   $env:SECRET_KEY = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
   ```

   Command Prompt:

   ```bat
   set SECRET_KEY=%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%
   ```

   macOS or Linux:

   ```bash
   export SECRET_KEY="$(openssl rand -hex 32)"
   ```

   Do not save the key in the repository.

3. Build and start the development server:

   ```powershell
   docker compose up --build
   ```

   Open http://127.0.0.1:8001. The modern branch uses port 8001 so it can run alongside the legacy branch on port 8000.

4. Stop the server with `Ctrl+C`. To remove the container and network:

   ```powershell
   docker compose down
   ```

The container uses `settings_default.py` directly, applies Django migrations at startup, and uses the SQLite database `modernise.db`. This is kept separate from the legacy `dev.db` so the latter remains available as migration input. Both databases are local and ignored by Git.

## Checks

With the development server running, open a second terminal, set `SECRET_KEY` there, and run:

```powershell
docker compose exec web python manage.py check
```

The crime and monitor data models are registered. Their public pages and routes are ported in later work packages. Run the M2 tests with `docker compose exec web python manage.py test crime.test_data_layer`.

The GeoRSS feeds are ported (M5) and served at `/feeds/latest.xml`, `/feeds/updated.xml` and `/feeds/commented.xml`. Run their tests with `docker compose exec web python manage.py test feeds`. [docs/m5-feeds.md](docs/m5-feeds.md) explains how we compared them with the legacy feeds.

For a development database with no report records, load the sample reports and their linked comments with `docker compose exec web python manage.py loaddata main/fixtures/crimes.json main/fixtures/comments.json`.

## Import a legacy SQLite snapshot

Use a consistent backup of the legacy `dev.db`. Put the backup where the Docker container can read it, for example temporarily as the ignored `dev.db` in the mounted repository. Use a freshly migrated modern database.

```sh
docker compose exec web python manage.py migrate --noinput
docker compose exec web python manage.py import_legacy_data /malaysiacrime/dev.db
```

The importer opens the source read-only and imports reports, area subscriptions, comments and comment flags in a single transaction. It preserves primary keys, timestamps, report slugs and subscription tokens. It preserves existing report password hashes and hashes pre-migration report passwords. The command refuses to write into a destination with domain records. If the old comments or flags reference user accounts, provision those accounts in the destination first with the same usernames. User credentials, sessions, and permission records are outside this import. Content types are matched by app label and model. Sites are matched or created by domain. If the imported site has a different primary key, set the container's `SITE_ID` to that key before testing comment display.

Verify the reported counts, sample report permalinks and comment links on the migrated copy once their routes are available.

## Project layout

```text
malaysiacrime/
├── crime/                 # Crime model and report pages (being ported)
├── main/                  # Home page and report lists (being ported)
├── feeds/                 # GeoRSS feeds and the markdown template filter
├── monitor/               # Area subscriptions (being ported)
├── templates/             # HTML templates
├── static/                # CSS, images and map icons
├── settings_default.py    # Modern Django settings
├── urls.py                # Modern root URL routes
├── manage.py              # Django command-line tool
├── requirements.txt       # Pinned Python dependencies
├── Dockerfile             # Python 3.13 image
└── docker-compose.yml     # Development service on host port 8001
```

For existing application structure and behavior, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Follow [CONTRIBUTING.md](CONTRIBUTING.md) for branch, commit, and pull request conventions.
