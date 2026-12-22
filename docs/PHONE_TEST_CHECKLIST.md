# Real-phone check (about 10 minutes per app)

Use one **cheap or older Android** (2 GB RAM, Android 8–10) and, if you can,
one newer phone. Tick each line. If a line fails, note the phone model and
what you saw.

## Before you start
- [ ] Deploy the website (the three usual commands).
- [ ] On the phone, open `https://<your school>/app` in Chrome.
- [ ] The main button reads **Download for Android (… MB)**. Under it,
      **Smaller downloads** lists "newer phones" and "older or low-cost phones".

## Student app (EduSyncra 1.4.0)
**Install**
- [ ] Tap the main button. It installs (allow "install unknown apps" if asked).
- [ ] On the second phone, try the matching smaller download. It installs.
      If it says "App not installed", the main button still works. Note the phone.
- [ ] An older 1.3.0 install shows "A new version is available" on Home and
      updates over the top without losing the sign-in.

**Look and feel**
- [ ] Buttons, list rows and tiles show a ripple when tapped.
- [ ] While a screen loads, grey placeholder cards pulse (no bare spinner).
- [ ] The selected tab at the bottom has a soft pill behind its icon.
- [ ] Phone Settings → Display → Font size → largest: screens still fit and
      buttons aren't cut off. Set it back afterwards.
- [ ] Phone Settings → Accessibility → Remove animations on: placeholders
      stay still.

**PIN and fingerprint**
- [ ] Me → App PIN → Turn on → set a PIN. Then tap **Also unlock with
      fingerprint** and touch the sensor.
- [ ] Close the app, wait a minute, open it: the fingerprint prompt appears.
      Cancel it: the PIN pad is there. Unlock with the PIN.
- [ ] Wrong PIN 5 times signs you out (use a test account).

**Notifications with the app closed**
- [ ] Me → Notifications → School updates: on. Allow notifications.
- [ ] Offline → **Send a test reminder in 1 minute**, then close the app
      (swipe it away). The reminder arrives.
- [ ] From the website, post a notice to students. Close the app and wait
      15–30 minutes with data on. A notification arrives. Android picks the
      exact time and may wait longer in battery saver.
- [ ] Tap the notification: the app opens on Notices.

**Offline**
- [ ] Offline → save a subject. Turn on Airplane mode. Practise from the
      saved subject, including a question with a picture. Pictures show.
- [ ] Turn data back on: Offline shows "Nothing waiting. Your school has everything."

**Weekly report** (Sunday after 5 pm to Tuesday)
- [ ] A "Your study this week" notification arrives.
- [ ] Me → Study progress shows the "Your last 7 days" card.

## Staff app (EduSyncra Staff 1.5.0)
- [ ] Install from `/app/staff` (main button or the smaller download).
- [ ] Sign in. Ripples, loading placeholders and tab pill as above.
- [ ] Take a register in Airplane mode, close the app, turn data on, wait
      15–30 minutes without opening it. On the website the register is
      saved (sent in the background).
- [ ] A new item in the staff bell (e.g. a message to you) becomes a phone
      notification with the app closed.
- [ ] Fingerprint unlock (Me → This phone → Unlock with fingerprint) still works.

## On the website
- [ ] Student activity → the **This week** panel shows app users, website
      users, students who studied, study minutes and a per-class table.
- [ ] The **Not studied this week** tab lists the students to nudge.
