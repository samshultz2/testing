#!/usr/bin/env bash
# Build the Exam Kit APK with the plain Android SDK tools (no Gradle plugin).
#   ANDROID_HOME   the SDK (needs platforms;android-34 and build-tools;34.0.0)
#   KIT_KEYSTORE   signing keystore (created on first build if missing)
# Output: build/exam-kit.apk
set -euo pipefail
cd "$(dirname "$0")"
SDK="${ANDROID_HOME:-/opt/android-sdk}"
BT="$SDK/build-tools/34.0.0"
JAR="$SDK/platforms/android-34/android.jar"
KS="${KIT_KEYSTORE:-$HOME/.examkit/examkit.keystore}"
rm -rf build && mkdir -p build/classes build/dex

# the teacher's pages ship inside the app (students' pages come with each exam package)
mkdir -p build/assets/web/vendor
cp ../web/teacher.html ../web/teacher.js ../web/kit.css ../web/calc.js build/assets/web/
cp ../web/vendor/jsQR.js build/assets/web/vendor/
# launcher icon (res/ — regenerate with: python make_icon.py)
"$BT/aapt2" compile --dir res -o build/res.zip
"$BT/aapt2" link -I "$JAR" --manifest AndroidManifest.xml -A build/assets -o build/base.apk build/res.zip
javac --release 8 -g -nowarn -Xlint:-options -encoding UTF-8 -cp "$JAR" -d build/classes $(find src -name '*.java')
(cd build/classes && jar cf ../classes.jar .)
"$BT/d8" --min-api 26 --lib "$JAR" --output build/dex build/classes.jar
cp build/base.apk build/unsigned.apk
(cd build/dex && zip -q -j ../unsigned.apk classes.dex)
"$BT/zipalign" -f -p 4 build/unsigned.apk build/aligned.apk

if [ ! -f "$KS" ]; then
  mkdir -p "$(dirname "$KS")"
  keytool -genkeypair -keystore "$KS" -storepass examkit -keypass examkit -alias examkit \
    -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Exam Kit, O=Edusyncra" >/dev/null 2>&1
fi
"$BT/apksigner" sign --ks "$KS" --ks-pass pass:examkit --key-pass pass:examkit --ks-key-alias examkit \
  --out build/exam-kit.apk build/aligned.apk
"$BT/apksigner" verify build/exam-kit.apk
ls -la build/exam-kit.apk
