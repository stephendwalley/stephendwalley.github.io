# Minimal academic research blog

A custom Hugo site for research notes, deployed to GitHub Pages. The design is
deliberately small: serif typography, a narrow reading measure, no analytics,
and JavaScript only for equations and optional comments.

## First-time configuration

1. Rename the GitHub repository to `<your-github-username>.github.io`.
2. Update `baseURL`, `title`, `params.author`, and `params.links` in
   `hugo.yaml`.
3. In the repository, open **Settings > Pages** and set **Source** to
   **GitHub Actions**.
4. Push the `main` branch. The Pages workflow builds and deploys the site.

The workflow overrides `baseURL` with the URL supplied by GitHub Pages, so pull
request and production builds use the correct canonical path.

## Local development

Install the versions pinned by CI:

- Hugo Extended `0.163.1`
- Pandoc `3.10`
- Python `3.10` or newer

Then run:

```bash
make serve
```

The local site includes drafts and is served at `http://localhost:1313/`.
Use `make build` for a production build and `make test` for unit tests plus a
complete draft build.

The generated directories `.build/` and `public/` are ignored. Source posts
always live under `content/`.

## Writing a post

Create a page bundle:

```bash
make new SLUG=short-descriptive-title
```

This creates:

```text
content/posts/short-descriptive-title/
├── index.md
└── references.bib
```

Keep figures and other post-specific files in the same directory. Set
`draft: false` when the post is ready to publish.

### Citations

Use Pandoc citation keys in the Markdown body:

```markdown
Residual connections improve optimization [@he2016deep].
Several results can be cited together [@paperA; @paperB].
```

Add matching BibTeX records to the post's `references.bib`. During a build,
`scripts/preprocess.py` renders citations and a numbered reference list with
Pandoc citeproc. Missing bibliography files, unknown keys, and Pandoc warnings
fail the build.

Posts without `references.bib` remain ordinary Hugo Markdown. If a post does
not need references, delete the empty bibliography created by `make new`.

### Mathematics

Set `math: true` in the post front matter, then use TeX delimiters:

```markdown
Inline mathematics: \(p(y \mid x)\).

\[
\mathcal{L}(\theta) = \sum_i \ell(f_\theta(x_i), y_i).
\]
```

KaTeX is loaded only on pages with `math: true`.

### Code and figures

Fenced code blocks receive syntax highlighting:

````markdown
```python
loss.backward()
optimizer.step()
```
````

Reference a figure in the same page bundle with standard Markdown:

```markdown
![Validation accuracy over training.](accuracy.svg)
```

The alt text is also used as the visible caption. Add a Markdown image title
to supply a different caption.

## Enabling comments

Comments use [Giscus](https://giscus.app/) and GitHub Discussions:

1. Make the repository public and enable **Settings > Features > Discussions**.
2. Install the Giscus GitHub app for the repository.
3. Use `giscus.app` to select the repository and the `Announcements` category.
4. Copy the generated `data-repo-id` and `data-category-id` values into
   `params.giscus.repoId` and `params.giscus.categoryId` in `hugo.yaml`.
5. Confirm `params.giscus.repo` matches the final repository name.

Until both IDs are configured, post pages show a short setup message instead
of loading an invalid comments widget.

## Publishing behavior

- Pushes to `main` build and deploy the production site.
- Pull requests run tests, citation preprocessing, and both draft and
  production Hugo builds without deploying.
- Drafts are validated in CI but excluded from the deployed site.
- The site includes tag pages, section feeds, a homepage RSS feed,
  `sitemap.xml`, canonical URLs, Open Graph metadata, and `robots.txt`.
