"""Recipe sync from a published, versioned recipe bundle, without an app release."""

import hashlib
import json

import pytest

from backend.app import manage
from backend.app.recipe_sync import (
    API_URL,
    DOWNLOAD_URL,
    RecipeSyncError,
    SyncSource,
    download_bundle,
)
from recipes.bundle import ASSET_NAME, build_bundle, read_recipes
from recipes.validate import RecipeError

SOURCE = SyncSource("owner/repo")
COMMIT = "a" * 40
VERSION = "recipes-20260101000000-aaaaaaa"
RELEASES = f"{API_URL}/repos/owner/repo/releases?per_page=100"


def asset_url(version: str) -> str:
    return f"{DOWNLOAD_URL}/owner/repo/releases/download/{version}/{ASSET_NAME}"


def bundle_bytes(recipes=None, version: str = VERSION) -> bytes:
    return build_bundle(
        read_recipes() if recipes is None else recipes, version=version, commit=COMMIT
    )


def release(version: str = VERSION, data: bytes | None = None, **changes) -> dict:
    digest = f"sha256:{hashlib.sha256(data or b'').hexdigest()}"
    return {
        "tag_name": version,
        "draft": False,
        "assets": [{"name": ASSET_NAME, "digest": digest}],
        **changes,
    }


def github(releases: list, assets: dict[str, bytes]):
    """Return a fake fetch serving a release listing and its assets."""
    responses = {RELEASES: json.dumps(releases).encode()}
    responses.update({asset_url(v): data for v, data in assets.items()})
    requested = []

    def fetch(url, accept, limit):
        requested.append(url)
        body = responses[url]
        if len(body) > limit:
            raise RecipeSyncError("too large")
        return body

    fetch.requested = requested
    return fetch


def published(recipes=None, version: str = VERSION):
    data = bundle_bytes(recipes, version)
    return github([release(version, data)], {version: data})


def test_downloads_the_newest_recipe_release_only():
    newer = "recipes-20260102000000-bbbbbbb"
    old, new = bundle_bytes(), bundle_bytes(version=newer)
    fetch = github(
        [
            release(VERSION, old),
            {"tag_name": "v9.9.9", "draft": False, "assets": []},
            release("recipes-20990101000000-ccccccc", new, draft=True),
            release(newer, new),
        ],
        {VERSION: old, newer: new},
    )

    result = download_bundle(SOURCE, fetch)

    assert (result.version, result.commit) == (newer, COMMIT)
    assert result.recipes == read_recipes()
    assert fetch.requested == [RELEASES, asset_url(newer)]


@pytest.mark.parametrize(
    "releases",
    [
        {"message": "Not Found"},
        [],
        [{"tag_name": "v1.0.0", "draft": False, "assets": []}],
        [release(assets=[])],
        [release(assets=[{"name": ASSET_NAME, "digest": None}])],
        [release(assets=[{"name": ASSET_NAME, "digest": "sha256:short"}])],
    ],
)
def test_rejects_missing_or_unverifiable_releases(releases):
    with pytest.raises(RecipeSyncError):
        download_bundle(SOURCE, github(releases, {VERSION: bundle_bytes()}))


def test_rejects_an_asset_that_does_not_match_its_digest():
    data = bundle_bytes()
    fetch = github([release(VERSION, data)], {VERSION: data + b" "})
    with pytest.raises(RecipeSyncError, match="digest"):
        download_bundle(SOURCE, fetch)


def test_rejects_a_bundle_published_under_another_tag():
    data = bundle_bytes(version="recipes-20250101000000-aaaaaaa")
    with pytest.raises(RecipeError, match="version"):
        download_bundle(SOURCE, github([release(VERSION, data)], {VERSION: data}))


@pytest.mark.parametrize("repository", ["", "owner", "owner/repo/extra", "../repo"])
def test_source_rejects_unsafe_configuration(monkeypatch, repository):
    monkeypatch.setenv("RECIPE_SYNC_REPOSITORY", repository)
    with pytest.raises(ValueError):
        SyncSource.from_environment()


def recipe_titles(engine):
    from sqlalchemy import text

    with engine.connect() as connection:
        return dict(connection.execute(text("SELECT slug, title FROM recipes")).all())


def retitled(title: str) -> list[dict]:
    return [
        {**r, "title": title} if r["slug"] == "cast-iron-pizza-dough" else r
        for r in read_recipes()
    ]


def test_sync_updates_content_and_keep_mode_release_does_not_revert(migrated_db):
    manage.migrate_and_seed(migrated_db)

    assert manage.sync_recipes(migrated_db, SOURCE, published(retitled("Synced")))
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] == "Synced"

    manage.migrate_and_seed(migrated_db, update_existing=False)
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] == "Synced"
    manage.migrate_and_seed(migrated_db)
    assert recipe_titles(migrated_db)["cast-iron-pizza-dough"] != "Synced"


def test_invalid_bundle_aborts_sync_without_writing(migrated_db):
    manage.migrate_and_seed(migrated_db)
    before = recipe_titles(migrated_db)
    recipes = retitled("Partial")
    recipes[1] = {**recipes[1], "ingredients": []}

    with pytest.raises(RecipeError):
        manage.sync_recipes(migrated_db, SOURCE, published(recipes))
    assert recipe_titles(migrated_db) == before


def test_sync_skips_while_lifecycle_lock_is_held(migrated_db):
    from sqlalchemy import text

    manage.migrate_and_seed(migrated_db)
    before = recipe_titles(migrated_db)
    with migrated_db.connect() as holder:
        holder.execute(
            text("SELECT pg_advisory_lock(:id)"), {"id": manage.MIGRATION_LOCK_ID}
        )
        try:
            assert not manage.sync_recipes(
                migrated_db, SOURCE, published(retitled("Locked"))
            )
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

    assert not manage.sync_recipes(migrated_db, SOURCE, published(retitled("Old")))
    assert recipe_titles(migrated_db) == before
