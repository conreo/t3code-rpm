%global channel nightly
%global upstream_version 0.1.19-nightly.20270102.7157
%global asset_x86_64 T3-Code-Nightly-x86_64.AppImage
%global sha256_x86_64 b5d589e1d83c355fdced6091ab4d5c55959b576674c8eeedd127211447f35cf9
%global asset_aarch64 T3-Code-Nightly-arm64.AppImage
%global sha256_aarch64 e63335739b8ebd32896e96046ff104dad411c5e0c34a29c5fd78bb3383f74594
%global pkgname t3code-nightly
%global desktop_id com.t3tools.t3code.nightly
%global display_name T3 Code Nightly
%global summary_text Nightly desktop control surface for local coding agents

# Repackages the prebuilt AppImage: Electron payload is already stripped and bundles its own libs.
%global debug_package %{nil}
%global __os_install_post %{nil}
%global _build_id_links none
%global _binary_payload w2.zstdio
AutoReqProv: no

Name:           %{pkgname}
Version:        0.1.19~nightly.20270102.7157
Release:        1%{?dist}
Summary:        %{summary_text}
License:        MIT
URL:            https://github.com/pingdotgg/t3code
Source0:        %{url}/releases/download/v%{upstream_version}/%{asset_x86_64}#/%{name}-%{upstream_version}-x86_64.AppImage
Source1:        %{url}/releases/download/v%{upstream_version}/%{asset_aarch64}#/%{name}-%{upstream_version}-aarch64.AppImage
Source2:        https://raw.githubusercontent.com/pingdotgg/t3code/v%{upstream_version}/LICENSE#/%{name}-%{upstream_version}-LICENSE
ExclusiveArch:  x86_64 aarch64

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
Conflicts:      t3code

%description
Nightly build of T3 Code, an open-source desktop app for coding agents. Work
with your existing agent subscriptions, review code changes, and run commands
in your projects.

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
ln -s %{name} %{buildroot}%{_bindir}/t3-code-nightly-desktop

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

install -Dm644 %{SOURCE2} %{buildroot}%{_licensedir}/%{name}/LICENSE

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{desktop_id}.desktop

%files
%license %{_licensedir}/%{name}/LICENSE
/opt/%{name}
%{_bindir}/%{name}
%{_bindir}/t3-code-nightly-desktop
%{_datadir}/applications/%{desktop_id}.desktop
%{_datadir}/icons/hicolor/*/apps/%{name}.png

%changelog
* Sat Jan 02 2027 Automation <actions@github.com> - 0.1.19~nightly.20270102.7157-1
- Repackage upstream v0.1.19-nightly.20270102.7157 (x86_64 + aarch64, SHA-256 verified)

* Fri Jan 01 2027 Automation <actions@github.com> - 0.1.19~nightly.20270101.7146-1
- Repackage upstream v0.1.19-nightly.20270101.7146 (x86_64 + aarch64, SHA-256 verified)

* Fri Jan 01 2027 Automation <actions@github.com> - 0.1.19~nightly.20270101.7124-1
- Repackage upstream v0.1.19-nightly.20270101.7124 (x86_64 + aarch64, SHA-256 verified)

* Fri Jan 01 2027 Automation <actions@github.com> - 0.1.19~nightly.20270101.7111-1
- Repackage upstream v0.1.19-nightly.20270101.7111 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 31 2026 Automation <actions@github.com> - 0.1.19~nightly.20261231.7098-1
- Repackage upstream v0.1.19-nightly.20261231.7098 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 31 2026 Automation <actions@github.com> - 0.1.19~nightly.20261231.7085-1
- Repackage upstream v0.1.19-nightly.20261231.7085 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 31 2026 Automation <actions@github.com> - 0.1.19~nightly.20261231.7058-1
- Repackage upstream v0.1.19-nightly.20261231.7058 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 31 2026 Automation <actions@github.com> - 0.1.19~nightly.20261230.7045-1
- Repackage upstream v0.1.19-nightly.20261230.7045 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 30 2026 Automation <actions@github.com> - 0.1.19~nightly.20261230.7032-1
- Repackage upstream v0.1.19-nightly.20261230.7032 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 30 2026 Automation <actions@github.com> - 0.1.19~nightly.20261230.7019-1
- Repackage upstream v0.1.19-nightly.20261230.7019 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 30 2026 Automation <actions@github.com> - 0.1.19~nightly.20261230.7005-1
- Repackage upstream v0.1.19-nightly.20261230.7005 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 29 2026 Automation <actions@github.com> - 0.1.19~nightly.20261229.6992-1
- Repackage upstream v0.1.19-nightly.20261229.6992 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 29 2026 Automation <actions@github.com> - 0.1.19~nightly.20261229.6965-1
- Repackage upstream v0.1.19-nightly.20261229.6965 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 29 2026 Automation <actions@github.com> - 0.1.19~nightly.20261228.6952-1
- Repackage upstream v0.1.19-nightly.20261228.6952 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 28 2026 Automation <actions@github.com> - 0.1.19~nightly.20261228.6939-1
- Repackage upstream v0.1.19-nightly.20261228.6939 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 28 2026 Automation <actions@github.com> - 0.1.19~nightly.20261228.6911-1
- Repackage upstream v0.1.19-nightly.20261228.6911 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 27 2026 Automation <actions@github.com> - 0.1.19~nightly.20261227.6898-1
- Repackage upstream v0.1.19-nightly.20261227.6898 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 27 2026 Automation <actions@github.com> - 0.1.19~nightly.20261227.6885-1
- Repackage upstream v0.1.19-nightly.20261227.6885 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 27 2026 Automation <actions@github.com> - 0.1.19~nightly.20261227.6872-1
- Repackage upstream v0.1.19-nightly.20261227.6872 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 27 2026 Automation <actions@github.com> - 0.1.19~nightly.20261227.6859-1
- Repackage upstream v0.1.19-nightly.20261227.6859 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.19~nightly.20261226.6846-1
- Repackage upstream v0.1.19-nightly.20261226.6846 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.19~nightly.20261226.6833-1
- Repackage upstream v0.1.19-nightly.20261226.6833 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.19~nightly.20261226.6820-1
- Repackage upstream v0.1.19-nightly.20261226.6820 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.18~nightly.20261226.6805-1
- Repackage upstream v0.1.18-nightly.20261226.6805 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 26 2026 Automation <actions@github.com> - 0.1.18~nightly.20261225.6803-1
- Repackage upstream v0.1.18-nightly.20261225.6803 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 25 2026 Automation <actions@github.com> - 0.1.18~nightly.20261225.6787-1
- Repackage upstream v0.1.18-nightly.20261225.6787 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 25 2026 Automation <actions@github.com> - 0.1.18~nightly.20261225.6774-1
- Repackage upstream v0.1.18-nightly.20261225.6774 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 25 2026 Automation <actions@github.com> - 0.1.18~nightly.20261225.6761-1
- Repackage upstream v0.1.18-nightly.20261225.6761 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 24 2026 Automation <actions@github.com> - 0.1.18~nightly.20261224.6746-1
- Repackage upstream v0.1.18-nightly.20261224.6746 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 24 2026 Automation <actions@github.com> - 0.1.18~nightly.20261224.6733-1
- Repackage upstream v0.1.18-nightly.20261224.6733 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 24 2026 Automation <actions@github.com> - 0.1.18~nightly.20261224.6720-1
- Repackage upstream v0.1.18-nightly.20261224.6720 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 24 2026 Automation <actions@github.com> - 0.1.18~nightly.20261223.6701-1
- Repackage upstream v0.1.18-nightly.20261223.6701 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 23 2026 Automation <actions@github.com> - 0.1.18~nightly.20261223.6683-1
- Repackage upstream v0.1.18-nightly.20261223.6683 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 23 2026 Automation <actions@github.com> - 0.1.18~nightly.20261223.6670-1
- Repackage upstream v0.1.18-nightly.20261223.6670 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 23 2026 Automation <actions@github.com> - 0.1.18~nightly.20261223.6656-1
- Repackage upstream v0.1.18-nightly.20261223.6656 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 22 2026 Automation <actions@github.com> - 0.1.18~nightly.20261222.6640-1
- Repackage upstream v0.1.18-nightly.20261222.6640 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 22 2026 Automation <actions@github.com> - 0.1.18~nightly.20261222.6627-1
- Repackage upstream v0.1.18-nightly.20261222.6627 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 22 2026 Automation <actions@github.com> - 0.1.18~nightly.20261222.6600-1
- Repackage upstream v0.1.18-nightly.20261222.6600 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 21 2026 Automation <actions@github.com> - 0.1.18~nightly.20261221.6587-1
- Repackage upstream v0.1.18-nightly.20261221.6587 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 21 2026 Automation <actions@github.com> - 0.1.18~nightly.20261221.6574-1
- Repackage upstream v0.1.18-nightly.20261221.6574 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 21 2026 Automation <actions@github.com> - 0.1.18~nightly.20261221.6559-1
- Repackage upstream v0.1.18-nightly.20261221.6559 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 20 2026 Automation <actions@github.com> - 0.1.18~nightly.20261220.6546-1
- Repackage upstream v0.1.18-nightly.20261220.6546 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 20 2026 Automation <actions@github.com> - 0.1.18~nightly.20261220.6533-1
- Repackage upstream v0.1.18-nightly.20261220.6533 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 20 2026 Automation <actions@github.com> - 0.1.18~nightly.20261220.6517-1
- Repackage upstream v0.1.18-nightly.20261220.6517 (x86_64 + aarch64, SHA-256 verified)

* Sun Dec 20 2026 Automation <actions@github.com> - 0.1.18~nightly.20261220.6504-1
- Repackage upstream v0.1.18-nightly.20261220.6504 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 19 2026 Automation <actions@github.com> - 0.1.18~nightly.20261219.6491-1
- Repackage upstream v0.1.18-nightly.20261219.6491 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 19 2026 Automation <actions@github.com> - 0.1.18~nightly.20261219.6478-1
- Repackage upstream v0.1.18-nightly.20261219.6478 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 19 2026 Automation <actions@github.com> - 0.1.18~nightly.20261219.6465-1
- Repackage upstream v0.1.18-nightly.20261219.6465 (x86_64 + aarch64, SHA-256 verified)

* Sat Dec 19 2026 Automation <actions@github.com> - 0.1.17~nightly.20261219.6451-1
- Repackage upstream v0.1.17-nightly.20261219.6451 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 18 2026 Automation <actions@github.com> - 0.1.17~nightly.20261218.6444-1
- Repackage upstream v0.1.17-nightly.20261218.6444 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 18 2026 Automation <actions@github.com> - 0.1.17~nightly.20261218.6431-1
- Repackage upstream v0.1.17-nightly.20261218.6431 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 18 2026 Automation <actions@github.com> - 0.1.17~nightly.20261218.6418-1
- Repackage upstream v0.1.17-nightly.20261218.6418 (x86_64 + aarch64, SHA-256 verified)

* Fri Dec 18 2026 Automation <actions@github.com> - 0.1.17~nightly.20261218.6399-1
- Repackage upstream v0.1.17-nightly.20261218.6399 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 17 2026 Automation <actions@github.com> - 0.1.17~nightly.20261217.6386-1
- Repackage upstream v0.1.17-nightly.20261217.6386 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 17 2026 Automation <actions@github.com> - 0.1.17~nightly.20261217.6373-1
- Repackage upstream v0.1.17-nightly.20261217.6373 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 17 2026 Automation <actions@github.com> - 0.1.17~nightly.20261217.6347-1
- Repackage upstream v0.1.17-nightly.20261217.6347 (x86_64 + aarch64, SHA-256 verified)

* Thu Dec 17 2026 Automation <actions@github.com> - 0.1.17~nightly.20261216.6345-1
- Repackage upstream v0.1.17-nightly.20261216.6345 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 16 2026 Automation <actions@github.com> - 0.1.17~nightly.20261216.6329-1
- Repackage upstream v0.1.17-nightly.20261216.6329 (x86_64 + aarch64, SHA-256 verified)

* Wed Dec 16 2026 Automation <actions@github.com> - 0.1.17~nightly.20261216.6303-1
- Repackage upstream v0.1.17-nightly.20261216.6303 (x86_64 + aarch64, SHA-256 verified)

* Tue Dec 15 2026 Automation <actions@github.com> - 0.1.17~nightly.20261215.6253-1
- Repackage upstream v0.1.17-nightly.20261215.6253 (x86_64 + aarch64, SHA-256 verified)

* Mon Dec 14 2026 conreo <conreo@users.noreply.github.com> - 0.1.17~nightly.20261214.6195-1
- Repackage upstream v0.1.17-nightly.20261214.6195 (x86_64 + aarch64, SHA-256 verified)
