# MalaysiaCrime

MalaysiaCrime is a website where people can report crimes on a map of Malaysia, comment on them, and get email alerts for an area they choose. The original application was built between 2009 and 2011 with Python 2.7 and Django 1.3.1.

Our group's repository, https://github.com/yy-y22/malaysiacrime, is a fork of [Sinar/malaysiacrime](https://github.com/Sinar/malaysiacrime), which is archived now. We are 8 students maintaining it for WIF3005 Software Maintenance and Evolution at Universiti Malaya.

## Migration status

The `master` branch preserves the legacy application. The `modernise` branch is the in-place migration to Python 3.13 and Django 5.2 LTS. All four apps (`crime`, `main`, `feeds` and `monitor`), the comments and the templates now run on it. It has not been merged into `master` yet, and the site is not deployed on a public server.

Before the migration, the legacy app at commit `3d58b30` passed 73 tests in GitHub Actions. The modern branch has 117 tests: the ported legacy tests and new ones for the migrated features.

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
   $env:MAPTILER_API_KEY = "your-restricted-maptiler-key"
   ```

   Command Prompt:

   ```bat
   set SECRET_KEY=%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%%RANDOM%
   set MAPTILER_API_KEY=your-restricted-maptiler-key
   ```

   macOS or Linux:

   ```bash
   export SECRET_KEY="$(openssl rand -hex 32)"
   export MAPTILER_API_KEY="your-restricted-maptiler-key"
   ```

   Create a key in your team's MapTiler account. Restrict it to the local demo host and final website domain in the provider settings. Map keys are sent to the browser, so domain restrictions are important. Do not commit the key or paste it into source code.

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

The maps use MapTiler raster tiles and OpenStreetMap attribution. The `MAPTILER_API_KEY` environment variable enables both map tiles and address lookup on the report create/update forms; without it, the pages still load, but users must position the map manually. Address lookup is limited to Malaysia and runs only when the user clicks **Find on map** or presses Enter in the location field. MapTiler API keys are exposed to the browser by design, so restrict the key to the required website origins and follow the provider's plan and usage terms.

## Checks

With the development server running, open a second terminal, set `SECRET_KEY` there, and run:

```powershell
docker compose exec web python manage.py check
```

Run all the tests:

```powershell
docker compose exec web python manage.py test crime.tests crime.test_data_layer main.tests monitor.tests feeds
```

It should end with `Ran 117 tests` and `OK`. GitHub Actions runs the same tests on every push and pull request.

The RSS feeds are at `/feeds/latest.xml`, `/feeds/updated.xml` and `/feeds/commented.xml`. See [docs/m5-feeds.md](docs/m5-feeds.md) for what changed.

Visitors can comment on a crime report. The form on each report page posts to `/comments/post/`, and the Commented tab (`/recent/commented/`) lists the reports with the newest comments.

For a development database with no report records, load the sample reports and their linked comments with `docker compose exec web python manage.py loaddata main/fixtures/crimes.json main/fixtures/comments.json`.

## Email

By default, emails are printed in the server log and not sent. To send real emails, change `EMAIL_BACKEND` in `settings_default.py` to `django.core.mail.backends.smtp.EmailBackend` and add Django's mail server settings (`EMAIL_HOST`, `EMAIL_PORT` and so on) there. Read the mail password from an environment variable, and pass that variable to the container in `docker-compose.yml`.

The links in the emails start with `APP_BASE_URL`, which is `http://127.0.0.1:8001` by default. Set it to the public address when the site is deployed.

Send the area alerts for the last 24 hours with `docker compose exec web python manage.py send_all`. Nothing runs this command automatically yet.

## Import a legacy SQLite snapshot

Use a consistent backup of the legacy `dev.db`. Put the backup where the Docker container can read it, for example temporarily as the ignored `dev.db` in the mounted repository. Use a freshly migrated modern database.

```sh
docker compose exec web python manage.py migrate --noinput
docker compose exec web python manage.py import_legacy_data /malaysiacrime/dev.db
```

The importer opens the source read-only and imports reports, area subscriptions, comments and comment flags in a single transaction. It preserves primary keys, timestamps, report slugs and subscription tokens. It preserves existing report password hashes and hashes pre-migration report passwords. The command refuses to write into a destination with domain records. If the old comments or flags reference user accounts, provision those accounts in the destination first with the same usernames. User credentials, sessions, and permission records are outside this import. Content types are matched by app label and model. Sites are matched or created by domain. If the imported site has a different primary key, set the container's `SITE_ID` to that key before testing comment display.

A legacy report without a slug gets the slug `report-id-<id>`, because a report needs one to have an address.

After the import, check the reported counts, some report pages and their comments.

## Project layout

```text
malaysiacrime/
├── crime/                 # Crime model and report pages
├── main/                  # Home page, report lists and search
├── feeds/                 # GeoRSS feeds
├── monitor/               # Area subscriptions and email alerts
├── templates/             # HTML templates
├── static/                # CSS, images and map icons
├── settings_default.py    # Modern Django settings
├── urls.py                # Modern root URL routes
├── manage.py              # Django command-line tool
├── requirements.txt       # Pinned Python dependencies
├── Dockerfile             # Python 3.13 image
└── docker-compose.yml     # Development service on host port 8001
```

For how the parts work together, see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Follow [CONTRIBUTING.md](CONTRIBUTING.md) for branch, commit, and pull request conventions.
