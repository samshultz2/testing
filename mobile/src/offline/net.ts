// Is the phone online? Kept up to date from expo-network so screens can
// decide at once (no waiting for a request to fail).
import * as Network from 'expo-network';

let online = true;
const subs = new Set<(on: boolean) => void>();
function set(on: boolean) { if (on !== online) { online = on; subs.forEach((f) => f(on)); } }
const reach = (s: any) => !!s?.isConnected && s?.isInternetReachable !== false;

Network.getNetworkStateAsync().then((s) => set(reach(s))).catch(() => {});
try { Network.addNetworkStateListener((s) => set(reach(s))); } catch { /* web: assume online */ }

export function isOnline() { return online; }
/** Called when a request fails for want of a connection, and when one gets through. */
export function sawOffline() { set(false); }
export function sawOnline() { set(true); }
export function onNet(f: (on: boolean) => void) { subs.add(f); return () => { subs.delete(f); }; }

/** On Wi-Fi (or a cable) rather than mobile data: big downloads wait for this. */
export async function onWifi() {
  try {
    const s = await Network.getNetworkStateAsync();
    return reach(s) && (s.type === Network.NetworkStateType.WIFI || s.type === Network.NetworkStateType.ETHERNET);
  } catch { return false; }
}
