#!/bin/sh
# Only "install" may prepare a missing runtime. Never invoke PATH node or npm.
set -efu
umask 077
unset CDPATH TAR_OPTIONS GZIP PERL5OPT PERL5LIB NODE_OPTIONS NODE_PATH \
  NODE_V8_COVERAGE NODE_COMPILE_CACHE NAPI_RS_NATIVE_LIBRARY_PATH LD_PRELOAD LD_LIBRARY_PATH
PATH=/usr/bin:/bin:/usr/sbin:/sbin
export PATH
fail() { echo "SMEDC: $*" >&2; exit 1; }
here=$(cd -P "$(dirname "$0")" && pwd -P)
case ${HOME-} in /*) ;; *) fail "Expected an absolute HOME" ;; esac
machine=$(uname -m)
case $(uname -s) in
  Darwin)
    platform=darwin
    data="$HOME/Library/Application Support"
    # A translated host reports x86_64 even on an Apple Silicon Mac.
    if [ "$(sysctl -n hw.optional.arm64 2>/dev/null || :)" = 1 ]; then machine=arm64; fi ;;
  Linux)
    platform=linux
    case ${XDG_DATA_HOME-} in /*) data=$XDG_DATA_HOME ;; *) data="$HOME/.local/share" ;; esac
    case $(getconf GNU_LIBC_VERSION 2>/dev/null || :) in
      "glibc "*) ;; *) fail "Linux requires glibc" ;;
    esac ;;
  *) fail "Unsupported system" ;;
esac
case $machine in
  x86_64) arch=x64 ;; arm64|aarch64) arch=arm64 ;; *) fail "Unsupported architecture" ;;
esac

tab=$(printf '\t')
row=$(awk -F "$tab" -v os="$platform" -v cpu="$arch" '
  {sub(/\r$/, "")}
  $2 == os && $3 == cpu { if (NF != 8) exit 1; print; n++ }
  END { if (n != 1) exit 1 }
' "$here/node-runtime.tsv") || fail "Missing or ambiguous runtime manifest"
IFS="$tab" read -r version os cpu file archive_sha root node_sha npm_sha <<ROW
$row
ROW
printf '%s\n' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' &&
  [ "$root" = "node-v$version-$platform-$arch" ] && [ "$file" = "$root.tar.gz" ] ||
  fail "Invalid runtime manifest"
for hash in "$archive_sha" "$node_sha" "$npm_sha"; do
  [ "${#hash}" = 64 ] || fail "Missing SHA-256"
  case $hash in *[!0-9a-f]*) fail "Invalid SHA-256" ;; esac
done

verify_sha() {
  if [ "$platform" = darwin ]; then sum=$(shasum -a 256 < "$1")
  else sum=$(sha256sum < "$1"); fi
  [ "${sum%% *}" = "$2" ] || fail "SHA-256 mismatch for $1"
}

verify_runtime() {
  exe="$1/bin/node"
  for part in "$1" "$1/bin" "$exe"; do
    [ ! -L "$part" ] || fail "Linked Node path"
  done
  [ -f "$exe" ] && [ -x "$exe" ] || fail "Missing Node executable"
  verify_sha "$exe" "$node_sha"
  if [ "$platform" = darwin ]; then
    codesign --verify --strict -R='anchor apple generic and identifier "node" and certificate leaf[subject.OU] = "HX7739G8FX"' "$exe" ||
      fail "Expected a signed Node.js Foundation executable"
  fi
  actual=$("$exe" -p 'process.versions.node+"-"+process.platform+"-"+process.arch')
  [ "$actual" = "$version-$platform-$arch" ] || fail "Wrong Node version or architecture"
}

prepare_runtime() (
  stage="$parent/.bootstrap-$platform-$arch"
  mkdir "$stage" || fail "Runtime installation locked. Check for an interrupted installation."
  trap 'rm -rf "$stage"' EXIT
  trap 'exit 1' HUP INT TERM
  archive="$stage/$file"
  for base in https://mirrors.huaweicloud.com/nodejs https://nodejs.org/dist; do
    # No curlrc, insecure TLS, or redirects. Retry transport failure only.
    if status=$(curl -qfsS --proto '=https' --connect-timeout 15 --max-time 300 \
         --max-filesize 104857600 -o "$archive" -w '%{http_code}' "$base/v$version/$file"); then
      [ "$status" = 200 ] || fail "Unexpected download response"
      break
    fi
  done
  [ "$status" = 200 ] || fail "Node download failed"
  verify_sha "$archive" "$archive_sha"
  # Signed distributions have no spaces, special files or hard links. The
  # only symlinks are the two relative bin aliases into this same package.
  LC_ALL=C tar -tzvf "$archive" > "$stage/list"
  awk -v root="$root/" '
    /^[-d]/ {if (index($NF, root) != 1 || $NF ~ /(^|\/)\.\.(\/|$)/) exit 1; next}
    /^l/ && $(NF-1) == "->" {
      if ($(NF-2) == root "bin/npm" && $NF == "../lib/node_modules/npm/bin/npm-cli.js") next
      if ($(NF-2) == root "bin/npx" && $NF == "../lib/node_modules/npm/bin/npx-cli.js") next
    }
    {exit 1}
  ' "$stage/list" || fail "Unsafe runtime archive"
  tar --no-same-owner --no-same-permissions -xzf "$archive" -C "$stage"
  verify_runtime "$stage/$root"
  [ ! -e "$target" ] && [ ! -L "$target" ] || fail "Runtime directory already exists"
  mv "$stage/$root" "$target"
)

case "$data/" in */../*|*/./*) fail "Non-canonical data path" ;; esac
parent=$data
uid=$(id -u)
for part in SMEDC runtime versions "$version"; do
  parent="$parent/$part"
  [ ! -L "$parent" ] || fail "Linked runtime directory"
  if [ ! -d "$parent" ]; then
    [ "${1-}" = install ] || fail "Runtime missing. Run bootstrap.sh install first."
    mkdir -p "$parent"
  fi
  if [ "$platform" = darwin ]; then mode=$(stat -f '%u:%Lp' "$parent")
  else mode=$(stat -c '%u:%a' "$parent"); fi
  case $mode in "$uid":*[0145][0145]) ;; *) fail "Unsafe permissions on $parent" ;; esac
done
target="$parent/$platform-$arch"
if [ ! -e "$target" ] && [ ! -L "$target" ]; then
  [ "${1-}" = install ] || fail "Runtime missing. Run bootstrap.sh install first."
  prepare_runtime
else
  verify_runtime "$target"
fi
exec "$target/bin/node" "$here/launcher-config.mjs" "$@"
