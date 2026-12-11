import { Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import { getBaseUrl, getToken } from './api';

/** Download a PDF from the school API (signed in) and open the phone's
 *  share sheet so the student can view or save it. */
export async function openPdf(path: string, fileName: string, title: string) {
  const url = `${getBaseUrl()}/api/v1${path}`;
  const headers = { Authorization: 'Bearer ' + getToken() };
  if (Platform.OS === 'web') {
    const r = await fetch(url, { headers });
    if (!r.ok) throw new Error(`Could not download the ${title.toLowerCase()}.`);
    window.open(URL.createObjectURL(await r.blob()));
    return;
  }
  const r = await FileSystem.downloadAsync(url, FileSystem.cacheDirectory + fileName, { headers });
  if (r.status !== 200) throw new Error(`Could not download the ${title.toLowerCase()}.`);
  await Sharing.shareAsync(r.uri, { mimeType: 'application/pdf', dialogTitle: title, UTI: 'com.adobe.pdf' });
}
