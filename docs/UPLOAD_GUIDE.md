# Uploading to GitHub and obtaining a DOI

1. Check `LICENSE`, `LICENSE-DATA.md` and `CITATION.cff`: author list, order, ORCID iDs and license choice.
2. On github.com choose **New repository**, name it `goal-drift-monitoring`, and leave it empty (no README, license or .gitignore).
3. In this folder run:

```bash
git init -b main
git add .
git commit -m "Data, code and results, version 1.0.0"
git remote add origin https://github.com/YOUR-USERNAME/goal-drift-monitoring.git
git push -u origin main
```

Without the command line: open the empty repository, choose **uploading an existing file**, and drag in the contents of this folder. Folders whose names start with a dot, such as `.github`, may be hidden on the computer and must be included for the automatic tests to run.

4. Open the **Actions** tab and confirm that the tests pass.
5. For a citable DOI, sign in to zenodo.org with GitHub, switch this repository on, then create release `v1.0.0` on GitHub.
6. Put the DOI in the data availability statement of the manuscript, in `CITATION.cff` and in `README.md`.

If the manuscript should stay confidential until acceptance, keep the repository private and give the editor access.
