"""Recipe sync from a reviewed commit, without a release."""

import json

import pytest
from conftest import RECIPES

from backend.app import manage
from backend.app.recipe_sync import (
    API_URL,
    RAW_URL,
    RecipeSyncError,
    SyncSource,
    download_recipes,
)

SOURCE = SyncSource("owner/repo", "main")
SHA = "a" * 40


def github(files: dict[str, bytes], listing=None, sha: str = SHA):
    """Return a fake fetch serving one commit of ``recipes/``."""
    if listing is None:
        listing = [{"name": name, "type": "file"} for name in files]
    responses = {
        f"{API_URL}/repos/owner/repo/commits/main": sha.encode(),
        f"{API_URL}/repos/owner/repo/contents/recipes?ref={sha}": json.dumps(
            listing
        ).encode(),
        **{f"{RAW_URL}/owner/repo/{sha}/recipes/{n}": c for n, c in files.items()},
    }
    requested = []

    def fetch(url, accept, limit):
        requested.append(url)
        body = responses[url]
        if len(body) > limit:
            raise RecipeSyncError("too large")
        return body

    fetch.requested = requested
    return fetch


def reviewed_files(**overrides: bytes) -> dict[str, bytes]:
    files = {path.name: path.read_bytes() for path in RECIPES.glob("*.yaml")}
    return {**files, **overrides}


def test_downloads_only_top_level_recipes_from_the_pinned_commit(tmp_path):
    files = reviewed_files()
    listing = [{"name": name, "type": "file"} for name in files] + [
        {"name": "validate.py", "type": "file"},
        {"name": "nested", "type": "dir"},
        {"name": "../escape.yaml", "type": "file"},
        {"name": "Upper.yaml", "type": "file"},
    ]
    fetch = github(files, listing)

    assert download_recipes(SOURCE, tmp_path, fetch) == SHA
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(files)
    assert all(f"/{SHA}/" in url for url in fetch.requested[2:])


@pytest.mark.parametrize(
    ("sha", "listing"),
    [("not-a-sha", []), (SHA, {"message": "Not Found"}), (SHA, [])],
)
def test_rejects_unpinned_or_empty_sources(tmp_path, sha, listing):
    with pytest.raises(RecipeSyncError):
        download_recipes(SOURCE, tmp_path, github({}, listing, sha))
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("repository", "ref"),
    [("owner", "main"), ("owner/repo/extra", "main"), ("owner/repo", "../main")],
)
def test_source_rejects_unsafe_configuration(monkeypatch, repository, ref):
    monkeypatch.setenv("RECIPE_SYNC_REPOSITORY", repository)
    monkeypatch.setenv("RECIPE_SYNC_REF", ref)
    with pytest.raises(ValueError):
        SyncSource.from_environment()


def recipe_titles(engine):
    from sqlalchemy import text

    with engine.connect() as connection:
        return dict(connection.execute(text("SELECT slug, title FROM recipes")).all())


def changed_dough(title: str) -> bytes:
    original = (RECIPES / "cast-iron-pizza-dough.yaml").read_text(encoding="utf-8")
    first_title = next(
        line for line in original.splitlines() if line.startswith("title:")
    )
    return original.replace(first_title, f"title: {title}", 1).encode()


def test_sync_updates_content_and_keep_mode_release_does_not_revert(migrated_db):
    manage.migrate_and_seed(migrated_db)
    fetch = github(
        reviewed_files(**{"cast-iron-pizza-dough.yaml": changed_dough("Synced")})
    )

    assert manage.sync_recipes(migrated_db, SOURCE, fetch)
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] == "Synced"

    manage.migrate_and_seed(migrated_db, update_existing=False)
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] == "Synced"
    manage.migrate_and_seed(migrated_db)
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] != "Synced"


def test_invalid_file_aborts_sync_without_writing(migrated_db):
    from recipes.validate import RecipeError

    manage.migrate_and_seed(migrated_db)
    before = recipe_titles(migrated_db)
    fetch = github(
        reviewed_files(
            **{
                "cast-iron-pizza-dough.yaml": changed_dough("Partial"),
                "broken.yaml": b"title: [unterminated\n",
            }
        )
    )

    with pytest.raises(RecipeError):
        manage.sync_recipes(migrated_db, SOURCE, fetch)
    assert recipe_titles(migrated_db) == before


def test_sync_skips_while_lifecycle_lock_is_held(migrated_db):
    from sqlalchemy import text

    manage.migrate_and_seed(migrated_db)
    before = recipe_titles(migrated_db)
    fetch = github(
        reviewed_files(**{"cast-iron-pizza-dough.yaml": changed_dough("Locked")})
    )
    with migrated_db.connect() as holder:
        holder.execute(
            text("SELECT pg_advisory_lock(:id)"), {"id": manage.MIGRATION_LOCK_ID}
        )
        try:
            assert not manage.sync_recipes(migrated_db, SOURCE, fetch)
        finally:
            holder.execute(
                text("SELECT pg_advisory_unlock(:id)"), {"id": manage.MIGRATION_LOCK_ID}
            )
    assert recipe_titles(migrated_db) == before


def test_sync_skips_when_schema_is_not_this_images_head(migrated_db):
    from sqlalchemy import text

    manage.migrate_and_seed(migrated_db)
    before = recipe_titles(migrated_db)
    with migrated_db.begin() as connection:
        connection.execute(text("UPDATE alembic_version SET version_num = 'future'"))
    fetch = github(
        reviewed_files(**{"cast-iron-pizza-dough.yaml": changed_dough("Old")})
    )

    assert not manage.sync_recipes(migrated_db, SOURCE, fetch)
    assert recipe_titles(migrated_db) == before
