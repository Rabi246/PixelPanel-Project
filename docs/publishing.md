# Publication and privacy review

[README](../README.md)

This folder is ready to become a GitHub repository; no repository has been created or pushed on your behalf.

Before publishing, read the hardware guide and confirm the remaining factual details: the panel's exact shipped revision, the wall charger's output rating, and any measurements of the battery supply. The builder identified the panel as the Waveshare P2.5 64×64 Amazon listing; rear-board P3 markings are documented separately. Those unknowns are clearly labeled in the current documentation. The builder confirmed the E-to-8 solder bridge, the unused GPIO4–GPIO18 modification, the power arrangement, permission to include photos, and the Pi 5-only scope.

The repository contains source, a geometric demo, setup helpers, and the approved photos. It excludes filled credentials, token caches, uploads, virtual environments, personal home paths, and network names. Review all files you add later, including image metadata, screenshots, logs, and generated archives. `.gitignore` does not protect a secret that was already committed.

To publish with Git, first create an empty repository on GitHub. In the extracted project folder:

```bash
git init
git add .
git diff --cached --stat
git diff --cached -- . ':!docs/photos/*'
git commit -m "Document Raspberry Pi 5 matrix build and applications"
git branch -M main
git remote add origin YOUR_NEW_REPOSITORY_URL
git push -u origin main
```

Set your own Git identity locally if Git asks; no name or email is prescribed by this project. Replace the remote placeholder with your new repository's URL. Inspect staged content before committing. A web upload to an empty repository is another option; retain hidden configuration files such as `.gitignore` and `.github/workflows/checks.yml`.

The builder selected the MIT license for original code and documentation and allowed photo reuse with credit. Photos use [CC BY 4.0](../LICENSE-PHOTOS.md), with project-level credit rather than a personal name. See [LICENSE](../LICENSE) and [NOTICE](../NOTICE.md). The upstream Spotify application and dependencies keep their own terms.

For a useful first release, run the [hardware acceptance list](verification.md#on-pi-acceptance-checks) and add the actual version information and supply measurements. Keep that information generic enough that it does not identify your private account or network.
