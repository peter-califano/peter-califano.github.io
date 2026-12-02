# Peter Califano — Art Portfolio

A simple, static portfolio site for paintings and drawings. Plain HTML/CSS/JS,
no build step, no frameworks. Designed to be hosted for free on GitHub Pages.

## How it's organized

- `index.html` — the gallery page. Builds its grid from `artworks.json` at load time.
- `about.html` — bio and contact info.
- `artworks.json` — the single source of truth for every piece in the gallery.
- `images/` — web-size and thumbnail images, committed to the repo.
- `originals/` — full-resolution source files. **Not** committed (see `.gitignore`).
- `scripts/process_images.py` — resizes new originals into `images/` and stubs
  them into `artworks.json`.
- `scripts/make_placeholders.py` — one-off tool that generated the 5 placeholder
  gradient images currently in the gallery. You won't need to run this again.

## Running it locally

From the project root:

```
python -m http.server
```

Then open `http://localhost:8000` in a browser. (The gallery is loaded via
`fetch()`, so opening `index.html` directly as a `file://` URL won't work in
most browsers — you need a local server.)

## Adding new artwork

1. Drop the full-resolution image file(s) (JPG, PNG, etc.) into `originals/`.
2. Run the processing script:

   ```
   python scripts/process_images.py
   ```

   For each new image, it creates `images/<slug>.webp` (≈2000px long edge)
   and `images/<slug>-thumb.webp` (≈600px long edge), then prompts you in
   the terminal for the title, year, medium, size, description, and alt
   text. Press Enter on any prompt to skip it or accept the suggested
   default — you can always edit `artworks.json` by hand afterward to
   fix anything.
3. Commit `images/` and `artworks.json`. **Do not** commit `originals/` —
   it's gitignored on purpose so full-size files never get pushed.

Tip: if your camera/phone names files like `20261105_141601.jpg`, the
script will suggest that as the title verbatim unless you type a real one
at the prompt — so it's worth typing titles in rather than skipping.

To remove a piece, delete its entry from `artworks.json` and its two files
from `images/`.

### `artworks.json` field reference

| field         | required | notes                                      |
|---------------|----------|---------------------------------------------|
| `id`          | yes      | unique slug, also used as part of filenames |
| `title`       | yes      |                                              |
| `year`        | no       |                                              |
| `medium`      | no       | e.g. "Oil on canvas"                        |
| `size`        | no       | e.g. "24 x 30 in"                           |
| `image`       | yes      | path to the full web-size image             |
| `thumb`       | yes      | path to the thumbnail used in the grid      |
| `alt`         | yes      | alt text — used by the grid and lightbox    |
| `description` | no       | shown under the image in the lightbox       |

## Publishing to GitHub Pages

This repo is meant to be named `peter-califano.github.io` so it serves
directly from the root domain.

1. Create a new GitHub repo named exactly `peter-califano.github.io`.
2. Add it as a remote and push:

   ```
   git remote add origin https://github.com/peter-califano/peter-califano.github.io.git
   git branch -M main
   git push -u origin main
   ```

3. In the repo's **Settings → Pages**, under "Build and deployment", set
   **Source** to "Deploy from a branch", branch `main`, folder `/ (root)`.
   (User/organization site repos named `<username>.github.io` are usually
   served automatically once pushed, but double-check this setting.)
4. Wait a minute or two, then visit `https://peter-califano.github.io`.

Any time you push new commits to `main`, the live site updates automatically
within a minute or so.

## Connecting a custom domain with HTTPS

The domain `petercalifano.com` is registered (via Porkbun) and the repo
already has a `CNAME` file pointing at it.

1. At your registrar's DNS settings for `petercalifano.com`, add:
   - **Apex domain** (`petercalifano.com`): four `A` records pointing to
     GitHub Pages' IP addresses: `185.199.108.153`, `185.199.109.153`,
     `185.199.110.153`, `185.199.111.153` (double-check GitHub's current
     list in their Pages custom-domain docs before adding, in case it's
     changed).
   - **`www` subdomain**: a `CNAME` record pointing to
     `peter-califano.github.io`.
2. In the repo's **Settings → Pages → Custom domain**, enter `petercalifano.com`
   and save (if it isn't already set from the `CNAME` file).
3. Wait for DNS to propagate (can take a few minutes to a few hours).
4. Back in **Settings → Pages**, once GitHub verifies the domain, check
   **Enforce HTTPS**. It may take a little while to become available after
   DNS first resolves.
