#!/usr/bin/env bash
# Build the signed Android release of the EduSyncra Staff app (teachers and admins).
#
#   EDUSYNCRA_KEYSTORE_PASSWORD=...  bash scripts/build-android.sh
#
# Produces (and copies next to the website):
#   ../static/downloads/edusyncra-staff.apk (+ -arm64 / -armv7 smaller builds) – for the website download (/app/staff) (phones: ARM 32/64-bit)
#   build/edusyncra-staff.aab           – only with BUILD_AAB=1 (Google Play)
# Needs: Node 20+, JDK 17+, Android SDK (ANDROID_HOME) with platform 35,
# build-tools 35.0.0, NDK 27.1.12297006 and CMake 3.22.1.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${EDUSYNCRA_KEYSTORE_PASSWORD:?Set EDUSYNCRA_KEYSTORE_PASSWORD (the upload key password; the staff app uses the same key as the student app)}"
export ANDROID_HOME="${ANDROID_HOME:-/opt/android-sdk}"
export JAVA_HOME="${JAVA_HOME_17:-${JAVA_HOME:-}}"
export EDUSYNCRA_KEYSTORE_PASSWORD

npm ci --no-audit --no-fund
CI=1 npx expo prebuild --platform android --clean --no-install
echo "sdk.dir=$ANDROID_HOME" > android/local.properties

cd android
# Three APKs: the full one (installs on every Android phone) and two smaller
# ones: arm64 for newer 64-bit phones, armv7 for older and low-cost 32-bit
# phones. Built one after another (they share the JS bundle step).
mkdir -p ../../static/downloads
for spec in "armeabi-v7a,arm64-v8a:" "arm64-v8a:-arm64" "armeabi-v7a:-armv7"; do
  abis="${spec%%:*}"; suffix="${spec#*:}"
  ./gradlew --no-daemon -PreactNativeArchitectures="$abis" assembleRelease
  cp app/build/outputs/apk/release/app-release.apk "../../static/downloads/edusyncra-staff$suffix.apk"
  # Refuse to ship anything not signed with the EduSyncra key.
  "$ANDROID_HOME"/build-tools/35.0.0/apksigner verify --print-certs "../../static/downloads/edusyncra-staff$suffix.apk" | grep -q "CN=EduSyncra" \
    || { echo "APK is not signed with the EduSyncra key" >&2; exit 1; }
done
if [ "${BUILD_AAB:-}" = 1 ]; then      # only for Google Play
  ./gradlew --no-daemon -PreactNativeArchitectures=armeabi-v7a,arm64-v8a bundleRelease
  mkdir -p ../build && cp app/build/outputs/bundle/release/app-release.aab ../build/edusyncra-staff.aab
fi
cd ..
ls -lh ../static/downloads/edusyncra-staff*.apk
