# herdr-oneshot

[herdr](https://github.com/herdrdev/herdr) for Linux in **one bash file**: `herdr-install.sh` carries the official,
unmodified herdr release binaries for x86_64 and aarch64 and installs the right one with no network connection and no
root. Made for machines such as RHEL 8 that are offline or behind a proxy.

Unofficial repackaging; not affiliated with the herdr authors. herdr is licensed under the Apache License 2.0 (see
[LICENSE](LICENSE) and [NOTICE](NOTICE)). 中文說明在下方。

## Install

Copy `herdr-install.sh` to the machine (it is about 28 MB), then:

    bash herdr-install.sh                 # installs ~/.local/bin/herdr for this machine
    bash herdr-install.sh --prefix DIR    # or into DIR
    bash herdr-install.sh --check         # only verify both embedded binaries; installs nothing
    bash herdr-install.sh --license       # print herdr's license

It picks the binary from `uname -m`, checks it against the SHA-256 recorded on the official GitHub release (printed at
the top of the file), and refuses to install anything that does not match. It needs bash, awk, base64, gzip and
sha256sum (or shasum). The herdr binaries are statically linked (musl), so there is no glibc requirement.

## What is inside

| | |
|---|---|
| herdr version | 0.9.5 (release `v0.9.5`) |
| herdr-linux-x86_64 | 30,285,672 bytes, sha256 `14d9e8bc8b4a9e0118d77c32266f76d461f09b40342eb23752960bd89f59929d` |
| herdr-linux-aarch64 | 27,900,752 bytes, sha256 `17d7536f2da50859523680ef279dffcac8e4a235f4e46fe8da6c2ec44141897c` |

The digests are the ones GitHub records for the release assets; compare them with
<https://github.com/herdrdev/herdr/releases/tag/v0.9.5>.

## What has been tested

- Installed as a normal user and run (`herdr --version`, `herdr --help`) in `rockylinux:8` (Rocky Linux 8.10, glibc
  2.28, RHEL 8 compatible) containers for both arm64 and amd64 (amd64 under emulation on an Apple-silicon Mac). The
  container used the host VM's kernel, so a RHEL 8.0 kernel itself was not tested, and herdr's interactive interface was
  not exercised, only that the binary starts.
- `tests/test_installer.py`: both payloads match their digests; installing writes the exact official file; a payload
  with one changed character installs nothing; unknown options and architectures are refused; the license is carried;
  the file is rebuilt byte for byte from `vendor/` (`make_installer.py --check`).

## Rebuild or update

    python3 fetch_release.py 0.9.5     # downloads the official binaries + license into vendor/, verifying each digest
    python3 make_installer.py          # writes herdr-install.sh (same inputs give the same bytes)
    python3 -m unittest tests/test_installer.py

For another version, change `VERSION` in `make_installer.py` and pass that version to `fetch_release.py`.

## 中文說明

`herdr-install.sh` 是一個 bash 檔，裡面帶著 herdr 官方未修改的 Linux 執行檔（x86_64 與 aarch64）。複製到機器上執行
`bash herdr-install.sh`，就會依 `uname -m` 選對版本，和官方釋出記錄的 SHA-256 比對，一致才裝到 `~/.local/bin/herdr`。
不用上網、不用 root；herdr 是靜態連結，RHEL 8 這類較舊的系統也能用。已在 Rocky Linux 8.10（與 RHEL 8 相容）的
arm64 與 amd64 容器以一般使用者實際安裝並執行。這是非官方的重新打包，herdr 的授權是 Apache-2.0。
