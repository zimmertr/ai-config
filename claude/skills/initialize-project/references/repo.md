# The repository

## Files

1. `LICENSE`, from the interview's choice. Ask before creating the repo.
   The repo itself starts from `zimmertr/yggdrasil-repo-template`, which holds
   the `pr-title` and `lint` callers and `.github/renovate.json` (see Settings).
2. `.gitignore` for the language and tooling, and `.dockerignore` beside the
   `Dockerfile`.
3. `README.md`. The maintainer owns it: it is written in the maintainer's
   voice, kept true in every PR, and never restructured, rewritten or given
   badges, banners or AI-flavoured prose. Detail lives in `docs/`, and the
   README points to it. It starts from these sections, with the words left
   to the maintainer: Summary, How It Works, Quick Start, the docs table,
   Support and License. Anything longer than a paragraph goes in `docs/`.
   The project's icon (item 9) sits above the first section. It is the
   project's mark, not a banner, and the only image the README starts with.
4. No `SECURITY.md` of its own. The owner's `.github` repo serves one to
   every repo, from the single copy in zimmertr/yggdrasil's
   `community-health-files/` (its record 0041). See
   [security.md](security.md).
5. No `CONTRIBUTING.md` of its own. The owner's `.github` repo serves one
   too, from the same folder (yggdrasil's record 0055). A repo writes its
   own only when it has a process the shared one can't describe, and then
   the file is complete in itself: GitHub shows it in place of the shared
   one.
6. `NOTICES.md`, when third parties need credit: the data providers, and the
   software bundled in the shipped image, each with its license. A test
   holds it to the manifests (see [docs.md](docs.md), License notices).
7. No `.github/ISSUE_TEMPLATE/` of its own: the bug and proposal templates
   come from the owner's `.github` repo too. Any template in the repo hides
   all of the shared ones. The repo's area labels go in its `CLAUDE.md`
   Issues section.
8. `CLAUDE.md` (see [docs.md](docs.md)).
9. The project's icon: one hand-drawn SVG, `viewBox="0 0 32 32"`, a
   rounded tile (`rx="8"`) in the project's main colour with a white glyph.
   To choose it, draw ten options on a Design canvas Artifact, each at
   112 px, and at 32 px and 16 px on light and dark backgrounds, with any
   mark the UI lays over it (such as a status dot on the favicon) in
   place, and let the maintainer pick. Every option still reads at 16 px,
   and no two of its parts touch or overlap. That one file is the single
   source: the README shows it at the top
   (`<img src="..." alt="" width="96">`), a UI serves
   it as its favicon and header mark. It lives where the app serves it, or
   in `docs/images/` when nothing does.

   Any lettering in an icon is set in Barlow Semi Condensed 700, the font
   every social preview sets the repo's name in (item 10), so an icon and
   its preview always share one typeface. Convert the letters to outlines:
   an SVG shown as an image can't load a font.

   A chart repo (`<app>-helm`) gets no drawing of its own. Its icon is the
   app's icon inside the Kubernetes heptagon, so a chart always reads as
   its app, packaged. In the same `viewBox="0 0 32 32"`:
   - The tile (`rx="8"`) is a darker shade of the app's main colour.
   - The heptagon is regular, with one point up and its bounding box
     centred on the tile:
     `M16 4.98L25.07 9.35 27.31 19.16 21.03 27.03H10.97L4.69 19.16 6.93 9.35z`.
     It has a white stroke (`stroke-width="2.2"`, round joins) and is
     filled with the app's main colour.
   - The app's glyph goes inside without its tile, scaled to fit a 14 by 14
     box (0.58 of its drawn size for a glyph that fills its tile), with its
     bounding box centred on `16, 16.3`. Centre it both ways: a glyph that
     sits low in its own tile must not sit low in the heptagon.
   - An app whose icon is a picture gives the chart its subject alone, cut
     out of the picture and never redrawn: Bluebird's chart shows the bird,
     not the sky, sun and peaks around it. The heptagon is then filled with
     the colour the subject sat on.

   The chart's `icon:` is the raw.githubusercontent.com URL of that file in
   the chart repo, at `docs/images/icon.svg`.
10. The social preview: `docs/social-preview.png`, 1280x640, with the HTML
    it is drawn from committed beside it as `docs/social-preview.html`, so
    anyone can draw it again. Every repo's preview has the same layout.
    Start from [`templates/social-preview.html`](../templates/social-preview.html)
    and change only what its comment names:
    - The icon is 320 px square with an 80 px corner radius and a soft
      shadow, 96 px from the left and centred top to bottom. The page
      loads the repo's one icon file, never a copy.
    - The repo's name is in Barlow Semi Condensed 700 at 92 px. A name too
      long for one line comes down 2 px at a time until it fits the 716 px
      beside the icon.
    - The description sits under it in Barlow 400: 34 px up to 60
      characters, 31 px up to 100 and 28 px beyond. It is the repo's
      GitHub description word for word, as set in its yggdrasil file (see
      Settings).
    - The ground is the project's main colour mixed 16% into `#0d1117`. A
      chart repo's preview uses its heptagon icon and its app's colour.

    Render it in Docker, never on the workstation, from the repo's root:
    `docker run --rm -u 0 -v "$PWD":/work zenika/alpine-chrome --no-sandbox --disable-gpu --hide-scrollbars --virtual-time-budget=5000 --window-size=1280,640 --screenshot=/work/docs/social-preview.png file:///work/docs/social-preview.html`.
    The template loads the two fonts from Google Fonts, so the render needs
    the network. A project that ships Barlow itself points the page at its
    own font files instead.
    A PR that changes the icon or the description draws it again in the
    same PR. GitHub has no API, and the Terraform provider no setting, that
    uploads it, so the maintainer uploads it by hand under Settings, Social
    preview, once the repo exists and again after every change.

    The description is read by strangers, on a card anyone can share, so
    write it for a reader who doesn't know the maintainer: never "my" or
    "I". A personal repo names its owner instead ("TJ's dotfiles for zsh,
    Vim and Git"), and no description ends in a full stop.

    A private repo skips this item. GitHub shows no Social preview setting
    for one, so there is nowhere to upload the image. Draw it when the repo
    goes public.

## Settings

The repo is created by one yggdrasil PR that adds `repos/<owner>/<name>.yml`
(yggdrasil's [`docs/USAGE.md`](https://github.com/zimmertr/yggdrasil/blob/main/docs/USAGE.md),
"A new repo"). The file holds only what differs from the defaults: the
description, and `required_checks`. The merge creates the repo from the
template, with every setting below, the rulesets and the security settings.
Change a setting there, never by hand. The social preview (item 10) is the
one exception, because nothing but the web UI can set it.

11. Squash merge only, with the PR title as the commit title and the PR body
    as the message. No merge commits, no rebase merges.
12. Auto-merge allowed, head branches deleted on merge, the "Update branch"
    button on, and the wiki off.
13. Branch protection, dependency updates and scanning as in
    [security.md](security.md).

## Branching

14. Trunk-based development: short-lived branches off main, each merged
    through one PR. One PR per feature or change, even a large one, and
    fewer, larger PRs over many small ones.
15. A PR's title is `type(scope): summary`, because it picks the release
    version (see [cicd.md](cicd.md)).

## Issues

16. GitHub Issues track every bug, feature and task. File each with the
    `create-issue` skill, which sets the format and the labels: one priority
    (`P1` to `P3`), one type, every area that applies, and the session's
    label.
17. The repo's CLAUDE.md has an "Issues" section that `create-issue` reads:
    who the plain-language reader is, the repo's CI gates, the constraints an
    implementer must know, and the area labels.
