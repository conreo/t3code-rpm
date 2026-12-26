%global channel stable
%global upstream_version 0.1.18
%global asset_x86_64 T3-Code-x86_64.AppImage
%global sha256_x86_64 763559cd32832d1b64bbe29feecfdacb300a4bc51b1a2794e177c458f1c1f68c
%global asset_aarch64 T3-Code-arm64.AppImage
%global sha256_aarch64 e665236e114e9917ac4be5b6b85ee13cc889b50e05fa5e62dda6b0d0f36e4dea

%global pkgname t3code
%global desktop_id com.t3tools.t3code
%global display_name T3 Code
%global summary_text Desktop control surface for local coding agents

# Repackages the prebuilt AppImage: Electron payload is already stripped and bundles its own libs.
%global debug_package %{nil}
%global __os_install_post %{nil}
%global _build_id_links none
%global _binary_payload w2.zstdio
AutoReqProv: no

Name:           %{pkgname}
Version:        0.1.18
Release:        1%{?dist}
Summary:        %{summary_text}
License:        MIT
URL:            https://github.com/pingdotgg/t3code
Source0:        %{url}/releases/download/v%{upstream_version}/%{asset_x86_64}#/%{name}-%{upstream_version}-x86_64.AppImage
Source1:        %{url}/releases/download/v%{upstream_version}/%{asset_aarch64}#/%{name}-%{upstream_version}-aarch64.AppImage
Source2:        https://raw.githubusercontent.com/pingdotgg/t3code/v%{upstream_version}/LICENSE#/%{name}-%{upstream_version}-LICENSE
Source3:        https://raw.githubusercontent.com/pingdotgg/t3code/v%{upstream_version}/apps/desktop/resources/linux/com.t3tools.t3code.metainfo.xml#/%{name}-%{upstream_version}-metainfo.xml
ExclusiveArch:  x86_64 aarch64

BuildRequires:  appstream
BuildRequires:  desktop-file-utils
Requires:       alsa-lib
Requires:       at-spi2-core
Requires:       cups-libs
Requires:       gtk3
Requires:       hicolor-icon-theme
Requires:       libdrm
Requires:       libnotify
Requires:       libsecret
Requires:       libXtst
Requires:       libxkbcommon
Requires:       mesa-libgbm
Requires:       nss
Requires:       xdg-utils

%description
T3 Code is an open-source desktop app for coding agents. Work with your existing
agent subscriptions, review code changes, and run commands in your projects.

%package policy-no-telemetry
Summary:        Machine-wide T3 Code managed policy disabling telemetry and background update checks
BuildArch:      noarch

%description policy-no-telemetry
Installs /etc/t3code/policy.json to hard-lock T3 Code telemetry, relay tracing,
agent feedback delivery, and background update checks off across both t3code
and t3code-nightly installs.

%prep
%setup -q -c -T
%ifarch aarch64
appimage=%{SOURCE1}
checksum=%{sha256_aarch64}
%else
appimage=%{SOURCE0}
checksum=%{sha256_x86_64}
%endif
echo "$checksum  $appimage" | sha256sum -c -
install -m755 "$appimage" t3code.AppImage
./t3code.AppImage --appimage-extract >/dev/null
rm t3code.AppImage
if [ ! -x squashfs-root/AppRun ] || [ ! -f squashfs-root/chrome-sandbox ]; then
  echo 'The AppImage payload is missing its launcher or Chromium sandbox.' >&2
  exit 1
fi

%build

%install
install -d %{buildroot}/opt/%{name}
cp -a --no-preserve=ownership squashfs-root/. %{buildroot}/opt/%{name}/
chmod -R u=rwX,go=rX %{buildroot}/opt/%{name}
chmod 4755 %{buildroot}/opt/%{name}/chrome-sandbox
# Tells the in-app updater that dnf owns updates for this install.
echo rpm > %{buildroot}/opt/%{name}/resources/package-type

install -Dm755 /dev/stdin %{buildroot}%{_bindir}/%{name} <<'EOF'
#!/bin/sh
# AppRun computes APPDIR but doesn't export it. The server's AppImage env scrub needs it
# to keep /opt/%{name}/usr/lib etc. out of terminal and agent shells.
exec env APPDIR=/opt/%{name} /opt/%{name}/AppRun "$@"
EOF
ln -s %{name} %{buildroot}%{_bindir}/t3-code-desktop

# Icon lookup only sees sizes registered in hicolor's index.theme.
icon_count=0
for icon in squashfs-root/usr/share/icons/hicolor/*/apps/t3code.png; do
  [ -f "$icon" ] || continue
  size_dir="${icon%/apps/t3code.png}"
  install -Dm644 "$icon" \
    "%{buildroot}%{_datadir}/icons/hicolor/${size_dir##*/}/apps/%{name}.png"
  icon_count=$((icon_count + 1))
done
if [ "$icon_count" -eq 0 ]; then
  echo 'No hicolor application icons found in extracted AppImage.' >&2
  exit 1
fi

# Reverse-DNS desktop ID avoids being shadowed by user-local t3code.desktop files.
install -Dm644 /dev/stdin %{buildroot}%{_datadir}/applications/%{desktop_id}.desktop <<'EOF'
[Desktop Entry]
Name=%{display_name}
Comment=%{summary_text}
Exec=%{name} %U
TryExec=%{name}
Terminal=false
Type=Application
Icon=%{name}
StartupWMClass=com.t3tools.T3Code
Categories=Development;
MimeType=x-scheme-handler/t3code;
EOF

install -Dm644 %{SOURCE3} %{buildroot}%{_metainfodir}/com.t3tools.t3code.metainfo.xml
sed -i 's|<launchable type="desktop-id">t3code.desktop</launchable>|<launchable type="desktop-id">%{desktop_id}.desktop</launchable>|' \
  %{buildroot}%{_metainfodir}/com.t3tools.t3code.metainfo.xml
grep -q '%{desktop_id}.desktop' %{buildroot}%{_metainfodir}/com.t3tools.t3code.metainfo.xml

install -Dm644 %{SOURCE2} %{buildroot}%{_licensedir}/%{name}/LICENSE

install -Dm644 /dev/stdin %{buildroot}%{_sysconfdir}/t3code/policy.json <<'EOF'
{
  "schemaVersion": 1,
  "organization": "Local",
  "limits": {
    "telemetry": false,
    "updates": {
      "mode": "off"
    }
  }
}
EOF

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{desktop_id}.desktop
appstreamcli validate --no-net %{buildroot}%{_metainfodir}/com.t3tools.t3code.metainfo.xml

%files
%license %{_licensedir}/%{name}/LICENSE
/opt/%{name}
%{_bindir}/%{name}
%{_bindir}/t3-code-desktop
%{_datadir}/applications/%{desktop_id}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png
%{_metainfodir}/com.t3tools.t3code.metainfo.xml

%files policy-no-telemetry
%dir %{_sysconfdir}/t3code
%config(noreplace) %{_sysconfdir}/t3code/policy.json

%changelog
* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.18-1
- Repackage upstream v0.1.18 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 25 2026 conreo <conreo@users.noreply.github.com> - 0.1.17-2
- Add optional noarch t3code-policy-no-telemetry subpackage (/etc/t3code/policy.json)

* Sat Dec 19 2026 Automation <actions@github.com> - 0.1.17-1
- Repackage upstream v0.1.17 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 14 2026 conreo <conreo@users.noreply.github.com> - 0.1.16-1
- Repackage upstream v0.1.16 (x86_64 + aarch64, SHA-256 verified)
