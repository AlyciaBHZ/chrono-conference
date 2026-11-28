"""Source scopes of the existing film constructor, without loading build dependencies.

Directories end in '/'; exclusions use the same label fragments as buildcache.Inputs.
Keep file order: video_unit's key interleaves generated values and extra files.
These scopes describe the supported self-contained classic scripts, not arbitrary
network/filesystem reads performed by custom scripts.
"""

ENGINE_LANGUAGES = ("zh", "en")
MUSIC_SOURCE = "music/score.mp3"


def video_files(where, *, theme="theme/film", tokens="theme/generated/tokens.mjs",
                implementation="tools/tbook/film.py", asset_files=None, has_music=True):
    """Describe change detection scopes or use the actual sources when hashing a build."""
    assets = f"{where}/assets/"
    score = f"{where}/{MUSIC_SOURCE}"
    music_files = ((score, ()),) if has_music else ()
    if asset_files is None:
        asset_files = (assets,)
    return (
        (where + "/", (f"/{where}/poster.jpg", f"/{where}/README.md", f"/{where}/out/", f"/{assets}", f"/{score}")),
        *((name, ()) for name in asset_files),
        *music_files,
        (theme.rstrip("/") + "/", ("/theme/film/site/",)),
        (tokens, ()),
        (implementation, ()),
    )


def procedural_parts(parts):
    """Preserve cache keys across the prerecorded score change for procedural films."""
    return [(label, _PROCEDURAL_DIGESTS.get((label, digest), digest)) for label, digest in parts]


# These exact source revisions add prerecorded support without changing procedural output.
# Later edits must hash normally so they still invalidate the cache.
_PROCEDURAL_DIGESTS = {
    ("tools/tbook/film.py", "a0c4e9bc0b8666cc7cd1ac067c2f58ff4b049d0fb4815de97543a577efa09cde"):
        "bfbd3e93f6ef77534cf813f25b89788c3dda20c3b866eba20518fd92f6deec23",
    ("theme/film/music.py", "71379cbf2860a7763f63963423f19ebd6d530fe86f4dae34ccb5077a5266d0a3"):
        "36c2da9ee7a93ab606c4487de3f3e32dbf62be7d23cea1fa5433f861932c9b9d",
}


def extra_files(scripts, solid, *, core="theme/viz/solid-core.js", vendor="theme/viz/vendor"):
    return tuple((p, ()) for p in scripts) + (
        ((core, ()), (vendor.rstrip("/") + "/", ())) if solid else ()
    )


def engine_sources(book):
    """Provenance of engine_data/_npm_packages, including optional absent overrides.

    Provenance is for change impact; video_unit continues hashing the generated
    values, so unrelated keys in these source files do not alter its output key.
    """
    return (f"books/{book}/book.toml", "trureturing.lock.json", "package-lock.json",
            *(f"{base}/{lang}.toml" for base in ("theme/i18n", "i18n") for lang in ENGINE_LANGUAGES))
