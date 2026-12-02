# Exam Kit (offline Mock JAMB) — Android app

Runs on the teacher's Android phone. Students' phones join the phone's Wi-Fi
hotspot (no internet) and open the kit's address in their browser.

Current version: **0.1-test** — a hotspot test only (no exam yet). It checks
that students' phones can reach the teacher's phone, download a paper and send
a result back, with the screen off and mobile data off.

## Build

Needs Java 17+ and the Android SDK with `platforms;android-34` and
`build-tools;34.0.0` (host `dl.google.com`). No Gradle plugin is used.

    ANDROID_HOME=/path/to/sdk ./android/build.sh    # → android/build/exam-kit.apk

The APK is signed with `~/.examkit/examkit.keystore` (created on first build;
override with `KIT_KEYSTORE`). Keep that file: an update must be signed with
the same key, or the old app has to be uninstalled first. Never commit it.

## Layout

- `android/AndroidManifest.xml` — app, permissions, foreground service
- `android/src/.../MainActivity.java` — the teacher's screen (built in code)
- `android/src/.../ServerService.java` — keeps the server alive (foreground service, wake + Wi-Fi locks)
- `android/src/.../KitServer.java` — small HTTP server on port 8080 (plain Java, testable on a desktop JVM)
- `android/src/.../Page.java` — the page students' phones open
