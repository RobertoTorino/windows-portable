<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

<span class="page-icon">:material-github:</span>

# GitHub settings

Some settings of the repository are not in its files. This chapter lists the ones the suite needs. With it, you can
set them again. They are under **Settings** of the [repository](https://github.com/RobertoTorino/windows-portable),
which only the owner sees.

## The repository

The repository is public. That is what makes GitHub Pages, the Windows machines of CI and the code scanning free.

| Setting | Value |
|---|---|
| Default branch | `main` |
| Issues | On. The upstream review writes in one, and users report there |
| Pages, Source | GitHub Actions |
| Environment `github-pages` | Deploys from `main` only |

`.github/workflows/docs.yml` publishes [this wiki](https://robertotorino.github.io/windows-portable/) on every push to
`main`.

## Actions

Under **Settings**, **Actions**, **General**:

| Setting | Value |
|---|---|
| Actions permissions | Allow all actions |
| Workflow permissions | Read repository contents |
| Allow GitHub Actions to create and approve pull requests | Off |

A workflow that needs more asks for it in its own file. `release.yml` may write, for the releases and the commit with
the pins. A rule that protects `main` must let that commit through, and the owner's own push.

No workflow needs a secret of ours. Each uses the token that GitHub gives a run.

## Code scanning

CodeQL is GitHub's own search for security mistakes in code. It is free for a public repository, and needs no GitHub
App. `.github/workflows/codeql.yml` runs it on a push to `main` or a pull request that changes code, and every Monday.
In a private repository it costs money, so the job then skips itself.

| Setting | Value |
|---|---|
| Advanced Security, CodeQL analysis | **Default setup** stays off. The workflow is the setup, and GitHub refuses its results when both are on |

It reads four languages:

| Language | What it reads |
|---|---|
| Python | The portal, the apps, core, the tools and the development apps |
| Rust | Remote Play's native core |
| C | Remote Play's video decoder, compiled for the scan |
| GitHub Actions | The workflows |

CodeQL does not know PowerShell, so the installers are not scanned. Their tests are the check there.

- `.github/codeql/codeql-config.yml` says which rules run, and which are left out and why.
- `.github/codeql/extensions/` tells CodeQL which of our functions read something from outside, such as the network.

### Read the findings

The findings are on the **Security** tab, under **Code scanning**. Only someone who can write to the repository sees
them. A finding does not stop a release, because a release waits for CI alone.

1. Open the finding and follow its path, from what comes in to where it is used.
2. Fix a real one in the code. The next scan closes it.
3. Dismiss a false alarm, and write the reason. It then stays closed.

## Secrets in the code

**Secret scanning** and **Push protection** are on, under **Advanced Security**. GitHub refuses a push that holds a
key it knows. Take the key out of the commit. A key that was public for a moment is no longer secret, so make a new
one.

## GitHub from a terminal

Nexus Release Tool and `tools/check-release.ps1` use the GitHub CLI. Sign in once, and check it:

```powershell
gh auth login
gh auth status
```

GitHub answers a limited number of questions an hour, and far fewer without the sign-in. Nexus Release Tool shows what
is left.
