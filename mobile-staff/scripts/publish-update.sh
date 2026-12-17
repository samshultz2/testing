#!/usr/bin/env bash
# Publish the app's current code as an over-the-air update.
#
#   bash mobile-staff/scripts/publish-update.sh
#
# Phones running the same runtime (mobile-staff/app.json "runtimeVersion") pick it up
# in the background and use it from their next launch. Commit the app_updates/staff/
# folder it writes; the normal deploy then puts the update live.
#
# Only JavaScript changes travel this way. A new native module, permission or
# Expo SDK needs a new APK (scripts/build-android.sh) AND a new runtimeVersion
# (also set MOBILE_STAFF_APP_RUNTIME in config.py), otherwise phones would run code
# their app can't support.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist-update
npx expo export --platform android --output-dir dist-update
npx expo config --json --type public > dist-update/expoconfig.json
python3 ../scripts/publish_app_update.py dist-update staff
rm -rf dist-update
