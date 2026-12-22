#!/usr/bin/env bash
# Put a newly built APK on the app-downloads branch (not in the main code).
#   bash scripts/publish-apk.sh student 1.4.0   # static/downloads/edusyncra.apk
#   bash scripts/publish-apk.sh staff 1.5.0     # static/downloads/edusyncra-staff.apk
# Then set the printed address in config.py (MOBILE_APP_APK_URL /
# MOBILE_STAFF_APP_APK_URL, and the size) and deploy: every school's server
# fetches the new APK once and serves it from its own Get-the-app page.
set -euo pipefail
kind="${1:?student or staff}"; ver="${2:?version, e.g. 1.4.0}"
root="$(cd "$(dirname "$0")/.." && pwd)"
case "$kind" in
  student) base="edusyncra"; dir="student" ;;
  staff)   base="edusyncra-staff"; dir="staff" ;;
  *) echo "student or staff" >&2; exit 1 ;;
esac
src="$root/static/downloads/$base.apk"
[ -f "$src" ] || { echo "No APK at $src (build it first)" >&2; exit 1; }
work="$(mktemp -d)"
trap 'git -C "$root" worktree remove --force "$work" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
git -C "$root" fetch -q origin app-downloads
git -C "$root" worktree add -q --detach "$work" FETCH_HEAD
mkdir -p "$work/$dir"
sizes=""; variants=""
# the full APK plus the smaller -arm64 / -armv7 builds, when built
for suffix in "" -arm64 -armv7; do
  f="$root/static/downloads/$base$suffix.apk"
  [ -f "$f" ] || continue
  "${ANDROID_HOME:-/opt/android-sdk}"/build-tools/35.0.0/apksigner verify --print-certs "$f" | grep -q "CN=EduSyncra" \
    || { echo "$f is not signed with the EduSyncra key" >&2; exit 1; }
  cp "$f" "$work/$dir/$base-$ver$suffix.apk"
  git -C "$work" add "$dir/$base-$ver$suffix.apk"
  mb=$(python3 -c "import os,sys;print(round(os.path.getsize(sys.argv[1])/1048576,1))" "$f")
  if [ -z "$suffix" ]; then sizes="$mb"; else sizes="$sizes,${suffix#-}:$mb"; variants="${variants:+$variants,}${suffix#-}"; fi
done
git -C "$work" commit -qm "App downloads: $kind $ver"
git -C "$work" push -q origin HEAD:app-downloads
echo "Published. Set in config.py:"
echo "  URL:      https://raw.githubusercontent.com/samshultz2/testing/app-downloads/$dir/$base-$ver.apk"
echo "  MB:       $sizes"
echo "  VARIANTS: $variants"
