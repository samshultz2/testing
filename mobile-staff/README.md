# EduSyncra Staff (teachers and admins)

The phone app for school staff. One app for everyone: each person sees only what
their website account allows (the same roles, permissions and read-only rules).
Students use the other app in `../mobile`.

- Mark attendance, enter CA and exam scores, see your timetable
- Look up students; fee balances, recent payments, record a payment
- Post notices, message parents (through the SMS service, or from your phone)
- Admin overview: students, attendance and fees at a glance
- Clock in/out, your own attendance and payslips; change your password

## How it talks to the school

- Signs in at `/api/v1/staff/login` (website username or email + password, MFA
  and lockouts as on the website). The token starts `ess_` and ends when the
  password changes, the account is switched off, or the person signs out.
- The screens reuse the website's own pages in JSON mode through
  `/api/v1/staff/w/<page>` (`routes/api_v1/staff.py`, the `PROXY` list), so the
  same permission checks apply. To add a screen, add its page to `PROXY`.

## Run it

    npm install
    npx expo start            # Expo Go on a phone, or press w for the browser

## Release

Small changes (screens, wording, fixes) go out over the air — no new APK:

    bash scripts/publish-update.sh       # writes ../app_updates/staff/1/…; commit and deploy

A new native module, permission or Expo SDK needs a new APK and a new
`runtimeVersion` (also `MOBILE_STAFF_APP_RUNTIME` in config.py):

    EDUSYNCRA_KEYSTORE_PASSWORD=... bash scripts/build-android.sh

It is signed with the same key as the student app (`../mobile/signing/`) and
lands in `../static/downloads/edusyncra-staff.apk`, downloaded from `/app/staff`.
Bump `version`/`versionCode` in app.json, `package.json`, `src/config.ts` and
`MOBILE_STAFF_APP_LATEST` in config.py together.

## Phone features (from 1.3.0, runtime 2)

- **Dark mode** follows the phone, or Me > This phone > Appearance.
- **Fingerprint / face unlock**: Me > This phone. Locks again after a minute away.
- **Scanner** (camera): gate QR check-in, library issue and returns, ISBN look-up,
  product, batch and asset search, and "scan anything" from the Home screen.
- **Search everything**: features, students, staff, applicants, books, products.
  Each part goes through the website's own permission checks.
- **Offline saves**: attendance and score saves made without a connection wait on
  the phone and are sent when it is back (Me > Waiting to send).
- **Shortcuts**: long-press the app icon for Check in, Mark attendance, Search, Scan.
- **Links**: `edusyncrastaff://open?path=/students/4` opens a page (a path only).
- **Notifications**: the bell on Home. While the app is open it checks every minute
  and shows new items. For notifications with the app **closed**, set up Expo push
  once:
  1. `npx eas init` (free Expo account) to put `extra.eas.projectId` in app.json.
  2. Create a Firebase project, add the Android app `com.edusyncra.staff`, save
     `google-services.json` here and set `android.googleServicesFile` in app.json.
  3. Upload the Firebase service-account key to Expo (`npx eas credentials`, FCM V1).
  4. Rebuild the APK. The server sends through exp.host (`APP_PUSH_ENABLED`).
