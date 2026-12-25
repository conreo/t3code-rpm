# T3 Code RPM / Fedora COPR Packaging

Unofficial community Fedora COPR packaging for [T3 Code](https://github.com/pingdotgg/t3code) (`t3code` stable and `t3code-nightly`), automatically tracking upstream GitHub releases for **`x86_64`** and **`aarch64`**.

## Install on Fedora

```bash
sudo dnf copr enable ramdomme/t3code
sudo dnf install t3code
```

For nightly builds (conflicts with `t3code`):

```bash
sudo dnf copr enable ramdomme/t3code
sudo dnf install t3code-nightly
```

### Optional: hard-lock telemetry off (`t3code-policy-no-telemetry`)

Install the optional `noarch` managed-policy package (works with both `t3code` and `t3code-nightly`):

```bash
sudo dnf install t3code-policy-no-telemetry
```

This installs `/etc/t3code/policy.json` (`limits.telemetry = false`, `limits.updates.mode = "off"`), which overrides UI settings and environment variables to hard-disable product analytics, Axiom relay tracing, agent feedback delivery, and background update checks.

## Packaging highlights

- **SHA-256 verified** against upstream GitHub release asset digests before extracting
- **Multi-arch**: `x86_64` and `aarch64`
- **Package-managed updates**: writes `/opt/<name>/resources/package-type` = `rpm` so T3 Code defers updates to `dnf`
- **Clean agent shell environment**: exports `APPDIR` in `/usr/bin/t3code` so bundled AppImage libraries are scrubbed from agent subshells
- **Desktop integration**: reverse-DNS `.desktop` ID (`com.t3tools.t3code.desktop`), AppStream `metainfo.xml`, `desktop-file-validate`, and proper `4755` `chrome-sandbox` permissions
- **Automated updates**: GitHub Actions checks upstream releases every 2 hours and triggers per-package COPR rebuilds only when a channel changes

## Disclaimer

This is an unofficial community packaging repository and is not affiliated with or endorsed by Ping Labs / T3 Tools. Upstream source code and releases live at https://github.com/pingdotgg/t3code.
