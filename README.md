# 苍宇遐思 · Rhapsody of the Universe

The blog that lived at eagle.lamost.org (2007–2023), rebuilt as a static
[Hugo](https://gohugo.io/) site. It is published by GitHub Actions to GitHub
Pages and edited in the browser with [Pages CMS](https://pagescms.org/).

- 143 posts, 4 pages, 13 photo albums (160 photos), 267 old comments (read-only)
- Old addresses still work: `/2012/05/post-name/`, `/相册-photos/在冰岛-iceland/`, `/category/…`, `/tag/…`
- Search (Chinese and English), RSS at `/index.xml`, math with MathJax

## Writing a post

1. Go to <https://app.pagescms.org> and sign in with GitHub.
   The first time, install the Pages CMS GitHub App for the `yangcht/blog` repository.
2. Open **文章 Posts → Add an entry**. Fill in the title (the date defaults to now) and write.
   Photos dragged into the editor are stored in `static/images/`.
3. **Save.** About two minutes later the post is live. Progress is under the repository's **Actions** tab.

Tips:

- **URL:** leave it empty to use the title, or type something like `aurora-night` → `/2026/12/aurora-night/`.
- **Draft:** tick it to keep a post off the site while you work on it.
  The repository is public, so drafts can still be read on GitHub.
- **Math:** write `$E=mc^2$` inline or `$$ … $$` on lines of their own; `\begin{equation} … \end{equation}`
  inside `$$` gets a number. Tick **Math** so formulas also render in the home-page excerpt.
  For formula-heavy posts, switch the editor to **Source** mode.
- **Albums:** under **相册 Albums** you can change titles, descriptions, captions and the order of photos.
  To add photos or a new album, put the images in `content/相册-photos/<album>/`, list them under
  `photos:` in that album's `index.md`, and commit (or ask Claude to do it).
- Prices in a post such as `$5 … $10` would be read as math; write `\$5` instead.

## Previewing on your laptop

```sh
brew install hugo          # 0.170 or newer
hugo server                # http://localhost:1313/blog/
```

Search only works on the published site, because its index is built during deployment.

## Address

The site is published at `https://www.cyang.pro/blog/`. To move it to `blog.cyang.pro`:

1. At your DNS provider, add `CNAME  blog  →  yangcht.github.io`.
2. In this repository, go to **Settings → Pages → Custom domain**, enter `blog.cyang.pro`, save, and tick **Enforce HTTPS** once it is offered.

No code changes are needed, because the build takes its address from the Pages settings.

## How the site was made

`tools/import/` turned the 2023 cPanel backup into this site, which happens once.
`extract.py` takes only the database dump and image, PDF and text files from the
backup (the old site was compromised in 2015, so no PHP or other files are copied).
`run.py` writes the posts, pages, albums, comments and uploads. Commenters' email and IP
addresses are not kept.

**Do not re-run the import** after the site has been edited: it regenerates `content/`
from the 2023 backup and would overwrite newer posts.

Checks, run from the repository root:

```sh
python -m pytest tools/import          # importer
python -m pytest tools/site_tests      # builds the site under /blog/ and checks it
```

`tools/site_tests` records the state right after the migration (for example, 143 posts in the archive),
so some counts there will change as you write.
