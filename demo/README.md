# Calyx demo page

`index.html` is the six-stage Redis walkthrough. It has no build step. Open it in a browser, or publish this folder with GitHub Pages.

`sample/index.html` is the UI page the offline demo generates from the same fixtures, including the Learned section. Regenerate both copies:

```bash
make demo-sample
```

The other copy lives at `examples/demo-walkthrough/ui/index.html` for people reading the repo.

## GitHub Pages

`.github/workflows/pages.yml` publishes this `demo/` directory when it changes on `main`. In the repository settings, set Pages to **GitHub Actions**. The site root is `index.html`. The generated UI is `sample/index.html`.

From a clone, the same story with a real project and a real report is:

```bash
bash tooling/calyx-demo.sh
```
