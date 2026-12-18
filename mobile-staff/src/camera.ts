import { Alert, Linking } from 'react-native';
import * as ImagePicker from 'expo-image-picker';

/** Ask for the camera before taking a photo. When it is refused, say why
 *  and offer the phone's settings (where it can be turned back on), or
 *  choosing a photo already taken instead. */
export async function cameraAllowed(what = 'take the photo'): Promise<boolean> {
  let p: ImagePicker.PermissionResponse;
  try { p = await ImagePicker.requestCameraPermissionsAsync(); } catch { p = { granted: false, canAskAgain: false } as any; }
  if (p.granted) return true;
  Alert.alert('Camera is off',
    `EduSyncra Staff needs the camera to ${what}. Turn on Camera for the app in your phone's settings, or choose a photo you have already taken.`
      + (p.canAskAgain ? '' : '\n\nIf the camera is already on in settings, install the latest app from the website (Get the app).'),
    [{ text: 'Not now', style: 'cancel' }, { text: 'Open settings', onPress: () => { Linking.openSettings().catch(() => {}); } }]);
  return false;
}
