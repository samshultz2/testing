# Exam Kit — offline Mock JAMB from a teacher's Android phone

Students' phones join the teacher's Wi-Fi hotspot (no internet), log in with
their portal Student ID and password, download their own locked paper, and
write the exam offline. Answers come back over Wi-Fi or as a QR code; the
teacher uploads one results file on the website, where it is marked like an
online sitting.

## Flow

1. Website — Mock JAMB → mock → Questions → **Offline sitting**
   (`routes/mock_jamb.py: offline_*`, `utils/mock_jamb_offline.py`):
   *Download package* draws every eligible student's paper exactly as the
   online sitting does and zips it: `manifest.json` (exam, students with their
   Werkzeug password hashes and per-student signing keys), `papers/<i>.json`
   (display HTML, **no answer key**), `a/` figures, `app/` (this folder's
   `web/` + MathJax). The drawn papers are kept in `MockJAMBOfflinePackage`.
2. Kit app (`android/`) — loads the package (teacher dashboard at
   `http://127.0.0.1:8080/t`, only reachable from the phone itself), serves
   students at `http://<hotspot-ip>:8080/`.
3. Student page (`web/student.*`) — log in, download the paper (locked: XOR
   stream keyed by SHA-256×20000 of the 6-digit start code + a kit nonce),
   figures and MathJax fonts; unlock with the start code; timer and answers
   live on the phone (localStorage/IndexedDB); results are signed
   (HMAC-SHA256 with the student's key) and sent to the kit, or shown as a QR
   code `EK1.nonce.student.started36.submitted36.answers.mac`.
4. Upload — the kit's results file (or QR lines) on the Offline sitting page:
   each signature is checked, then an attempt + answers + result are created
   and graded (`grade_attempt`).

`web/kitcrypto.js`, `android/.../Lock.java` and `utils/mock_jamb_offline.py`
must agree (tests: `tests/test_mock_jamb_offline.py`).

## Build the app

Needs Java 17+ and the Android SDK with `platforms;android-34` and
`build-tools;34.0.0` (from `dl.google.com`). No Gradle plugin is used.

    ANDROID_HOME=/path/to/sdk ./android/build.sh    # → android/build/exam-kit.apk
    cp android/build/exam-kit.apk releases/exam-kit.apk   # served at /mock-jamb/offline/exam-kit.apk

Signed with `~/.examkit/examkit.keystore` (created on first build; override
with `KIT_KEYSTORE`). Keep it: updates must be signed with the same key, or
the old app has to be uninstalled first. Never commit it.

The kit's server classes (`Kit`, `KitServer`, `Lock`, `Scrypt`) are plain
Java + org.json, so they run on a desktop JVM for testing:

    javac -cp json.jar -d out android/src/com/edusyncra/examkit/{Kit,KitServer,Lock,Scrypt}.java
