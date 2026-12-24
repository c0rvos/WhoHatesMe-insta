# WhoHateMe — Instagram Follower Manager

A local app for comparing your Instagram followers and following, protecting accounts from removal, and unfollowing selected accounts. The web and desktop interfaces are in French.

## Run from your terminal — no clone or manual download

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Git](https://git-scm.com/). Once this code is pushed to GitHub, run this from any directory in PowerShell, Bash, or Zsh:

```sh
uvx --python 3.12 --from 'git+https://github.com/c0rvos/WhoHateMe--insta.git@main' whohateme
```

Open **http://127.0.0.1:8000**. Press **Ctrl+C** in the terminal to stop the server. `uvx` fetches and caches the app, Python if needed, and its dependencies on the first run. To fetch the latest version from `main`, add `--refresh` after `uvx`.

Prefer a desktop window? Run this instead (requires a graphical session and Tk):

```sh
uvx --python 3.12 --from 'whohateme[desktop] @ git+https://github.com/c0rvos/WhoHateMe--insta.git@main' whohateme-desktop
```

## Local data and privacy

- The web server listens only on `127.0.0.1`. It is for personal use; do not publish the API or expose it through a tunnel.
- Sessions and protected accounts are saved in `~/.whohateme/` (`%USERPROFILE%\.whohateme\` on Windows), not in the app checkout or cache. Session files contain credentials: keep them private and never commit them.
- Set `WHOHATEME_DATA_DIR` in your terminal to use a different directory. For an existing local install, you can move `sessions/` and `instagram_exceptions.json` from the old `data/` folder to the new location while the app is stopped.
- If port 8000 is taken, add `API_PORT=8001` to `~/.whohateme/.env` (create the file if needed), restart the app, and open `http://127.0.0.1:8001`.

This app uses an unofficial Instagram client. Instagram can reject sign-ins or restrict accounts that use automation. Use it only with your own account, review selections before unfollowing, and follow Instagram’s terms. If Instagram asks for additional verification, use the official app.

## Develop from a checkout

From the repository root:

```sh
uv run --python 3.12 whohateme
uv run --python 3.12 --extra desktop whohateme-desktop
```

See [developer notes](instagram-manager/README.md) for the project layout and verification commands.
