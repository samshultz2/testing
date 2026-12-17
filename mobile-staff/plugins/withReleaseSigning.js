// Release builds are signed with the EduSyncra upload key (../mobile/signing/edusyncra-upload.p12, shared with the student app).
// The keystore password is never stored in the repo: the build reads it from the
// EDUSYNCRA_KEYSTORE_PASSWORD environment variable (see scripts/build-android.sh).
const { withAppBuildGradle } = require('@expo/config-plugins');

const BLOCK = `
    signingConfigs {
        release {
            def ks = rootProject.file("../../mobile/signing/edusyncra-upload.p12")
            def pw = System.getenv("EDUSYNCRA_KEYSTORE_PASSWORD")
            if (ks.exists() && pw) {
                storeFile ks
                storeType "pkcs12"
                storePassword pw
                keyAlias "edusyncra"
                keyPassword pw
            }
        }`;

module.exports = function withReleaseSigning(config) {
  return withAppBuildGradle(config, (cfg) => {
    let g = cfg.modResults.contents;
    if (!g.includes('edusyncra-upload.p12')) {
      g = g.replace(/signingConfigs \{/, BLOCK.trim().replace(/^signingConfigs \{/, 'signingConfigs {'));
      // Release must use the release key (the template signs release with the debug key).
      g = g.replace(/(release \{[^{}]*?)signingConfig signingConfigs\.debug/, '$1signingConfig signingConfigs.release');
    }
    cfg.modResults.contents = g;
    return cfg;
  });
};
