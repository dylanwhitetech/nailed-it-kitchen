import json

import pytest

from recipes import bundle as b
from recipes.validate import RecipeError

VERSION = "recipes-20260101000000-abcdef0"
COMMIT = "abcdef0" + "1" * 33


@pytest.fixture(scope="module")
def recipes():
    return b.read_recipes()


def built(source, **changes):
    document = json.loads(b.build_bundle(source, version=VERSION, commit=COMMIT))
    document.update(changes)
    return json.dumps(document).encode()


def test_round_trip_is_deterministic_and_sorted(recipes):
    data = b.build_bundle(recipes, version=VERSION, commit=COMMIT)
    assert data == b.build_bundle(recipes, version=VERSION, commit=COMMIT)
    commit, loaded = b.load_bundle(data, version=VERSION)
    assert commit == COMMIT
    assert loaded == recipes
    assert [r["slug"] for r in loaded] == sorted(r["slug"] for r in loaded)


def test_content_hash_ignores_version_and_commit(recipes):
    first = json.loads(b.build_bundle(recipes, version=VERSION, commit=COMMIT))
    later = json.loads(
        b.build_bundle(
            recipes, version="recipes-20270101000000-1234567", commit="2" * 40
        )
    )
    assert first["content_sha256"] == later["content_sha256"]


@pytest.mark.parametrize(
    ("version", "commit"),
    [("v1.0.0", COMMIT), ("recipes-2026-abcdef0", COMMIT), (VERSION, "abcdef0")],
)
def test_build_rejects_malformed_version_or_commit(recipes, version, commit):
    with pytest.raises(ValueError):
        b.build_bundle(recipes, version=version, commit=commit)


def test_build_enforces_reader_byte_limit(recipes, monkeypatch):
    data = b.build_bundle(recipes, version=VERSION, commit=COMMIT)
    monkeypatch.setattr(b, "MAX_BUNDLE_BYTES", len(data))
    assert b.build_bundle(recipes, version=VERSION, commit=COMMIT) == data
    monkeypatch.setattr(b, "MAX_BUNDLE_BYTES", len(data) - 1)
    with pytest.raises(ValueError, match="larger"):
        b.build_bundle(recipes, version=VERSION, commit=COMMIT)


def test_read_rejects_an_invalid_file(tmp_path):
    (tmp_path / "broken.yaml").write_text("title: [unterminated\n", encoding="utf-8")
    with pytest.raises(RecipeError, match="broken.yaml"):
        b.read_recipes(tmp_path)


def test_load_rejects_another_version(recipes):
    data = b.build_bundle(recipes, version=VERSION, commit=COMMIT)
    with pytest.raises(RecipeError, match="version"):
        b.load_bundle(data, version="recipes-20260101000001-abcdef0")


def test_load_rejects_tampered_content(recipes):
    tampered = [dict(recipes[0], title="Changed"), *recipes[1:]]
    with pytest.raises(RecipeError, match="content_sha256"):
        b.load_bundle(built(recipes, recipes=tampered), version=VERSION)


def test_load_revalidates_every_recipe(recipes):
    invalid = [dict(recipes[0], ingredients=[]), *recipes[1:]]
    data = built(recipes, recipes=invalid, content_sha256=b.content_sha256(invalid))
    with pytest.raises(RecipeError, match=r"recipes\[0\]"):
        b.load_bundle(data, version=VERSION)


def test_load_rejects_duplicate_slugs(recipes):
    doubled = [recipes[0], recipes[0]]
    data = built(recipes, recipes=doubled, content_sha256=b.content_sha256(doubled))
    with pytest.raises(RecipeError, match="duplicate recipe slugs"):
        b.load_bundle(data, version=VERSION)


@pytest.mark.parametrize(
    "data",
    [
        b"\xff",
        b"[]",
        b'{"format": 1, "format": 1}',
        b'{"format": NaN}',
        json.dumps({"format": 1}).encode(),
    ],
)
def test_load_rejects_malformed_documents(data):
    with pytest.raises(RecipeError):
        b.load_bundle(data, version=VERSION)


def test_load_rejects_unknown_format_and_bad_commit(recipes):
    with pytest.raises(RecipeError, match="format"):
        b.load_bundle(built(recipes, format=2), version=VERSION)
    with pytest.raises(RecipeError, match="commit"):
        b.load_bundle(built(recipes, commit="main"), version=VERSION)


def test_load_rejects_oversized_bundles():
    with pytest.raises(RecipeError, match="larger"):
        b.load_bundle(b" " * (b.MAX_BUNDLE_BYTES + 1), version=VERSION)


def test_cli_writes_the_bundle(tmp_path, capsys):
    output = tmp_path / "dist" / b.ASSET_NAME
    assert (
        b.main(
            ["build", "--version", VERSION, "--commit", COMMIT, "--output", str(output)]
        )
        == 0
    )
    commit, _ = b.load_bundle(output.read_bytes(), version=VERSION)
    assert commit == COMMIT
    assert (
        capsys.readouterr().out.strip()
        == json.loads(output.read_bytes())["content_sha256"]
    )


def test_cli_fails_without_writing(tmp_path, capsys):
    output = tmp_path / b.ASSET_NAME
    assert (
        b.main(
            ["build", "--version", "v1", "--commit", COMMIT, "--output", str(output)]
        )
        == 1
    )
    assert not output.exists()
    assert "error:" in capsys.readouterr().err
