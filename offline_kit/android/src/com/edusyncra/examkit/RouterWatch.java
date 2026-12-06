package com.edusyncra.examkit;

import android.net.ConnectivityManager;
import android.net.LinkAddress;
import android.net.LinkProperties;
import android.net.Network;

import java.net.Inet4Address;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * "Only my hotspot": tells the server which networks belong to the Wi-Fi this
 * phone is connected to as a client (a router). Android reports only client
 * networks here, never the phone's own hotspot, so the hotspot stays open.
 * (A top-level class: the build's d8 cannot handle anonymous inner classes.)
 */
public class RouterWatch extends ConnectivityManager.NetworkCallback {
    private final Map<Network, List<int[]>> wifiNets = new ConcurrentHashMap<>();

    @Override
    public void onLinkPropertiesChanged(Network network, LinkProperties lp) {
        List<int[]> nets = new ArrayList<>();
        for (LinkAddress la : lp.getLinkAddresses()) {
            if (la.getAddress() instanceof Inet4Address) {
                int[] n = KitServer.parseNet(la.getAddress().getHostAddress() + "/" + la.getPrefixLength());
                if (n != null) nets.add(n);
            }
        }
        wifiNets.put(network, nets);
        publish();
    }

    @Override
    public void onLost(Network network) {
        wifiNets.remove(network);
        publish();
    }

    void publish() {
        KitServer s = KitServer.peek();
        if (s == null) return;
        List<int[]> all = new ArrayList<>();
        for (List<int[]> l : wifiNets.values()) all.addAll(l);
        s.setRouterNets(all);
    }
}
