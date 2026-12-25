# WhoHatesMe — Instagram Follower Manager

A local Instagram follower management tool that helps you compare your followers and following, identify accounts that don't follow you back, protect important accounts, and manage unfollowing.

The application provides web and desktop interfaces, both available in French.

## Features

- **Follower Comparison** — Compare your followers and following lists.
- **Non-Followers Detection** — Identify accounts that don't follow you back.
- **Account Protection** — Protect selected accounts from accidental removal.
- **Unfollow Management** — Select and unfollow accounts individually.
- **Local Data Storage** — Keep sessions and protected accounts on your device.
- **Web & Desktop Interfaces** — Choose how you want to use the application.

## Windows Installation

### Option 1: Download the Desktop Application

Download the latest Windows x64 executable:

[**Download WhoHateMe for Windows**](https://github.com/c0rvos/WhoHateMe--insta/releases/latest/download/WhoHateMe-Windows-x64.exe)

1. Download the executable.
2. Double-click `WhoHateMe-Windows-x64.exe`.
3. Start using the application.

No Python, Git, or additional installation is required.

**Note:** The executable is unsigned, so Windows SmartScreen may display a security warning.

### Option 2: Run the Web Application

Requirements:
- Python 3.12 or newer
- Git

Clone the repository:

```bash
git clone https://github.com/c0rvos/WhoHateMe--insta.git
cd WhoHateMe--insta
```

Install dependencies:

```bash
pip install .
```

Start the application:

```bash
python -m whohateme
```

Open your browser:

[http://127.0.0.1:8000](http://127.0.0.1:8000)

To stop the server, press `Ctrl+C` in the terminal.

## Desktop Application (Manual Installation)

To run the desktop interface directly from Python, install the desktop dependencies:

```bash
pip install ".[desktop]"
```

Then launch it:

```bash
python -m whohateme
```

*The desktop launcher command depends on the project's configured entry points. Make sure the desktop entry point is configured separately if it differs from the web application.*

## Privacy & Local Data

WhoHateMe is designed for local use.

- The web server listens exclusively on `127.0.0.1`.
- Sessions and protected accounts are stored locally.
- Application data is stored in:
  - Windows: `%USERPROFILE%\.whohateme\`
  - Linux/macOS: `~/.whohateme/`
- Session files contain sensitive credentials. Never share them or commit them to Git.
- You can change the storage location using the `WHOHATEME_DATA_DIR` environment variable.

### Changing the Server Port

If port `8000` is already in use, add the following to:

`~/.whohateme/.env`

```env
API_PORT=8001
```

Restart the application and access:

[http://127.0.0.1:8001](http://127.0.0.1:8001)

## Security Notice

WhoHateMe uses an unofficial Instagram client.

Instagram may reject login attempts or restrict accounts that use automated interactions.

For safer usage:

- Only use your own Instagram account.
- Review accounts carefully before unfollowing.
- Avoid excessive automated actions.
- Never share your session files.
- Complete additional verification through Instagram's official application when requested.
- Follow Instagram's Terms of Use.

Use this application at your own risk.

## Development

To contribute or modify the project:

```bash
git clone https://github.com/c0rvos/WhoHateMe--insta.git
cd WhoHateMe--insta
pip install -e .
```

For desktop development:

```bash
pip install -e ".[desktop]"
```

Run the application using the appropriate configured entry point.

## License

See the repository for license information.
