# Contributing to MalaysiaCrime

These conventions are for the modernization work in WIF3005 Software Maintenance and Evolution. The `modernise` branch is the integration branch for the Python 3.13 and Django 5.2 migration. Keep `master` unchanged as the legacy baseline until the port is complete.

## Branch workflow

1. Update your local `modernise` branch:

   ```bash
   git switch modernise
   git pull --ff-only origin modernise
   ```

2. Create a work-package branch from `modernise`. Use lowercase names with hyphens, for example:

   ```bash
   git switch -c modernise-m3-crime
   ```

3. Make focused changes, run the checks relevant to your work, and commit them.
4. Push your branch and open a pull request with base `modernise`.
5. Request a review from a group member who did not make the change.
6. Merge the pull request into `modernise` after approval. Do not merge `modernise` into `master` until the full migration is complete.

Coordinate changes to shared files such as settings, dependencies, Docker configuration, and root URLs with the M1 owner.

## Changes and checks

- The target runtime is Python 3.13 and Django 5.2 LTS.
- Keep each pull request within its assigned work package. Coordinate app registration, URL routes, models, and migrations with the other package owners.
- Before changing an application, check how it works in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
- The legacy app at commit `3d58b30` passed 73 tests. The `modernise` branch has 102.
- Start the service using the [README](README.md) and run the checks and all the tests:

  ```bash
  docker compose exec web python manage.py check
  docker compose exec web python manage.py test crime.tests crime.test_data_layer main.tests monitor.tests feeds
  ```

- When your change affects installation, running, or testing, update [README.md](README.md) in the same pull request. If it changes application interactions, update [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) too.
- GitHub Actions runs the tests on every push and pull request, except the tests of the `main` app. Run those yourself. Wait for it to pass before merging, and include the commands and actual results in your pull request description.

## Commits

Use a concise message beginning with the work-package identifier:

```text
M1: Add modern Django foundation
M3: Port crime reporting views
```

Keep commits focused. Review `git status` and `git diff --staged` before committing, and stage named files rather than using `git add .`.

Do not commit local databases, generated settings, API keys, passwords, tokens, or other secrets. The repository is public.

## Pull requests and review

Set the pull request base to `modernise`, not `master`. Describe what changed, why it belongs to your work package, and how you validated it. Request one review from a group member who did not author the changes, and address review comments before merging.

Use the maintenance-type labels agreed by the group (`Corrective`, `Adaptive`, `Perfective`, or `Preventive`). If a change spans multiple types, use the primary type and explain any secondary type in the description.
