# Sea Codes profile setup

1. Upload the contents of this folder to the root of `Reza-Bakhshzaei/Reza-Bakhshzaei`, keeping the `.github` folder.
2. Commit the files to the repository's default branch.
3. Open the repository's **Actions** tab and run **Update public projects** once using **Run workflow**.
4. The workflow also runs every 6 hours and commits README changes only when the public repository list changes.

The updater lists **all public repositories owned by `Reza-Bakhshzaei`**, including forks and archived repositories. It excludes only the profile README repository itself. Forked and archived repositories are marked in the list.

The built-in `GITHUB_TOKEN` is used with `contents: write` permission to update the README. If repository policy blocks write access, enable **Settings → Actions → General → Workflow permissions → Read and write permissions**.

## How newly created repositories appear

GitHub Actions cannot automatically receive a creation event from every unrelated repository using only this profile repository's workflow. The scheduled workflow checks every six hours, so a newly created public repository appears on the next run; you can also run the workflow manually at any time.
