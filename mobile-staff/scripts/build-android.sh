#!/usr/bin/env bash
# Build the signed Android release of the EduSyncra Staff app (teachers and admins).
#
#   EDUSYNCRA_KEYSTORE_PASSWORD=...  bash scripts/build-android.sh
#
# Produces (and copies next to the website):
#   ../static/downloads/edusyncra-staff.apk – for the website download (/app/staff) (phones: ARM 32/64-bit)
#   build/edusyncra-staff.aab                 – for the Google Play Console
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
# One at a time: the APK and AAB share the JS bundle step, which breaks when run together.
for t in assembleRelease bundleRelease; do
  ./gradlew --no-daemon -PreactNativeArchitectures=armeabi-v7a,arm64-v8a "$t"
done
cd ..

mkdir -p build ../static/downloads
cp android/app/build/outputs/apk/release/app-release.apk ../static/downloads/edusyncra-staff.apk
cp android/app/build/outputs/bundle/release/app-release.aab build/edusyncra-staff.aab

# Refuse to ship anything not signed with the EduSyncra key.
"$ANDROID_HOME"/build-tools/35.0.0/apksigner verify --print-certs ../static/downloads/edusyncra-staff.apk | grep -q "CN=EduSyncra" \
  || { echo "APK is not signed with the EduSyncra key" >&2; exit 1; }
ls -lh ../static/downloads/edusyncra-staff.apk build/edusyncra-staff.aab
