#!/usr/bin/env python3
# TV GAMEPAD (com.neonpad.gamepad) - project updater.
# Run from the project root. It regenerates the Kotlin sources and the launcher icon resources.
# Pure ASCII on purpose: no non-ASCII characters anywhere in this file or in the generated code.
import os, glob

BASE = os.path.join("app", "src", "main")
JAVA_DIR = os.path.join(BASE, "java", "com", "neonpad", "gamepad")
RES_DIR = os.path.join(BASE, "res")


def clean_old():
    os.makedirs(JAVA_DIR, exist_ok=True)
    for f in glob.glob(os.path.join(JAVA_DIR, "*.kt")):
        os.remove(f)
    if os.path.exists(RES_DIR):
        for r, _, files in os.walk(RES_DIR):
            for f in files:
                if f.startswith("ic_launcher"):
                    os.remove(os.path.join(r, f))
            if os.path.basename(r) in ("values", "values-night"):
                for sf in ("styles.xml", "themes.xml"):
                    sp = os.path.join(r, sf)
                    if os.path.exists(sp):
                        with open(sp, "r", encoding="utf-8") as fh:
                            t = fh.read()
                        if "windowKeepScreenOn" in t:
                            with open(sp, "w", encoding="utf-8") as fh:
                                fh.write(t.replace("windowKeepScreenOn", "android:keepScreenOn"))


def write(rel, txt):
    p = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(txt.lstrip("\n"))


# ---------------------------------------------------------------------------
# Vector path helpers (the icon is generated from coordinates, not hand-typed paths)
# ---------------------------------------------------------------------------
def n(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def circle(cx, cy, r):
    return "M%s,%s m-%s,0 a%s,%s 0,1 1,%s,0 a%s,%s 0,1 1,-%s,0" % (n(cx), n(cy), n(r), n(r), n(r), n(2 * r), n(r), n(r), n(2 * r))


def rrect(x, y, w, h, r):
    return ("M%s,%s h%s a%s,%s 0,0 1 %s,%s v%s a%s,%s 0,0 1 -%s,%s h-%s a%s,%s 0,0 1 -%s,-%s v-%s a%s,%s 0,0 1 %s,-%s z" % (
        n(x + r), n(y), n(w - 2 * r), n(r), n(r), n(r), n(r), n(h - 2 * r), n(r), n(r), n(r), n(r), n(w - 2 * r),
        n(r), n(r), n(r), n(r), n(h - 2 * r), n(r), n(r), n(r), n(r)))


def tri(a, b, c):
    return "M%s,%s L%s,%s L%s,%s z" % (n(a[0]), n(a[1]), n(b[0]), n(b[1]), n(c[0]), n(c[1]))


def fill_path(path_data, color, extra=""):
    return '        <path android:fillColor="%s" %s android:pathData="%s"/>\n' % (color, extra, path_data)


# Palette from the app icon brief (plus the lighter tones used by the mosaic facets)
ORANGE = "#FF6D00"
GOLD = "#FFB300"
CRIMSON = "#E53935"
TEAL = "#00ACC1"
SKY = "#4FC3E8"
MAROON = "#8E1B3A"
PINK = "#F0466B"
ANT = "#FF9A1A"

import math
import random

K = 0.11  # reference artwork (1024 px) -> 108dp adaptive viewport


def T(x, y):
    return (54 + (x - 512) * K, 54 + (y - 510) * K)


def bez(p0, p1, p2, p3, steps=10):
    pts = []
    for i in range(1, steps + 1):
        t = i / float(steps)
        pts.append((
            (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t * t * p2[0] + t ** 3 * p3[0],
            (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def rr_pts(x, y, w, h, r, steps=6):
    pts = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90.0 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def poly_path(pts):
    return "M" + " L".join("%s,%s" % (n(p[0]), n(p[1])) for p in pts) + " z"


def icon_ops():
    """Icon as drawing ops in 108dp space: used for the XML and for the preview renderer."""
    ops = []
    rnd = random.Random(7)

    def tp(pts):
        return [T(px, py) for px, py in pts]

    # base stand (mosaic orange/gold) and foot
    ops.append({"t": "poly", "pts": tp([(412, 760), (612, 760), (600, 796), (424, 796)]), "fill": ORANGE})
    ops.append({"t": "poly", "pts": tp([(412, 760), (540, 760), (500, 796), (424, 796)]), "fill": GOLD})
    ops.append({"t": "poly", "pts": tp(rr_pts(393, 786, 237, 24, 12)), "fill": GOLD})
    # hub dome and rabbit-ear antennas
    dome = [(465 + 52 - 52 * math.cos(math.radians(a)), 394 - 52 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
    ops.append({"t": "poly", "pts": tp(dome), "fill": ORANGE})
    ops.append({"t": "line", "pts": tp([(498, 372), (415, 280)]), "color": ANT, "w": 18 * K})
    ops.append({"t": "line", "pts": tp([(540, 372), (620, 237)]), "color": ANT, "w": 18 * K})
    ops.append({"t": "circle", "c": T(415, 280), "r": 28 * K, "fill": ANT})
    ops.append({"t": "circle", "c": T(620, 237), "r": 28 * K, "fill": ANT})

    # TV body = low-poly mosaic clipped to a rounded rectangle
    x0, x1, y0, y1 = 243, 781, 390, 767
    ops.append({"t": "clip", "pts": tp(rr_pts(x0, y0, x1 - x0, y1 - y0, 46))})
    ops.append({"t": "poly", "pts": tp([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), "fill": ORANGE, "clip": True})
    xs = [243, 300, 360, 425, 490, 555, 620, 690, 745, 781]
    ys = [390, 450, 515, 580, 645, 710, 767]
    grid = []
    for j, yy in enumerate(ys):
        row = []
        for i, xx in enumerate(xs):
            jx = 0 if i in (0, len(xs) - 1) else rnd.randint(-20, 20)
            jy = 0 if j in (0, len(ys) - 1) else rnd.randint(-20, 20)
            row.append((xx + jx, yy + jy))
        grid.append(row)

    def pick(u, v):
        if v > 0.72:
            pal = [ORANGE, "#F57C00", "#FF8A1F", "#F4511E", GOLD, "#F99D1C"] + ([TEAL, "#1AA7BD", "#2FA3B5"] if u > 0.66 else [])
        elif u < 0.33 and v < 0.55:
            pal = [SKY, TEAL, "#26A6C4", "#5BC8E8"]
        elif v < 0.34 and u > 0.84:
            pal = [MAROON, "#A31D3F"]
        elif u > 0.66 and v < 0.55:
            pal = [CRIMSON, "#EC2F4B", "#D81E45", PINK]
        elif u > 0.66:
            pal = [TEAL, "#1AA7BD", "#2F8EA0"]
        elif u < 0.22:
            pal = [CRIMSON, "#EF5350", TEAL, "#E8433F"]
        elif v < 0.5:
            pal = [ORANGE, "#F4511E", CRIMSON, GOLD, "#FF8F00"]
        else:
            pal = [ORANGE, GOLD, "#F4511E", TEAL]
        return rnd.choice(pal)

    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            tris = [(a, b, c), (a, c, d)] if rnd.random() < 0.5 else [(a, b, d), (b, c, d)]
            for tri_pts in tris:
                u = sum(p[0] for p in tri_pts) / 3.0
                v = sum(p[1] for p in tri_pts) / 3.0
                col = pick((u - x0) / float(x1 - x0), (v - y0) / float(y1 - y0))
                ops.append({"t": "poly", "pts": tp(list(tri_pts)), "fill": col, "clip": True})

    # white gamepad silhouette (shoulder bumps, long grips, bottom notch)
    pad = [(345, 470)]
    pad += bez((345, 470), (343, 450), (355, 442), (372, 442))
    pad += [(395, 442)]
    pad += bez((395, 442), (408, 442), (413, 450), (414, 460))
    pad += [(612, 460)]
    pad += bez((612, 460), (613, 450), (618, 442), (631, 442))
    pad += [(654, 442)]
    pad += bez((654, 442), (671, 442), (683, 450), (681, 470))
    pad += bez((681, 470), (706, 480), (726, 560), (726, 650))
    pad += bez((726, 650), (726, 700), (720, 725), (694, 726))
    pad += bez((694, 726), (672, 727), (665, 712), (655, 690))
    pad += bez((655, 690), (638, 645), (610, 630), (570, 630))
    pad += [(455, 630)]
    pad += bez((455, 630), (414, 630), (386, 645), (369, 690))
    pad += bez((369, 690), (359, 712), (352, 727), (330, 726))
    pad += bez((330, 726), (304, 725), (298, 700), (298, 650))
    pad += bez((298, 650), (298, 560), (318, 480), (345, 470))
    ops.append({"t": "poly", "pts": tp(pad), "fill": "#FFFFFF"})

    # D-pad (teal plus)
    cx, cy, arm, th = 375, 524, 33, 14
    plus = [(cx - th, cy - arm), (cx + th, cy - arm), (cx + th, cy - th), (cx + arm, cy - th), (cx + arm, cy + th), (cx + th, cy + th),
            (cx + th, cy + arm), (cx - th, cy + arm), (cx - th, cy + th), (cx - arm, cy + th), (cx - arm, cy - th), (cx - th, cy - th)]
    ops.append({"t": "poly", "pts": tp(plus), "fill": TEAL})
    # 4 action buttons
    for bx, by, col in ((648, 502, PINK), (648, 545, PINK), (626, 523, PINK), (670, 523, PINK)):
        ops.append({"t": "circle", "c": T(bx, by), "r": 13 * K, "fill": col})
    # 2 analog thumbstick rings
    for rx in (445, 579):
        ops.append({"t": "circle", "c": T(rx, 583), "r": 19 * K, "fill": "#FFFFFF", "stroke": TEAL, "sw": 7 * K})
        ops.append({"t": "circle", "c": T(rx, 583), "r": 8 * K, "fill": "#FFFFFF", "stroke": TEAL, "sw": 4 * K})
    # small orange dash and tick marks
    ops.append({"t": "line", "pts": tp([(497, 606), (523, 606)]), "color": ORANGE, "w": 5 * K})
    ops.append({"t": "line", "pts": tp([(425, 486), (430, 498)]), "color": TEAL, "w": 5 * K})
    ops.append({"t": "line", "pts": tp([(599, 486), (594, 498)]), "color": PINK, "w": 5 * K})
    # teal play-button emblem, upper center
    ops.append({"t": "circle", "c": T(512, 497), "r": 27 * K, "fill": TEAL})
    ops.append({"t": "poly", "pts": tp([(503, 483), (503, 511), (527, 497)]), "fill": "#FFFFFF"})
    return ops


def build_foreground():
    out = ['<?xml version="1.0" encoding="utf-8"?>\n',
           '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n',
           '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n']
    in_group = False
    for op in icon_ops():
        if op["t"] == "clip":
            out.append('    <group>\n        <clip-path android:pathData="%s"/>\n' % poly_path(op["pts"]))
            in_group = True
            continue
        if in_group and not op.get("clip"):
            out.append('    </group>\n')
            in_group = False
        if op["t"] == "poly":
            out.append(fill_path(poly_path(op["pts"]), op["fill"]))
        elif op["t"] == "circle":
            extra = ('android:strokeColor="%s" android:strokeWidth="%s"' % (op["stroke"], n(op["sw"]))) if "stroke" in op else ""
            out.append(fill_path(circle(op["c"][0], op["c"][1], op["r"]), op["fill"], extra))
        elif op["t"] == "line":
            d = "M" + " L".join("%s,%s" % (n(p[0]), n(p[1])) for p in op["pts"])
            out.append('        <path android:fillColor="#00000000" android:strokeColor="%s" android:strokeWidth="%s" android:strokeLineCap="round" android:pathData="%s"/>\n' % (op["color"], n(op["w"]), d))
    if in_group:
        out.append('    </group>\n')
    out.append('</vector>\n')
    return "".join(out)


def build_background():
    # Fully transparent: no white (or any) backdrop behind the TV artwork.
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n'
            '    <path android:fillColor="#00000000" android:pathData="M0,0h108v108h-108z"/>\n'
            '</vector>\n')


STRINGS = r'''<?xml version="1.0" encoding="utf-8"?>
<resources><string name="app_name">TV GAMEPAD</string></resources>
'''

IC_BG = build_background()
IC_FG = build_foreground()

IC_NOTIF = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M12,3v18l5.5,-5l-11,-8M12,21l5.5,-5l-11,3M12,3l5.5,5l-11,8"/>
</vector>
'''

IC_ANY = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
'''

BT_SERVICE_KT = r'''package com.neonpad.gamepad

import android.Manifest
import android.annotation.SuppressLint
import android.app.*
import android.bluetooth.*
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Binder
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import java.util.concurrent.Executors

class BluetoothHidService : Service() {
    enum class ConnState { DISCONNECTED, CONNECTING, CONNECTED }
    inner class LocalBinder : Binder() { fun getService(): BluetoothHidService = this@BluetoothHidService }

    private val binder = LocalBinder()
    private val executor = Executors.newSingleThreadExecutor()
    private val svcHandler = Handler(Looper.getMainLooper())
    private var btAdapter: BluetoothAdapter? = null
    private var hidDevice: BluetoothHidDevice? = null
    private var hostDevice: BluetoothDevice? = null
    private var isAppRegistered = false
    private var autoReconnectArmed = false
    private var connState = ConnState.DISCONNECTED
    private var stateListener: ((ConnState, String?) -> Unit)? = null
    private val prefs by lazy { getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE) }

    companion object {
        const val PREFS_NAME = "tv_gamepad_prefs_v11"
        private const val KEY_LAST_BT = "last_bt_addr"
        private const val NOTIF_ID = 7111
        private const val CH_ID = "tv_gamepad_hid"

        val HID_REPORT_DESC = byteArrayOf(
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x05.toByte(), 0xA1.toByte(), 0x01.toByte(),
            0x85.toByte(), 0x01.toByte(),
            0x05.toByte(), 0x09.toByte(), 0x19.toByte(), 0x01.toByte(), 0x29.toByte(), 0x10.toByte(),
            0x15.toByte(), 0x00.toByte(), 0x25.toByte(), 0x01.toByte(), 0x75.toByte(), 0x01.toByte(),
            0x95.toByte(), 0x10.toByte(), 0x81.toByte(), 0x02.toByte(),
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x39.toByte(), 0x15.toByte(), 0x00.toByte(),
            0x25.toByte(), 0x07.toByte(), 0x35.toByte(), 0x00.toByte(), 0x46.toByte(), 0x3B.toByte(),
            0x01.toByte(), 0x65.toByte(), 0x14.toByte(), 0x75.toByte(), 0x04.toByte(), 0x95.toByte(),
            0x01.toByte(), 0x81.toByte(), 0x42.toByte(), 0x75.toByte(), 0x04.toByte(), 0x95.toByte(),
            0x01.toByte(), 0x81.toByte(), 0x03.toByte(),
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x30.toByte(), 0x09.toByte(), 0x31.toByte(),
            0x09.toByte(), 0x32.toByte(), 0x15.toByte(), 0x81.toByte(), 0x25.toByte(), 0x7F.toByte(),
            0x75.toByte(), 0x08.toByte(), 0x95.toByte(), 0x03.toByte(), 0x81.toByte(), 0x02.toByte(),
            0xC0.toByte(),
            0x05.toByte(), 0x0C.toByte(), 0x09.toByte(), 0x01.toByte(), 0xA1.toByte(), 0x01.toByte(),
            0x85.toByte(), 0x02.toByte(), 0x15.toByte(), 0x00.toByte(), 0x26.toByte(), 0x9C.toByte(),
            0x02.toByte(), 0x19.toByte(), 0x00.toByte(), 0x2A.toByte(), 0x9C.toByte(), 0x02.toByte(),
            0x75.toByte(), 0x10.toByte(), 0x95.toByte(), 0x01.toByte(), 0x81.toByte(), 0x00.toByte(),
            0xC0.toByte(),
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x06.toByte(), 0xA1.toByte(), 0x01.toByte(),
            0x85.toByte(), 0x03.toByte(),
            0x05.toByte(), 0x07.toByte(), 0x19.toByte(), 0xE0.toByte(), 0x29.toByte(), 0xE7.toByte(),
            0x15.toByte(), 0x00.toByte(), 0x25.toByte(), 0x01.toByte(), 0x75.toByte(), 0x01.toByte(),
            0x95.toByte(), 0x08.toByte(), 0x81.toByte(), 0x02.toByte(),
            0x95.toByte(), 0x01.toByte(), 0x75.toByte(), 0x08.toByte(), 0x81.toByte(), 0x01.toByte(),
            0x95.toByte(), 0x06.toByte(), 0x75.toByte(), 0x08.toByte(), 0x15.toByte(), 0x00.toByte(),
            0x25.toByte(), 0x65.toByte(), 0x05.toByte(), 0x07.toByte(), 0x19.toByte(), 0x00.toByte(),
            0x29.toByte(), 0x65.toByte(), 0x81.toByte(), 0x00.toByte(),
            0xC0.toByte()
        )
    }

    override fun onCreate() { super.onCreate(); startNotif(); initBluetooth() }
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int { if (hidDevice == null) initBluetooth(); return START_NOT_STICKY }
    override fun onBind(intent: Intent?): IBinder = binder
    override fun onTaskRemoved(rootIntent: Intent?) { shutdownAndExit(); super.onTaskRemoved(rootIntent) }
    override fun onDestroy() { cleanupHid(); super.onDestroy() }

    fun setStateListener(l: ((ConnState, String?) -> Unit)?) { stateListener = l; l?.invoke(connState, safeName(hostDevice)) }
    fun getConnectionState() = connState
    fun getConnectedDeviceName() = safeName(hostDevice)
    fun getLastDeviceAddress(): String? = prefs.getString(KEY_LAST_BT, null)

    fun hasBtPermissions(): Boolean = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
        checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED &&
            checkSelfPermission(Manifest.permission.BLUETOOTH_SCAN) == PackageManager.PERMISSION_GRANTED &&
            checkSelfPermission(Manifest.permission.BLUETOOTH_ADVERTISE) == PackageManager.PERMISSION_GRANTED
    } else {
        checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) == PackageManager.PERMISSION_GRANTED
    }

    fun initBluetooth() {
        if (!hasBtPermissions()) return
        val adapter = (getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter ?: return
        btAdapter = adapter
        if (!adapter.isEnabled || hidDevice != null) return
        try { adapter.getProfileProxy(this, profileListener, BluetoothProfile.HID_DEVICE) } catch (_: SecurityException) {}
    }

    fun getAdapter(): BluetoothAdapter? {
        if (!hasBtPermissions()) return null
        if (btAdapter == null) btAdapter = (getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter
        return btAdapter
    }

    @SuppressLint("MissingPermission")
    fun getPairedDevices(): List<BluetoothDevice> {
        val adapter = getAdapter() ?: return emptyList()
        return try { adapter.bondedDevices?.toList() ?: emptyList() } catch (_: SecurityException) { emptyList() }
    }

    @SuppressLint("MissingPermission")
    fun startDiscovery(): Boolean {
        val adapter = getAdapter() ?: return false
        return try { if (adapter.isDiscovering) adapter.cancelDiscovery(); adapter.startDiscovery() } catch (_: SecurityException) { false }
    }

    @SuppressLint("MissingPermission")
    fun cancelDiscovery() {
        val adapter = getAdapter() ?: return
        try { if (adapter.isDiscovering) adapter.cancelDiscovery() } catch (_: SecurityException) {}
    }

    @SuppressLint("MissingPermission")
    fun connectToDevice(device: BluetoothDevice): Boolean {
        if (!hasBtPermissions()) return false
        cancelDiscovery()
        val hid = hidDevice ?: run { initBluetooth(); return false }
        if (!isAppRegistered) registerHidApp()
        return try {
            hostDevice = device; connState = ConnState.CONNECTING; notifyState()
            hid.connect(device)
        } catch (_: SecurityException) { connState = ConnState.DISCONNECTED; notifyState(); false }
    }

    /** App start: quietly reconnect to the last paired TV (waits for the HID profile if it is not ready yet). */
    fun autoReconnect() {
        if (getLastDeviceAddress() == null || connState != ConnState.DISCONNECTED) return
        if (hidDevice != null && isAppRegistered) svcHandler.postDelayed({ if (connState == ConnState.DISCONNECTED) reconnectLastDevice() }, 300L)
        else autoReconnectArmed = true
    }

    fun reconnectLastDevice(): Boolean {
        val addr = getLastDeviceAddress() ?: return false
        val dev = getPairedDevices().firstOrNull { it.address == addr } ?: return false
        return connectToDevice(dev)
    }

    @SuppressLint("MissingPermission")
    fun disconnectCurrent() {
        if (!hasBtPermissions()) return
        sendNeutralAll()
        val hid = hidDevice; val dev = hostDevice
        if (hid != null && dev != null) try { hid.disconnect(dev) } catch (_: SecurityException) {}
        hostDevice = null; connState = ConnState.DISCONNECTED; notifyState()
    }

    @SuppressLint("MissingPermission")
    fun sendGamepadReport(buttons: Int, hat: Int = 8, x: Int = 0, y: Int = 0, z: Int = 0) {
        if (!hasBtPermissions() || connState != ConnState.CONNECTED) return
        val hid = hidDevice ?: return; val dev = hostDevice ?: return
        val rep = byteArrayOf(
            (buttons and 0xFF).toByte(),
            ((buttons ushr 8) and 0xFF).toByte(),
            (if (hat in 0..7) hat else 8).toByte(),
            x.coerceIn(-127, 127).toByte(),
            y.coerceIn(-127, 127).toByte(),
            z.coerceIn(-127, 127).toByte()
        )
        try { hid.sendReport(dev, 1, rep) } catch (_: SecurityException) {}
    }

    @SuppressLint("MissingPermission")
    fun sendConsumerBack(pressed: Boolean) {
        if (!hasBtPermissions() || connState != ConnState.CONNECTED) return
        val hid = hidDevice ?: return; val dev = hostDevice ?: return
        val rep = if (pressed) byteArrayOf(0x24.toByte(), 0x02.toByte()) else byteArrayOf(0x00.toByte(), 0x00.toByte())
        try { hid.sendReport(dev, 2, rep) } catch (_: SecurityException) {}
    }

    @SuppressLint("MissingPermission")
    fun sendKeyboardKey(keyCode: Int) {
        if (!hasBtPermissions() || connState != ConnState.CONNECTED) return
        val hid = hidDevice ?: return; val dev = hostDevice ?: return
        val rep = byteArrayOf(
            0x00.toByte(), 0x00.toByte(), (keyCode and 0xFF).toByte(),
            0x00.toByte(), 0x00.toByte(), 0x00.toByte(), 0x00.toByte(), 0x00.toByte()
        )
        try { hid.sendReport(dev, 3, rep) } catch (_: SecurityException) {}
    }

    fun sendKeyboardPulse(keyCode: Int, holdMs: Long = 80L) {
        sendKeyboardKey(keyCode)
        svcHandler.postDelayed({ sendKeyboardKey(0x00) }, holdMs)
    }

    fun sendNeutralAll() {
        sendGamepadReport(0, 8, 0, 0, 0)
        sendConsumerBack(false)
        sendKeyboardKey(0x00)
    }

    fun shutdownAndExit() {
        cancelDiscovery()
        cleanupHid()
        try { stopForeground(STOP_FOREGROUND_REMOVE) } catch (_: Exception) {}
        stopSelf()
    }

    @SuppressLint("MissingPermission")
    private fun cleanupHid() {
        if (hasBtPermissions()) {
            sendNeutralAll()
            val hid = hidDevice; val dev = hostDevice
            if (hid != null && dev != null) try { hid.disconnect(dev) } catch (_: Exception) {}
            if (hid != null && isAppRegistered) try { hid.unregisterApp() } catch (_: Exception) {}
            try { if (hid != null) btAdapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE, hid) } catch (_: Exception) {}
        }
        isAppRegistered = false; hidDevice = null; hostDevice = null; connState = ConnState.DISCONNECTED; notifyState()
    }

    private fun startNotif() {
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        nm.createNotificationChannel(NotificationChannel(CH_ID, "TV GAMEPAD HID", NotificationManager.IMPORTANCE_LOW))
        val n = Notification.Builder(this, CH_ID).setContentTitle("TV GAMEPAD")
            .setContentText("Bluetooth HID Active").setSmallIcon(R.drawable.ic_bt_notif).setOngoing(true).build()
        try { startForeground(NOTIF_ID, n) } catch (_: Exception) {}
    }

    @SuppressLint("MissingPermission")
    private fun registerHidApp() {
        if (!hasBtPermissions()) return
        val hid = hidDevice ?: return
        val sdp = BluetoothHidDeviceAppSdpSettings("Wireless Controller", "Composite Gamepad & Hotkeys", "TV GAMEPAD", BluetoothHidDevice.SUBCLASS2_GAMEPAD, HID_REPORT_DESC)
        try { hid.registerApp(sdp, null, null, executor, hidCallback) } catch (_: SecurityException) {}
    }

    private val profileListener = object : BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile: Int, proxy: BluetoothProfile?) {
            if (profile == BluetoothProfile.HID_DEVICE && proxy is BluetoothHidDevice) { hidDevice = proxy; registerHidApp() }
        }
        override fun onServiceDisconnected(profile: Int) {
            if (profile == BluetoothProfile.HID_DEVICE) { hidDevice = null; isAppRegistered = false; connState = ConnState.DISCONNECTED; notifyState() }
        }
    }

    private val hidCallback = object : BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            isAppRegistered = registered; if (registered && pluggedDevice != null) hostDevice = pluggedDevice
            if (registered && autoReconnectArmed) { autoReconnectArmed = false; svcHandler.postDelayed({ if (connState == ConnState.DISCONNECTED) reconnectLastDevice() }, 500L) }
        }
        @SuppressLint("MissingPermission")
        override fun onConnectionStateChanged(device: BluetoothDevice?, state: Int) {
            when (state) {
                BluetoothProfile.STATE_CONNECTED -> {
                    hostDevice = device; connState = ConnState.CONNECTED
                    device?.address?.let { prefs.edit().putString(KEY_LAST_BT, it).apply() }
                    sendNeutralAll()
                }
                BluetoothProfile.STATE_CONNECTING -> { hostDevice = device; connState = ConnState.CONNECTING }
                else -> { hostDevice = null; connState = ConnState.DISCONNECTED }
            }
            notifyState()
        }
    }

    @SuppressLint("MissingPermission")
    private fun safeName(d: BluetoothDevice?): String? = if (d == null || !hasBtPermissions()) null else try { d.name ?: d.address } catch (_: SecurityException) { null }
    private fun notifyState() { stateListener?.invoke(connState, safeName(hostDevice)) }
}
'''

MACRO_KT = r'''package com.neonpad.gamepad

import android.os.Handler
import android.os.Looper

data class GameSpec(val id: String, val chip: String, val supers: List<String?>, val hasAbc: Boolean, val roster: List<String>)

object MoveCatalog {
    const val BTN_A = 0x0001; const val BTN_B = 0x0002; const val BTN_C = 0x0008; const val BTN_D = 0x0010
    const val BTN_X = 0x0008; const val BTN_Y = 0x0010; const val BTN_L1 = 0x0040; const val BTN_R1 = 0x0080
    const val BTN_L2 = 0x0100; const val BTN_R2 = 0x0200
    const val BTN_COIN = 0x0400
    const val BTN_START = 0x0800
    const val BTN_L3 = 0x2000
    const val BTN_R3 = 0x4000
    const val KEY_SPACE = 0x2C

    // Motions (facing right: L = back, R = forward). A final "+X" token means direction and button together.
    private const val QCF = "D DF R"
    private const val QCB = "D DB L"
    private const val HCF = "L DB D DF R"
    private const val HCB = "R DF D DB L"
    private const val DPM = "R D DF"
    private const val F360 = "R DF D DB L UB U UF"

    // ------------------------------------------------------------------ strictly isolated rosters (authentic arcade names)
    private val r97 = listOf("KYO", "BENIMARU", "GORO DAIMON", "TERRY", "RYO", "ROBERT", "YURI", "LEONA", "RALF", "CLARK", "ATHENA", "SIE KENSOU", "CHIN", "KIM", "CHANG", "CHOI", "MAI", "IORI", "CHIZURU", "SHINGO", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "OROCHI", "O. IORI", "O. LEONA", "O. YASHIRO", "O. SHERMIE", "O. CHRIS")
    private val r98 = listOf("KYO", "BENIMARU", "GORO DAIMON", "TERRY", "RYO", "ROBERT", "TAKUMA", "YURI", "LEONA", "RALF", "CLARK", "ATHENA", "SIE KENSOU", "CHIN", "KIM", "CHANG", "CHOI", "MAI", "IORI", "MATURE", "VICE", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "HEIDERN", "SAISYU", "LUCKY", "BRIAN", "RUGAL")
    private val r99 = listOf("K'", "MAXIMA", "WHIP", "KYO", "IORI", "BENIMARU", "SHINGO", "TERRY", "RYO", "ROBERT", "YURI", "TAKUMA", "ATHENA", "SIE KENSOU", "BAO", "KIM", "CHOI", "CHANG", "JHUN", "LEONA", "RALF", "CLARK", "MAI", "BLUE MARY", "KASUMI TODOH", "LI XIANGFEI", "KRIZALID", "KYO-1", "KYO-2")
    private val r2001 = listOf("K'", "MAXIMA", "WHIP", "LIN", "KYO", "IORI", "BENIMARU", "GORO DAIMON", "TERRY", "RYO", "ROBERT", "YURI", "TAKUMA", "ATHENA", "SIE KENSOU", "BAO", "KIM", "CHOI", "CHANG", "MAY LEE", "LEONA", "RALF", "CLARK", "HEIDERN", "MAI", "BLUE MARY", "HINAKO", "LI XIANGFEI", "KULA", "ANGEL", "FOXY", "K9999", "VANESSA", "RAMON", "SETH", "IGNIZ", "ZERO")
    private val r2002 = listOf("KYO", "KUSANAGI", "BENIMARU", "GORO DAIMON", "TERRY", "RYO", "ROBERT", "TAKUMA", "LEONA", "RALF", "CLARK", "ATHENA", "SIE KENSOU", "CHIN", "KIM", "JHUN", "CHANG", "MAI", "YURI", "MAY LEE", "KING", "IORI", "MATURE", "VICE", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "K'", "MAXIMA", "WHIP", "K9999", "ANGEL", "KULA", "RUGAL", "GOENITZ", "SHINGO", "GEESE", "O. IORI", "OROCHI", "O. YASHIRO", "O. SHERMIE", "O. CHRIS")
    private val r2002third = (r2002 + listOf("BAO", "O. LEONA", "IGNIZ", "ZERO", "KRIZALID")).distinct()
    private val r2003 = listOf("ASH", "DUO LON", "SHEN WOO", "ADELHEID", "MUKAI", "KYO", "IORI", "TERRY", "RYO", "MAI", "K9999", "KULA", "CHIZURU")
    private val r2004 = listOf("KUSANAGI", "KYO", "IORI", "K9999", "KULA", "ANGEL", "MAI", "TERRY", "RYO", "ROBERT", "YURI", "ATHENA", "SIE KENSOU", "BAO", "KIM", "CHOI", "CHANG", "BENIMARU", "GORO DAIMON", "LEONA", "RALF", "CLARK", "WHIP", "VANESSA", "RAMON", "SETH", "CHRIS", "SHERMIE", "YASHIRO", "O. CHRIS", "O. SHERMIE", "O. YASHIRO", "O. IORI", "O. LEONA", "BLUE MARY", "YAMAZAKI", "BILLY", "RUGAL", "OMEGA RUGAL", "GEESE", "KRAUSER", "MR. BIG", "MAXIMA", "TAKUMA", "HINAKO", "JHUN")
    private val r2005 = (listOf("KYO", "IORI", "K9999", "KULA", "KUSANAGI", "O. IORI", "O. LEONA", "OMEGA RUGAL", "OROCHI", "IGNIZ", "ZERO", "KRIZALID") + r2004).distinct()
    private val rXI = listOf("ASH", "OSWALD", "ELISABETH", "SHEN WOO", "DUO LON", "ADELHEID", "MUKAI", "MAGAKI", "SHINGO", "TIZOC", "B. JENET", "KYO", "IORI", "TERRY", "RYO", "K9999", "KULA", "GEESE", "MR. BIG")
    private val rROD = listOf("BILLY", "JIMMY", "LYNN", "RADEL", "ANNIE", "CASSANDRA", "ONI", "PEPE", "PUPA", "SONIA", "ELIAS", "MR. JONES", "ABUBO", "JOHANN")
    private val rSF = listOf("RYU", "KEN", "AKUMA", "CHUN-LI", "GUILE", "SAGAT", "M. BISON", "CAMMY", "ZANGIEF", "DHALSIM", "VEGA", "BLANKA")
    private val rDD = listOf("BILLY", "JIMMY", "ABOBO", "BURNOV", "MARIAN", "SHU")
    private val rS3 = listOf("KAG", "FAL", "KON", "RED", "BYA", "OKU")
    private val rTK = listOf("HEIHACHI", "PAUL", "LAW", "KING", "HWOARANG", "NINA", "EDDY", "BRYAN")

    // Power buttons (ABC) are on by default only on the power-up games.
    val games = listOf(
        GameSpec("97", "'97", listOf("DM", "SDM", null), true, r97),
        GameSpec("98", "'98", listOf("DM", "SDM", null), true, r98),
        GameSpec("99", "'99", listOf("DM", "SDM", null), true, r99),
        GameSpec("2001", "2001", listOf("DM", "SDM", null), true, r2001),
        GameSpec("2002", "2002", listOf("DM", "SDM", "HSDM"), true, r2002),
        GameSpec("2002-3rd", "2002-3rd", listOf("DM", "SDM", "HSDM"), true, r2002third),
        GameSpec("2003", "2003", listOf("DM", "LDM", null), false, r2003),
        GameSpec("2004", "2004", listOf("DM", "SDM", "HSDM"), true, r2004),
        GameSpec("2005", "2005 (10th)", listOf("DM", "SDM", "HSDM"), true, r2005),
        GameSpec("XI", "XI", listOf("DM", "SDM", "LDM"), false, rXI),
        GameSpec("ROD", "ROD", listOf("DM", "SDM", null), false, rROD),
        GameSpec("SF", "Street Fighter", listOf("SP1", "SP2", "SUPER"), false, rSF),
        GameSpec("DD", "Double Dragon", listOf("SP1", "SP2", "HYPER"), false, rDD),
        GameSpec("S3", "Sengoku 3", listOf("SP1", "SP2", "OUGI"), false, rS3),
        GameSpec("TK", "Tekken", listOf("SP1", "SP2", "RAGE"), false, rTK)
    )

    private fun t(a: String, b: String, c: String) = Triple(a, b, c)

    // Command patterns for characters whose exact input could not be confirmed (DM, SDM, HSDM).
    private val projectile = t("$QCF $QCF+A", "$QCF $QCF+AC", "$QCB $QCB+BD")
    private val fireHcf = t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCF $QCF+BD")
    private val crossHcb = t("$QCF $HCB+A", "$QCF $HCB+AC", "$QCB $QCB+BD")
    private val backQcb = t("$QCB $QCB+A", "$QCB $QCB+AC", "$QCF $QCF+BD")
    private val grappler = t("$HCB $HCB+A", "$HCB $HCB+AC", "$F360+BD")
    private val kickQcf = t("$QCF $QCF+B", "$QCF $QCF+BD", "$QCB $QCB+AC")

    // Sequences below the "Verified" mark come from the KOF 2002 move lists (GameFAQs / your list); the rest use the command patterns above.
    private val kofMoves: Map<String, Triple<String, String, String>> = mapOf(
        // Verified
        "KYO" to t("$QCB $HCF+C", "$QCB $HCF+AC", "L D R+BD"),
        "KUSANAGI" to t("$QCB $HCF+C", "$QCB $HCF+AC", "$QCB $HCF+AC"),
        "MAY LEE" to t("$QCF $QCF+B", "$QCF $QCF+AC", "B C R B C"),
        "KULA" to t("$QCF $QCF+A", "$HCB $HCB+AC", "AC BD ABC"),
        "K9999" to t("$QCF $QCF+A", "$QCF $QCF+BD", "U DF D DB U+ABCD"),
        "ANGEL" to t("$QCB $QCF+B", "$QCB $QCF+BD", "L R D DF+BCD"),
        "FOXY" to t("$QCF $QCF+B", "$QCF $QCF+BD", "$QCF $QCF+BD"),
        "RUGAL" to t("$HCF $HCF+B", "$HCF $HCF+BD", "R DF D DB L R DF D DB L+AC"),
        "OMEGA RUGAL" to t("$HCF $HCF+B", "$HCF $HCF+BD", "R DF D DB L R DF D DB L+AC"),
        "O. IORI" to t("$QCB $QCF+A", "$QCB $QCF+AC", "L R DF D DB L+AC"),
        "GOENITZ" to t("$QCF $QCF+A", "$QCF $QCF+AC", "D DB L DB D DF R+BD"),
        // Command patterns
        "KYO-1" to t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCB $HCF+AC"),
        "KYO-2" to t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCB $HCF+AC"),
        "IORI" to crossHcb, "BENIMARU" to projectile, "GORO DAIMON" to grappler, "TERRY" to fireHcf,
        "RYO" to crossHcb, "ROBERT" to t("$QCF $HCB+B", "$QCF $HCB+BD", "$QCB $QCB+BD"), "TAKUMA" to projectile, "YURI" to kickQcf,
        "LEONA" to t("$QCB $QCB+B", "$QCB $QCB+BD", "$QCF $QCF+BD"), "RALF" to projectile, "CLARK" to grappler,
        "ATHENA" to projectile, "SIE KENSOU" to projectile, "BAO" to projectile, "CHIN" to backQcb, "KIM" to kickQcf,
        "JHUN" to kickQcf, "CHANG" to grappler, "CHOI" to backQcb, "MAI" to t("$QCB $QCB+B", "$QCB $QCB+BD", "$QCF $QCF+BD"),
        "KING" to kickQcf, "MATURE" to backQcb, "VICE" to backQcb, "YASHIRO" to projectile, "SHERMIE" to kickQcf,
        "CHRIS" to projectile, "BILLY" to projectile, "YAMAZAKI" to projectile, "BLUE MARY" to kickQcf,
        "O. YASHIRO" to projectile, "O. SHERMIE" to kickQcf, "O. CHRIS" to projectile, "O. LEONA" to backQcb,
        "OROCHI" to t("$QCF $QCF+A", "$QCB $QCF+AC", "$QCF $QCB+BD"), "K'" to fireHcf, "MAXIMA" to backQcb, "WHIP" to kickQcf,
        "SHINGO" to projectile, "GEESE" to t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCF $QCF+BD"), "HEIDERN" to projectile,
        "SAISYU" to fireHcf, "LUCKY" to projectile, "BRIAN" to grappler, "CHIZURU" to backQcb, "KASUMI TODOH" to projectile,
        "LI XIANGFEI" to kickQcf, "KRIZALID" to projectile, "LIN" to backQcb, "SETH" to kickQcf, "VANESSA" to kickQcf,
        "RAMON" to grappler, "HINAKO" to grappler, "IGNIZ" to projectile, "ZERO" to projectile, "KRAUSER" to fireHcf,
        "MR. BIG" to projectile, "ASH" to projectile, "DUO LON" to projectile, "SHEN WOO" to projectile,
        "ADELHEID" to kickQcf, "MUKAI" to projectile, "MAGAKI" to projectile, "OSWALD" to projectile,
        "ELISABETH" to kickQcf, "TIZOC" to grappler, "B. JENET" to kickQcf
    )

    // Street Fighter: A/B = weak punch/kick, C = strong punch. "TOKEN*N" holds a token for N steps (charge moves).
    private val sfMoves = mapOf(
        "RYU" to t("$QCF+C", "$DPM+C", "$QCF $QCF+C"),
        "KEN" to t("$QCF+C", "$DPM+C", "$QCF $QCF+C"),
        "AKUMA" to t("$QCF+C", "$QCB+B", "A A R B C"),
        "CHUN-LI" to t("L*30 R+C", "D*30 U+B", "$QCF $QCF+C"),
        "GUILE" to t("L*30 R+C", "D*30 U+B", "L*30 R L R+B"),
        "SAGAT" to t("$QCF+C", "$DPM+C", "$QCF $QCF+B"),
        "M. BISON" to t("L*30 R+C", "L*30 R+B", "L*30 R L R+C"),
        "CAMMY" to t("$QCF+B", "$DPM+B", "$QCF $QCF+B"),
        "ZANGIEF" to t("$F360+C", "ABC", "$F360 $F360+C"),
        "DHALSIM" to t("$QCF+C", "$HCB+C", "$QCF $QCF+C"),
        "VEGA" to t("L*30 R+C", "D*30 U+B", "L*30 R L R+C"),
        "BLANKA" to t("L*30 R+C", "C*8", "L*30 R L R+C")
    )

    // Tekken: A = LP (1), B = RP (2), C = LK (3), D = RK (4). N = neutral frame, X+Y = pressed together.
    private val tekkenMoves = mapOf(
        "HEIHACHI" to t("R N D DF+B", "R D DF+A", "AD"),
        "PAUL" to t("$QCF+B", "R N D DF+B", "AB"),
        "LAW" to t("$QCF+C", "R N D DF+B", "BC"),
        "KING" to t("$QCF+B", "DF+A B", "AC"),
        "HWOARANG" to t("$QCB+D", "D DF+D", "AD"),
        "NINA" to t("D DF+A", "$QCF+B", "AB"),
        "EDDY" to t("D DB L+C", "DB+C", "BC"),
        "BRYAN" to t("$QCF+C", "$QCB+D", "AD")
    )

    fun getGame(id: String): GameSpec? = games.firstOrNull { it.id == id }

    fun getDefaultMoves(gameId: String, fighter: String): List<String> {
        val spec = getGame(gameId) ?: return listOf("", "", "")
        val mv = when (gameId) {
            "SF" -> sfMoves[fighter] ?: t("$QCF+C", "$DPM+C", "$QCF $QCF+C")
            "TK" -> tekkenMoves[fighter] ?: t("A", "B", "AB")
            "DD" -> t("$QCF+B", "$QCB+B", "$QCF $QCF+C")
            "S3" -> t("$QCF+A", "$QCB+B", "$QCF $QCF+C")
            "ROD" -> t("$QCF+A", "$QCF $QCF+B", "")
            else -> kofMoves[fighter] ?: projectile
        }
        return listOf(
            if (spec.supers[0] != null) mv.first else "",
            if (spec.supers[1] != null) mv.second else "",
            if (spec.supers[2] != null) (mv.third.ifEmpty { mv.second }) else ""
        )
    }
}

/**
 * Hold-to-fire macro engine with zero-gap start.
 * hold(): the first directional step fires immediately on touch down, the sequence runs at stepMs per step
 * (22 ms Normal / 32 ms Safe) and the FINAL frame is kept held until release() (finger lifted).
 * release(): cancels everything and sends a clean neutral frame (0, 8, 0, 0).
 */
class MacroEngine(private val onFrame: (Int, Int, Int, Int) -> Unit, private val onState: (Boolean) -> Unit) {
    private val macroHandler = Handler(Looper.getMainLooper())
    private val tasks = mutableListOf<Runnable>()
    var stepMs = 22L
    var isRunning = false; private set

    fun hold(seq: String, flip: Boolean) = start(seq, flip, 0L)

    /** One-shot preview used by the custom macro Test button: plays, holds the last frame briefly, then releases. */
    fun play(seq: String, flip: Boolean) = start(seq, flip, stepMs * 6)

    private fun start(seq: String, flip: Boolean, autoReleaseMs: Long) {
        val steps = compile(seq, flip)
        if (steps.isEmpty()) return
        release()
        isRunning = true; onState(true)
        var at = 0L
        for ((i, s) in steps.withIndex()) {
            if (i == 0) onFrame(s.first, s.second, 0, 0)
            else {
                val r = Runnable { onFrame(s.first, s.second, 0, 0) }
                tasks.add(r); macroHandler.postDelayed(r, at)
            }
            at += stepMs
        }
        if (autoReleaseMs > 0L) {
            val end = Runnable { release() }
            tasks.add(end); macroHandler.postDelayed(end, at - stepMs + autoReleaseMs)
        }
    }

    fun release() {
        cancelTasks()
        if (isRunning) { isRunning = false; onFrame(0, 8, 0, 0); onState(false) }
    }

    fun stop() = release()

    private fun cancelTasks() { tasks.forEach { macroHandler.removeCallbacks(it) }; tasks.clear() }

    private fun compile(seq: String, flip: Boolean): List<Pair<Int, Int>> {
        val raw = seq.trim().uppercase().replace(",", " ").split(Regex("\\s+")).filter { it.isNotEmpty() }
        val out = mutableListOf<Pair<Int, Int>>()
        for (i in raw.indices) {
            val tk = raw[i]
            val base = tk.substringBefore('*')
            val cnt = if (tk.contains('*')) (tk.substringAfter('*').toIntOrNull() ?: 1).coerceIn(1, 80) else 1
            if (base == "WAIT" || base == "N") { repeat(cnt) { out.add(Pair(0, 8)) }; continue }
            var hat = 8; var btn = 0
            for ((pi, p) in base.split("+").withIndex()) {
                // After a "+", a bare D is the D button (e.g. R+D); a lone "D!" is also the D button.
                val h = if (pi > 0 && p == "D") -1 else parseHat(p, flip)
                if (h != -1) hat = h else btn = btn or parseBtns(p)
            }
            for (r in 0 until cnt) {
                out.add(Pair(btn, hat))
                val isLast = i == raw.lastIndex && r == cnt - 1
                // A release frame is only needed between two button presses; never after the final state.
                if (btn != 0 && hat == 8 && !isLast) out.add(Pair(0, 8))
            }
        }
        return out
    }

    private fun parseHat(tk: String, flip: Boolean): Int {
        val t = if (!flip) tk else when (tk) {
            "L" -> "R"; "R" -> "L"; "DF", "DR" -> "DB"; "DB", "DL" -> "DF"; "UF", "UR" -> "UB"; "UB", "UL" -> "UF"; else -> tk
        }
        return when (t) {
            "U" -> 0; "UR", "UF" -> 1; "R" -> 2; "DR", "DF" -> 3; "D" -> 4; "DL", "DB" -> 5; "L" -> 6; "UL", "UB" -> 7; else -> -1
        }
    }

    private fun parseBtns(tk: String): Int {
        var m = 0
        for (c in tk) m = m or when (c) {
            'A' -> MoveCatalog.BTN_A; 'B' -> MoveCatalog.BTN_B; 'C' -> MoveCatalog.BTN_C; 'D' -> MoveCatalog.BTN_D
            'X' -> MoveCatalog.BTN_X; 'Y' -> MoveCatalog.BTN_Y; else -> 0
        }
        return m
    }
}
'''

CANVAS_KT = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.*
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.AttributeSet
import android.view.MotionEvent
import android.view.View
import kotlin.math.*

enum class ControllerMode { ARCADE, STANDARD }
enum class StandardLeftType { DPAD, ANALOG }

enum class GamepadTheme(
    val title: String, val bg1: Int, val bg2: Int, val acc: Int, val accSoft: Int, val fill: Int, val stroke: Int, val txt: Int,
    val inner: Int, val onDark: Int, val accent: Int, val light: Boolean,
    val btnBg: Int, val btnStroke: Int, val btnTxt: Int, val glowA: Int, val glowB: Int
) {
    // Neon TV Prism: twilight indigo -> warm dark, tangerine + cyan glow
    PRISM(
        "Neon TV Prism", 0xFF161224.toInt(), 0xFF1D1118.toInt(), 0xFFFF6D00.toInt(), 0x55FF6D00, 0xE61D1633.toInt(), 0x9900E5FF.toInt(), 0xFFFFEBDD.toInt(),
        0xFF3A2C63.toInt(), 0xFFFFEBDD.toInt(), 0xFFFF2A5F.toInt(), false,
        0xFF161224.toInt(), 0xFF00E5FF.toInt(), 0xFFFF6D00.toInt(), 0x44FF6D00, 0x3300E5FF
    ),
    // KOF Orochi Crimson: crimson-charcoal, ruby glass buttons, red + gold glow
    OROCHI(
        "KOF Orochi Crimson", 0xFF1E090E.toInt(), 0xFF120508.toInt(), 0xFFFF1E38.toInt(), 0x55FF1E38, 0xE62A0710.toInt(), 0x99FF1E38.toInt(), 0xFFFFF0F2.toInt(),
        0xFF6A1226.toInt(), 0xFFFFF0F2.toInt(), 0xFFFFD166.toInt(), false,
        0xFF1E090E.toInt(), 0xFFFF1E38.toInt(), 0xFFFFD166.toInt(), 0x44FF1E38, 0x26FFD166
    ),
    // PS5 DualSense White: soft snow-silver, ice-blue glow
    DUALSENSE(
        "PS5 DualSense White", 0xFFDCE4EE.toInt(), 0xFFC8D4E3.toInt(), 0xFF0072CE.toInt(), 0x440072CE, 0xFFD3DDEA.toInt(), 0xAA0072CE.toInt(), 0xFF111622.toInt(),
        0xFFFFFFFF.toInt(), 0xFFF2F7FF.toInt(), 0xFF4FC3F7.toInt(), true,
        0xFFDCE4EE.toInt(), 0xFF0072CE.toInt(), 0xFF111622.toInt(), 0x330072CE, 0x33FFFFFF
    ),
    // Emerald Matrix: deep emerald forest, dark jade glass buttons, green + mint glow
    EMERALD(
        "Emerald Matrix", 0xFF081E17.toInt(), 0xFF04110D.toInt(), 0xFF00E676.toInt(), 0x5500E676, 0xE6082A1E.toInt(), 0x9900E676.toInt(), 0xFFE8FFF2.toInt(),
        0xFF14604A.toInt(), 0xFFE8FFF2.toInt(), 0xFF69F0AE.toInt(), false,
        0xFF081E17.toInt(), 0xFF00E676.toInt(), 0xFF69F0AE.toInt(), 0x4400E676, 0x3369F0AE
    )
}

data class ControlConfig(val id: String, var cx: Float, var cy: Float, var scale: Float = 1f, var alpha: Float = 0.92f, var visible: Boolean = true, val rDp: Float = 30f, val isStick: Boolean = false, val isPill: Boolean = false)

class GamepadCanvasView @JvmOverloads constructor(context: Context, attrs: AttributeSet? = null) : View(context, attrs) {
    interface Listener {
        fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int)
        fun onBackButtonChanged(pressed: Boolean)
        fun onFastForwardToggled(active: Boolean)
        fun onTriggerMacro(slotIndex: Int)
        fun onMacroRelease()
        fun onOpenBluetoothModal()
        fun onOpenSettingsModal()
        fun onTeamCycleTapped()
        fun onFlipDirectionTapped()
        fun onEditSelectionChanged(ctrl: ControlConfig)
        fun onHapticTap()
        fun onButtonClick()
    }

    var listener: Listener? = null
    val macroHandler = Handler(Looper.getMainLooper())
    var mode = ControllerMode.ARCADE
        set(v) { field = v; btnPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; loadLayout(); updatePods(); invalidate() }
    var standardLeftType = StandardLeftType.DPAD
        set(v) { field = v; stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; invalidate() }
    var theme = GamepadTheme.PRISM
        set(v) { field = v; rebuildThemePaints(); invalidate() }
    var btState = BluetoothHidService.ConnState.DISCONNECTED
        set(v) { field = v; invalidate() }
    var facingLeft = false
        set(v) { field = v; invalidate() }
    var selectedEdition = ""
        set(v) { field = v; updatePods(); invalidate() }
    var activeFighterCode = ""
        set(v) { field = v; updatePods(); invalidate() }
    var superLabels: List<String?> = listOf(null, null, null)
        set(v) { field = v; invalidate() }
    var showAbcButton = false
        set(v) { field = v; invalidate() }
    var showAc = false
        set(v) { field = v; invalidate() }
    var showBd = false
        set(v) { field = v; invalidate() }
    var showFastForward = false
        set(v) { field = v; invalidate() }
    var fastForwardOn = false
        set(v) { field = v; invalidate() }
    var showL3R3 = true
        set(v) { field = v; invalidate() }
    var oledDim = false
        set(v) { field = v; invalidate() }
    var turboA = false
        set(v) { field = v; if (!v) { macroHandler.removeCallbacks(turboTick); turboRunning = false; turboPhase = true; emit() }; invalidate() }
    var deadzonePct = 15
    var sensitivityPct = 100
    var macroLocked = false
        set(v) { field = v; if (v) { stickPid = -1; sx = 0f; sy = 0f; lastSector = 8 }; invalidate() }
    var editMode = false
        set(v) {
            field = v
            if (v) {
                snap = controls.mapValues { it.value.copy() }
                if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
                selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }
            }
            invalidate()
        }
    var gridEnabled = false
        set(v) { field = v; invalidate() }

    private var sL = 0f; private var sT = 0f; private var sR = 0f; private var sB = 0f
    private val prefs = context.getSharedPreferences(BluetoothHidService.PREFS_NAME, Context.MODE_PRIVATE)
    private val controls = linkedMapOf<String, ControlConfig>()
    private var snap: Map<String, ControlConfig> = emptyMap()
    private var selId: String? = null
    private val btnPtrs = mutableMapOf<Int, String>()
    private var stickPid = -1; private var sx = 0f; private var sy = 0f; private var lastSector = 8
    private var dragPid = -1; private var dragOx = 0f; private var dragOy = 0f
    private var lastB = 0; private var lastH = 8; private var lastX = 0; private var lastY = 0
    private var pulse = 0f
    private var bgShader: Shader? = null
    private var glowShaderA: Shader? = null
    private var glowShaderB: Shader? = null
    private var bgW = 0f
    private var bgH = 0f
    private var macroPid = -1
    private var lastDirAt = 0L
    private var turboPhase = true
    private var turboRunning = false
    private var springActive = false
    private val pressScale = HashMap<String, Float>()
    private val pressVel = HashMap<String, Float>()
    private val dirRecheck = Runnable { emit() }
    private val turboTick = object : Runnable {
        override fun run() {
            if (turboA && aHeld()) {
                turboPhase = !turboPhase; emit()
                macroHandler.postDelayed(this, TURBO_HALF_MS)
            } else { turboRunning = false; turboPhase = true }
        }
    }
    private val ticker = object : Runnable {
        override fun run() {
            if (btState != BluetoothHidService.ConnState.DISCONNECTED) { pulse = (pulse + 0.05f) % 1f; invalidate() }
            macroHandler.postDelayed(this, 45L)
        }
    }

    private val podBt = RectF(); private val podTeam = RectF(); private val podSet = RectF()
    private val podPtrs = mutableMapOf<Int, String>()
    private val pFill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val pStrk = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val pTxt = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; typeface = Typeface.DEFAULT_BOLD }
    private val pDash = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; pathEffect = DashPathEffect(floatArrayOf(12f, 10f), 0f) }
    private val path = Path(); private val rf = RectF()

    init { isFocusable = true; keepScreenOn = true; loadLayout(); macroHandler.post(ticker) }
    override fun onDetachedFromWindow() { macroHandler.removeCallbacks(ticker); macroHandler.removeCallbacks(dirRecheck); macroHandler.removeCallbacks(turboTick); super.onDetachedFromWindow() }

    fun setSafeInsets(l: Int, t: Int, r: Int, b: Int) { sL = l.toFloat(); sT = t.toFloat(); sR = r.toFloat(); sB = b.toFloat(); updatePods(); invalidate() }
    fun getSelectedControl() = selId?.let { controls[it] }
    fun updateSelectedScale(sc: Float) { selId?.let { controls[it]?.let { c -> c.scale = sc.coerceIn(.5f, 1.8f); invalidate() } } }
    fun updateSelectedAlpha(al: Float) { selId?.let { controls[it]?.let { c -> c.alpha = al.coerceIn(.2f, 1f); invalidate() } } }
    fun toggleSelectedVisibility(): Boolean { val c = selId?.let { controls[it] } ?: return true; c.visible = !c.visible; invalidate(); return c.visible }
    fun cancelEditChanges() { controls.clear(); snap.forEach { (k, v) -> controls[k] = v.copy() }; editMode = false }

    fun resetCurrentLayoutDefaults() {
        val px = prefix(); val ed = prefs.edit()
        defaults(mode).keys.forEach { ed.remove("$px${it}_cx").remove("$px${it}_cy").remove("$px${it}_sc").remove("$px${it}_al").remove("$px${it}_vis") }
        ed.apply(); loadLayout(); selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }; invalidate()
    }

    fun saveEditChanges() {
        val px = prefix(); val ed = prefs.edit()
        controls.forEach { (id, c) -> ed.putFloat("$px${id}_cx", c.cx).putFloat("$px${id}_cy", c.cy).putFloat("$px${id}_sc", c.scale).putFloat("$px${id}_al", c.alpha).putBoolean("$px${id}_vis", c.visible) }
        ed.apply(); editMode = false
    }

    private fun prefix() = if (mode == ControllerMode.ARCADE) "ly_arc_" else "ly_std_"
    private fun loadLayout() {
        controls.clear(); val px = prefix()
        defaults(mode).forEach { (id, d) ->
            controls[id] = ControlConfig(id, prefs.getFloat("$px${id}_cx", d.cx), prefs.getFloat("$px${id}_cy", d.cy),
                prefs.getFloat("$px${id}_sc", d.scale), prefs.getFloat("$px${id}_al", d.alpha), prefs.getBoolean("$px${id}_vis", d.visible), d.rDp, d.isStick, d.isPill)
        }
        if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
    }

    private fun defaults(m: ControllerMode): Map<String, ControlConfig> = if (m == ControllerMode.ARCADE) linkedMapOf(
        "JOY" to ControlConfig("JOY", .17f, .60f, 1f, .94f, true, 62f, true),
        "COIN" to ControlConfig("COIN", .38f, .86f, 1f, .94f, true, 22f),
        "BACK" to ControlConfig("BACK", .47f, .86f, 1f, .94f, true, 22f),
        "START" to ControlConfig("START", .56f, .86f, 1f, .94f, true, 22f),
        "FF" to ControlConfig("FF", .47f, .70f, 1f, .94f, true, 21f),
        "A" to ControlConfig("A", .68f, .75f, 1f, .95f, true, 28f),
        "B" to ControlConfig("B", .79f, .68f, 1f, .95f, true, 28f),
        "C" to ControlConfig("C", .71f, .52f, 1f, .95f, true, 28f),
        "D" to ControlConfig("D", .82f, .46f, 1f, .95f, true, 28f),
        "AB" to ControlConfig("AB", .91f, .78f, 1f, .92f, true, 22f),
        "BC" to ControlConfig("BC", .93f, .60f, 1f, .92f, true, 22f),
        "CD" to ControlConfig("CD", .92f, .40f, 1f, .92f, true, 22f),
        "ABC" to ControlConfig("ABC", .59f, .56f, 1f, .92f, true, 22f),
        "AC" to ControlConfig("AC", .60f, .40f, 1f, .92f, true, 22f),
        "BD" to ControlConfig("BD", .73f, .34f, 1f, .92f, true, 22f),
        "SP1" to ControlConfig("SP1", .58f, .30f, 1f, .94f, true, 24f, false, true),
        "SP2" to ControlConfig("SP2", .72f, .27f, 1f, .94f, true, 24f, false, true),
        "SP3" to ControlConfig("SP3", .86f, .24f, 1f, .94f, true, 24f, false, true),
        "FLIP" to ControlConfig("FLIP", .74f, .10f, 1f, .94f, true, 26f, false, true)
    ) else linkedMapOf(
        "JOY" to ControlConfig("JOY", .17f, .60f, 1f, .94f, true, 62f, true),
        "COIN" to ControlConfig("COIN", .41f, .87f, 1f, .94f, true, 22f),
        "BACK" to ControlConfig("BACK", .50f, .87f, 1f, .94f, true, 22f),
        "START" to ControlConfig("START", .59f, .87f, 1f, .94f, true, 22f),
        "FF" to ControlConfig("FF", .50f, .70f, 1f, .94f, true, 21f),
        "L3" to ControlConfig("L3", .33f, .72f, 1f, .92f, true, 22f),
        "R3" to ControlConfig("R3", .67f, .72f, 1f, .92f, true, 22f),
        "A" to ControlConfig("A", .82f, .77f, 1f, .95f, true, 28f),
        "B" to ControlConfig("B", .91f, .62f, 1f, .95f, true, 28f),
        "X" to ControlConfig("X", .73f, .62f, 1f, .95f, true, 28f),
        "Y" to ControlConfig("Y", .82f, .47f, 1f, .95f, true, 28f),
        "L1" to ControlConfig("L1", .12f, .28f, 1f, .92f, true, 25f, false, true),
        "L2" to ControlConfig("L2", .26f, .25f, 1f, .92f, true, 25f, false, true),
        "R1" to ControlConfig("R1", .88f, .28f, 1f, .92f, true, 25f, false, true),
        "R2" to ControlConfig("R2", .74f, .25f, 1f, .92f, true, 25f, false, true)
    )

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh); updatePods(); rebuildThemePaints()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && w > 0 && h > 0) {
            val e = dp(52f).roundToInt()
            systemGestureExclusionRects = listOf(Rect(0, 0, e, h), Rect(w - e, 0, w, h))
        }
    }

    private fun updatePods() {
        val w = width.toFloat(); if (w <= 0f) return
        val r = dp(20f); val cy = sT + dp(14f) + r; val ls = sL + dp(16f); val re = w - sR - dp(16f)
        podBt.set(ls, cy - r, ls + dp(46f), cy + r)
        podSet.set(re - 2 * r, cy - r, re, cy + r)
        if (mode == ControllerMode.ARCADE && selectedEdition.isNotEmpty() && activeFighterCode.isNotEmpty()) {
            val g = dp(10f); val rightEdge = podSet.left - g
            pTxt.textSize = dp(13f); val pw = (pTxt.measureText(activeFighterCode) + dp(44f)).coerceIn(dp(78f), dp(176f))
            podTeam.set(rightEdge - pw, cy - r, rightEdge, cy + r)
        } else podTeam.setEmpty()
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat(); val h = height.toFloat(); if (w <= 0f || h <= 0f) return
        springActive = false
        drawBg(canvas, w, h)
        if (editMode && gridEnabled) drawGrid(canvas, w, h)
        for (c in controls.values) {
            if (!isActiveCtrl(c) || (!c.visible && !editMode)) continue
            drawCtrl(canvas, c, w, h)
        }
        if (!editMode) drawPods(canvas)
        if (springActive) postInvalidateOnAnimation()
    }

    private fun isActiveCtrl(c: ControlConfig): Boolean {
        if (c.id == "FF") return showFastForward
        if (mode == ControllerMode.STANDARD && (c.id == "L3" || c.id == "R3")) return showL3R3
        if (mode != ControllerMode.ARCADE) return true
        return when (c.id) {
            "ABC" -> showAbcButton
            "AC" -> showAc
            "BD" -> showBd
            "SP1" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(0) != null
            "SP2" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(1) != null
            "SP3" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(2) != null
            else -> true
        }
    }

    /** Drops every cached Paint shader and rebuilds the theme gradients so no old theme color can stay on screen. */
    fun rebuildThemePaints() {
        pFill.shader = null; pStrk.shader = null; pTxt.shader = null
        pFill.color = Color.TRANSPARENT; pStrk.color = Color.TRANSPARENT; pTxt.color = Color.TRANSPARENT
        val w = width.toFloat(); val h = height.toFloat()
        if (w <= 0f || h <= 0f) { bgShader = null; glowShaderA = null; glowShaderB = null; bgW = 0f; bgH = 0f; return }
        bgShader = LinearGradient(0f, 0f, w * .18f, h, theme.bg1, theme.bg2, Shader.TileMode.CLAMP)
        glowShaderA = RadialGradient(w * .12f, h * .98f, max(w, h) * .62f, theme.glowA, theme.glowA and 0x00FFFFFF, Shader.TileMode.CLAMP)
        glowShaderB = RadialGradient(w * .92f, h * .04f, max(w, h) * .55f, theme.glowB, theme.glowB and 0x00FFFFFF, Shader.TileMode.CLAMP)
        bgW = w; bgH = h
    }

    private fun drawBg(c: Canvas, w: Float, h: Float) {
        if (oledDim) { c.drawColor(Color.BLACK); return }
        if (bgShader == null || bgW != w || bgH != h) rebuildThemePaints()
        pFill.shader = bgShader; c.drawRect(0f, 0f, w, h, pFill)
        pFill.shader = glowShaderA; c.drawRect(0f, 0f, w, h, pFill)
        pFill.shader = glowShaderB; c.drawRect(0f, 0f, w, h, pFill); pFill.shader = null
        pFill.color = alp(theme.acc, 20); val step = dp(24f); var y = step * .5f
        while (y < h) { var x = step * .5f; while (x < w) { c.drawCircle(x, y, dp(.9f), pFill); x += step }; y += step }
    }

    private fun drawGrid(c: Canvas, w: Float, h: Float) {
        pStrk.color = 0x26FFFFFF; pStrk.strokeWidth = dp(1f)
        for (i in 1 until 20) c.drawLine(w * i / 20f, 0f, w * i / 20f, h, pStrk)
        for (j in 1 until 12) c.drawLine(0f, h * j / 12f, w, h * j / 12f, pStrk)
        pStrk.color = 0x447AD7FF; c.drawLine(w * .5f, 0f, w * .5f, h, pStrk); c.drawLine(0f, h * .5f, w, h * .5f, pStrk)
    }

    private fun useDpadNow() = mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.DPAD

    private fun drawCtrl(c: Canvas, cfg: ControlConfig, w: Float, h: Float) {
        val cx = cfg.cx * w; val cy = cfg.cy * h; val r = dp(cfg.rDp) * cfg.scale
        val pr = !editMode && (btnPtrs.containsValue(cfg.id) || (cfg.id == "FF" && fastForwardOn))
        val a = (255 * (if (!cfg.visible) .25f else cfg.alpha) * (if (oledDim) OLED_K else 1f)).roundToInt()
        val ps = stepSpring(cfg.id, if (pr && cfg.id != "FF") PRESS_SCALE else 1f)
        c.save(); c.translate(cx, cy); if (ps != 1f) c.scale(ps, ps)
        when {
            cfg.isStick && useDpadNow() -> drawCrossDpad(c, r, a)
            cfg.isStick -> drawStick(c, r, a)
            cfg.id == "COIN" -> drawSystemMetal(c, r, a, pr, 0)
            cfg.id == "START" -> drawSystemMetal(c, r, a, pr, 1)
            cfg.id == "BACK" -> drawSystemMetal(c, r, a, pr, 2)
            cfg.id == "FF" -> drawSystemMetal(c, r, a, fastForwardOn, 3)
            cfg.isPill -> drawRecessedPill(c, cfg, r, a, pr)
            else -> drawRecessedRound(c, cfg, r, a, pr)
        }
        c.restore()
        if (editMode) {
            if (!cfg.visible) { pDash.color = 0x66FFFFFF; pDash.strokeWidth = dp(1.5f); c.drawCircle(cx, cy, r + dp(4f), pDash) }
            if (cfg.id == selId) drawSelFrame(c, cx, cy, r, cfg.isPill)
        }
    }

    private fun drawStick(c: Canvas, r: Float, a: Int) {
        pFill.color = alp(0xAA04060B.toInt(), a); c.drawCircle(0f, dp(3f), r + dp(3f), pFill)
        pFill.shader = RadialGradient(0f, 0f, r, alp(0xFF0A0E17.toInt(), a), alp(0xFF1A2232.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (macroLocked) 0xFFFFB300.toInt() else theme.acc, a); pStrk.strokeWidth = dp(2.2f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x38FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, r * .62f, pStrk)
        val kx = sx * r * .52f; val ky = sy * r * .52f; val kr = r * .42f
        pFill.color = alp(0x99000000.toInt(), a); c.drawCircle(kx, ky + dp(3f), kr, pFill)
        pFill.shader = RadialGradient(kx - kr * .25f, ky - kr * .25f, kr * 1.25f, alp(0xFF3E4B64.toInt(), a), alp(0xFF0E131E.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(kx, ky, kr, pFill); pFill.shader = null
        pStrk.color = alp(theme.acc, a); pStrk.strokeWidth = dp(2f); c.drawCircle(kx, ky, kr, pStrk)
    }

    private fun drawCrossDpad(c: Canvas, r: Float, a: Int) {
        val arm = r * .92f; val th = r * .32f; val rad = dp(8f)
        path.reset(); path.moveTo(-th, -arm + rad); path.quadTo(-th, -arm, -th + rad, -arm)
        path.lineTo(th - rad, -arm); path.quadTo(th, -arm, th, -arm + rad); path.lineTo(th, -th)
        path.lineTo(arm - rad, -th); path.quadTo(arm, -th, arm, -th + rad)
        path.lineTo(arm, th - rad); path.quadTo(arm, th, arm - rad, th); path.lineTo(th, th)
        path.lineTo(th, arm - rad); path.quadTo(th, arm, th - rad, arm)
        path.lineTo(-th + rad, arm); path.quadTo(-th, arm, -th, arm - rad); path.lineTo(-th, th)
        path.lineTo(-arm + rad, th); path.quadTo(-arm, th, -arm, th - rad)
        path.lineTo(-arm, -th + rad); path.quadTo(-arm, -th, -arm + rad, -th); path.lineTo(-th, -th); path.close()

        c.save(); c.translate(0f, dp(3f)); pFill.color = alp(0xAA030509.toInt(), a); c.drawPath(path, pFill); c.restore()
        pFill.shader = RadialGradient(0f, 0f, arm, alp(0xFF0D121C.toInt(), a), alp(0xFF1F2738.toInt(), a), Shader.TileMode.CLAMP)
        c.drawPath(path, pFill); pFill.shader = null
        pStrk.color = alp(theme.stroke, a); pStrk.strokeWidth = dp(2f); c.drawPath(path, pStrk)

        val h = if (stickPid != -1) hatFromStick() else 8
        val upLit = h == 0 || h == 1 || h == 7
        val rtLit = h == 1 || h == 2 || h == 3
        val dnLit = h == 3 || h == 4 || h == 5
        val ltLit = h == 5 || h == 6 || h == 7
        drawDpadArm(c, 0f, -arm * .62f, 0f, -1f, th * .55f, upLit, a)
        drawDpadArm(c, arm * .62f, 0f, 1f, 0f, th * .55f, rtLit, a)
        drawDpadArm(c, 0f, arm * .62f, 0f, 1f, th * .55f, dnLit, a)
        drawDpadArm(c, -arm * .62f, 0f, -1f, 0f, th * .55f, ltLit, a)
        pFill.color = alp(0xFF0B0F17.toInt(), a); c.drawCircle(0f, 0f, th * .45f, pFill)
        pStrk.color = alp(0x44FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, th * .45f, pStrk)
    }

    private fun drawDpadArm(c: Canvas, cx: Float, cy: Float, dx: Float, dy: Float, sz: Float, lit: Boolean, a: Int) {
        if (lit) { pFill.color = dm(theme.accSoft); c.drawCircle(cx, cy, sz * 1.35f, pFill) }
        pFill.color = alp(if (lit) theme.acc else 0x55FFFFFF, a)
        path.reset()
        if (dy != 0f) { path.moveTo(cx, cy + dy * sz * .7f); path.lineTo(cx - sz * .65f, cy - dy * sz * .35f); path.lineTo(cx + sz * .65f, cy - dy * sz * .35f) }
        else { path.moveTo(cx + dx * sz * .7f, cy); path.lineTo(cx - dx * sz * .35f, cy - sz * .65f); path.lineTo(cx - dx * sz * .35f, cy + sz * .65f) }
        path.close(); c.drawPath(path, pFill)
    }

    private fun drawSystemMetal(c: Canvas, r: Float, a: Int, pr: Boolean, kind: Int) {
        if (pr) { pFill.color = dm(theme.accSoft); c.drawCircle(0f, 0f, r + dp(5f), pFill) }
        pFill.color = alp(0xAA030508.toInt(), a); c.drawCircle(0f, dp(2.5f), r + dp(2.5f), pFill)
        pFill.shader = LinearGradient(-r, -r, r, r, alp(0xFF4B5568.toInt(), a), alp(0xFF161B26.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pFill.shader = RadialGradient(0f, r * .2f, r * .85f, alp(0xFF10141D.toInt(), a), alp(0xFF283040.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r * .82f, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else 0xFFD0D8E8.toInt(), a); pStrk.strokeWidth = dp(if (pr) 2.4f else 1.7f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x77FFFFFF.toInt(), a); pStrk.strokeWidth = dp(1.1f); c.drawCircle(0f, 0f, r * .78f, pStrk)
        val fg = alp(if (pr) theme.acc else theme.onDark, a)
        when (kind) {
            0 -> { pTxt.color = fg; pTxt.textSize = r * .40f; c.drawText("COIN", 0f, pTxt.textSize * .36f, pTxt) }
            1 -> {
                val t = r * .36f; path.reset(); path.moveTo(-t * .42f, -t * .72f); path.lineTo(t * .85f, 0f); path.lineTo(-t * .42f, t * .72f); path.close()
                pFill.color = fg; c.drawPath(path, pFill)
            }
            2 -> {
                val s = r * .34f; pStrk.color = fg; pStrk.strokeWidth = dp(2.2f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
                path.reset(); path.moveTo(s, 0f); path.lineTo(-s, 0f); path.moveTo(-s * .22f, -s * .65f); path.lineTo(-s, 0f); path.lineTo(-s * .22f, s * .65f)
                c.drawPath(path, pStrk)
            }
            else -> {
                val t = r * .28f; pFill.color = fg
                path.reset(); path.moveTo(-t * 1.15f, -t * .75f); path.lineTo(-t * .05f, 0f); path.lineTo(-t * 1.15f, t * .75f); path.close()
                path.moveTo(t * .05f, -t * .75f); path.lineTo(t * 1.15f, 0f); path.lineTo(t * .05f, t * .75f); path.close()
                c.drawPath(path, pFill)
            }
        }
    }

    private fun drawRecessedRound(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        if (pr) { pFill.color = dm(theme.accSoft); c.drawCircle(0f, 0f, r + dp(6f), pFill) }
        pFill.color = alp(0xAA030509.toInt(), a); c.drawCircle(0f, dp(2.5f), r + dp(2.5f), pFill)
        pFill.shader = RadialGradient(0f, r * .18f, r, alp(theme.inner, a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.8f else 1.8f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x35FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, r * .82f, pStrk)
        rf.set(-r * .66f, -r * .92f, r * .66f, -r * .12f); pFill.color = alp(if (theme.light) 0x66FFFFFF else 0x1CFFFFFF, a); c.drawOval(rf, pFill)
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (cfg.id.length >= 3) r * .48f else r * .6f
        c.drawText(cfg.id, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawRecessedPill(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        val hw = r * 1.45f; val hh = r * .72f
        if (pr) { rf.set(-hw - dp(5f), -hh - dp(5f), hw + dp(5f), hh + dp(5f)); pFill.color = dm(theme.accSoft); c.drawRoundRect(rf, hh + dp(5f), hh + dp(5f), pFill) }
        rf.set(-hw - dp(2f), -hh + dp(2f), hw + dp(2f), hh + dp(3f)); pFill.color = alp(0xAA030509.toInt(), a); c.drawRoundRect(rf, hh, hh, pFill)
        rf.set(-hw, -hh, hw, hh)
        pFill.shader = LinearGradient(0f, -hh, 0f, hh, alp(theme.inner, a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawRoundRect(rf, hh, hh, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else if (cfg.id.startsWith("SP") || cfg.id == "FLIP") theme.accent else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.7f); c.drawRoundRect(rf, hh, hh, pStrk)
        rf.set(-hw + dp(3f), -hh + dp(3f), hw - dp(3f), hh - dp(3f)); pStrk.color = alp(0x33FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawRoundRect(rf, hh - dp(3f), hh - dp(3f), pStrk)
        if (cfg.id == "FLIP") { drawFlipContent(c, hh, a, pr); return }
        val lbl = when (cfg.id) { "SP1" -> superLabels.getOrNull(0) ?: "SP1"; "SP2" -> superLabels.getOrNull(1) ?: "SP2"; "SP3" -> superLabels.getOrNull(2) ?: "SP3"; else -> cfg.id }
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (lbl.length >= 4) hh * .60f else hh * .70f
        c.drawText(lbl, 0f, pTxt.textSize * .36f, pTxt)
    }

    /** 1P + vector right arrow, or vector left arrow + 2P. */
    private fun drawFlipContent(c: Canvas, hh: Float, a: Int, pr: Boolean) {
        val col = alp(if (pr) theme.acc else theme.txt, a)
        val t = if (facingLeft) "2P" else "1P"
        pTxt.color = col; pTxt.textSize = hh * .74f
        val tw = pTxt.measureText(t); val al = hh * 1.0f; val gap = hh * .32f; val total = tw + gap + al
        val x0 = -total / 2f; val ty = pTxt.textSize * .36f
        val ay = 0f; val hs = hh * .30f
        pStrk.color = col; pStrk.strokeWidth = dp(2.1f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset()
        if (!facingLeft) {
            c.drawText(t, x0 + tw / 2f, ty, pTxt)
            val s = x0 + tw + gap; val e = s + al
            path.moveTo(s, ay); path.lineTo(e, ay); path.moveTo(e - hs, ay - hs); path.lineTo(e, ay); path.lineTo(e - hs, ay + hs)
        } else {
            val s = x0; val e = s + al
            path.moveTo(e, ay); path.lineTo(s, ay); path.moveTo(s + hs, ay - hs); path.lineTo(s, ay); path.lineTo(s + hs, ay + hs)
            c.drawText(t, x0 + al + gap + tw / 2f, ty, pTxt)
        }
        c.drawPath(path, pStrk)
    }

    private fun drawSelFrame(c: Canvas, cx: Float, cy: Float, r: Float, pill: Boolean) {
        val pad = dp(8f); val hw = (if (pill) r * 1.45f else r) + pad; val hh = (if (pill) r * .72f else r) + pad
        rf.set(cx - hw, cy - hh, cx + hw, cy + hh); pStrk.color = theme.acc; pStrk.strokeWidth = dp(2f); c.drawRoundRect(rf, dp(10f), dp(10f), pStrk)
        val d = dp(5f); pFill.color = theme.acc
        for ((ax, ay, dx, dy) in listOf(listOf(cx, rf.top - dp(4f), 0f, -d), listOf(cx, rf.bottom + dp(4f), 0f, d), listOf(rf.left - dp(4f), cy, -d, 0f), listOf(rf.right + dp(4f), cy, d, 0f))) {
            path.reset()
            if (dx == 0f) { val s = abs(dy); path.moveTo(ax, ay + dy); path.lineTo(ax - s * .7f, ay); path.lineTo(ax + s * .7f, ay) }
            else { val s = abs(dx); path.moveTo(ax + dx, ay); path.lineTo(ax, ay - s * .7f); path.lineTo(ax, ay + s * .7f) }
            path.close(); c.drawPath(path, pFill)
        }
    }

    private fun drawPods(c: Canvas) {
        val conn = btState == BluetoothHidService.ConnState.CONNECTED; val ing = btState == BluetoothHidService.ConnState.CONNECTING
        val col = dm(if (conn) 0xFF00E676.toInt() else if (ing) 0xFFFFB300.toInt() else 0xFFFF3B30.toInt())
        if (ing) {
            val g = (.5f + .5f * sin(pulse * 2.0 * Math.PI)).toFloat(); val ex = dp(3f) + dp(7f) * g
            pFill.color = alp(col, (35 + 85 * g).roundToInt()); rf.set(podBt.left - ex, podBt.top - ex, podBt.right + ex, podBt.bottom + ex)
            c.drawRoundRect(rf, podBt.height() * .7f, podBt.height() * .7f, pFill)
        }
        if (conn || ing) { pStrk.color = alp(col, ((1f - pulse) * 150).roundToInt()); pStrk.strokeWidth = dp(2f); c.drawRoundRect(RectF(podBt.left - dp(4f) * pulse, podBt.top - dp(4f) * pulse, podBt.right + dp(4f) * pulse, podBt.bottom + dp(4f) * pulse), podBt.height() * .6f, podBt.height() * .6f, pStrk) }
        drawPodBg(c, podBt, alp(col, 190))
        val bx = podBt.centerX(); val by = podBt.centerY(); val s = podBt.height() * .24f
        pStrk.color = col; pStrk.strokeWidth = dp(1.9f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(bx, by - s); path.lineTo(bx, by + s); path.lineTo(bx + s * .55f, by + s * .42f); path.lineTo(bx - s * .5f, by - s * .42f)
        path.moveTo(bx, by - s); path.lineTo(bx + s * .55f, by - s * .42f); path.lineTo(bx - s * .5f, by + s * .42f); c.drawPath(path, pStrk)
        val arcR = s * 1.15f; pStrk.strokeWidth = dp(1.5f)
        c.drawArc(bx - arcR * 1.25f, by - arcR * .75f, bx - arcR * .2f, by + arcR * .75f, 130f, 100f, false, pStrk)
        c.drawArc(bx + arcR * .2f, by - arcR * .75f, bx + arcR * 1.25f, by + arcR * .75f, -50f, 100f, false, pStrk)
        if (!conn && !ing) { pStrk.strokeWidth = dp(2.2f); c.drawLine(bx - s * 1.15f, by + s * .85f, bx + s * 1.15f, by - s * .85f, pStrk) }

        if (mode == ControllerMode.ARCADE && !podTeam.isEmpty) {
            drawPodBg(c, podTeam, alp(theme.acc, 180))
            pTxt.color = dm(Color.WHITE); pTxt.textSize = dp(13f)
            val room = podTeam.width() - dp(38f); val nw = pTxt.measureText(activeFighterCode)
            if (nw > room) pTxt.textSize = dp(13f) * room / nw
            c.drawText(activeFighterCode, podTeam.left + dp(12f) + room / 2f, podTeam.centerY() + pTxt.textSize * .35f, pTxt)
            // subtle vector swap icon: top arrow right, bottom arrow left
            val ix = podTeam.right - dp(15f); val iy = podTeam.centerY(); val aw = dp(5.5f); val ah = dp(2.4f)
            pStrk.color = alp(dm(Color.WHITE), 190); pStrk.strokeWidth = dp(1.6f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
            path.reset()
            path.moveTo(ix - aw, iy - dp(2.6f)); path.lineTo(ix + aw, iy - dp(2.6f)); path.moveTo(ix + aw - ah, iy - dp(2.6f) - ah); path.lineTo(ix + aw, iy - dp(2.6f)); path.lineTo(ix + aw - ah, iy - dp(2.6f) + ah)
            path.moveTo(ix + aw, iy + dp(2.6f)); path.lineTo(ix - aw, iy + dp(2.6f)); path.moveTo(ix - aw + ah, iy + dp(2.6f) - ah); path.lineTo(ix - aw, iy + dp(2.6f)); path.lineTo(ix - aw + ah, iy + dp(2.6f) + ah)
            c.drawPath(path, pStrk)
        }
        drawPodBg(c, podSet, 0x55FFFFFF)
        val gx = podSet.centerX(); val gy = podSet.centerY(); val go = podSet.width() * .27f
        pStrk.color = dm(Color.WHITE); pStrk.strokeWidth = dp(1.8f); c.drawCircle(gx, gy, go * .35f, pStrk); c.drawCircle(gx, gy, go * .68f, pStrk)
        for (i in 0 until 8) { val ang = i * (Math.PI / 4.0); c.drawLine(gx + (cos(ang) * go * .72f).toFloat(), gy + (sin(ang) * go * .72f).toFloat(), gx + (cos(ang) * go * 1.12f).toFloat(), gy + (sin(ang) * go * 1.12f).toFloat(), pStrk) }
    }

    private fun drawPodBg(c: Canvas, r: RectF, strk: Int) {
        val rad = r.height() * .5f; pFill.color = 0xC8121722.toInt(); c.drawRoundRect(r, rad, rad, pFill)
        pStrk.color = dm(strk); pStrk.strokeWidth = dp(1.4f); c.drawRoundRect(r, rad, rad, pStrk)
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        val act = e.actionMasked; val idx = e.actionIndex; val pid = e.getPointerId(idx); val x = e.getX(idx); val y = e.getY(idx)
        if (editMode) {
            val w = width.toFloat().coerceAtLeast(1f); val h = height.toFloat().coerceAtLeast(1f)
            when (act) {
                MotionEvent.ACTION_DOWN -> hitCtrl(x, y, true)?.let { selId = it.id; dragPid = pid; dragOx = it.cx * w - x; dragOy = it.cy * h - y; listener?.onEditSelectionChanged(it); invalidate() }
                MotionEvent.ACTION_MOVE -> if (pid == dragPid) selId?.let { controls[it]?.let { c ->
                    var nx = ((x + dragOx) / w).coerceIn(.05f, .95f); var ny = ((y + dragOy) / h).coerceIn(if (c.id == "FLIP") .04f else .10f, .92f)
                    if (gridEnabled) { nx = (nx * 20f).roundToInt() / 20f; ny = (ny * 12f).roundToInt() / 12f }
                    c.cx = nx; c.cy = ny; invalidate()
                } }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> dragPid = -1
            }
            return true
        }
        when (act) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val pod = hitPod(x, y)
                if (pod != null) { podPtrs[pid] = pod; listener?.onHapticTap(); listener?.onButtonClick(); return true }
                hitCtrl(x, y, false)?.let { c ->
                    if (c.isStick) { if (!macroLocked && stickPid == -1) { stickPid = pid; listener?.onHapticTap(); updateStick(c, x, y); emit() } }
                    else {
                        btnPtrs[pid] = c.id; listener?.onHapticTap(); listener?.onButtonClick()
                        if (mode == ControllerMode.ARCADE && c.id.startsWith("SP")) macroPid = pid
                        onBtn(c.id, true); kickTurbo()
                    }
                    invalidate()
                }
            }
            MotionEvent.ACTION_MOVE -> if (stickPid != -1 && !macroLocked) {
                val si = e.findPointerIndex(stickPid)
                if (si != -1) controls["JOY"]?.let { updateStick(it, e.getX(si), e.getY(si)); emit(); invalidate() }
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP, MotionEvent.ACTION_CANCEL -> {
                podPtrs.remove(pid)?.let { if (act != MotionEvent.ACTION_CANCEL && hitPod(x, y) == it) triggerPod(it) }
                if (pid == stickPid) { stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; emit(); invalidate() }
                btnPtrs.remove(pid)?.let { id ->
                    if (mode == ControllerMode.ARCADE && id.startsWith("SP")) {
                        if (pid == macroPid) { macroPid = -1; listener?.onMacroRelease() }
                    } else {
                        onBtn(id, false)
                        if (id == "FLIP" && act != MotionEvent.ACTION_CANCEL) handleFlipTap()
                    }
                    invalidate()
                }
                if (act == MotionEvent.ACTION_CANCEL) {
                    btnPtrs.clear(); podPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8
                    if (macroPid != -1) { macroPid = -1; listener?.onMacroRelease() }
                    emit(); invalidate()
                }
            }
        }
        return true
    }

    private fun hitPod(x: Float, y: Float) = when {
        podBt.contains(x, y) -> "BT"
        mode == ControllerMode.ARCADE && !podTeam.isEmpty && podTeam.contains(x, y) -> "TEAM"
        podSet.contains(x, y) -> "SET"
        else -> null
    }

    private fun triggerPod(p: String) {
        when (p) { "BT" -> listener?.onOpenBluetoothModal(); "TEAM" -> listener?.onTeamCycleTapped(); "SET" -> listener?.onOpenSettingsModal() }
    }

    private fun hitCtrl(x: Float, y: Float, incHidden: Boolean): ControlConfig? {
        val w = width.toFloat(); val h = height.toFloat()
        for (c in controls.values.reversed()) {
            if (!isActiveCtrl(c) || (!c.visible && !incHidden)) continue
            val cx = c.cx * w; val cy = c.cy * h; val r = dp(c.rDp) * c.scale
            if (c.isPill) { if (abs(x - cx) <= r * 1.45f && abs(y - cy) <= r * .72f) return c }
            else if (hypot(x - cx, y - cy) <= r * 1.12f) return c
        }
        return null
    }

    private fun updateStick(st: ControlConfig, tx: Float, ty: Float) {
        val cx = st.cx * width; val cy = st.cy * height; val maxT = dp(st.rDp) * st.scale * .72f
        val dx = tx - cx; val dy = ty - cy; val d = hypot(dx, dy)
        if (d <= 0.001f) { sx = 0f; sy = 0f } else { val cl = min(d, maxT); sx = (dx / d) * (cl / maxT); sy = (dy / d) * (cl / maxT) }
        val sec = hatFromStick()
        if (sec != lastSector) { if (sec != 8) listener?.onHapticTap(); lastSector = sec }
    }

    private fun onBtn(id: String, down: Boolean) {
        if (id == "BACK") { listener?.onBackButtonChanged(down); return }
        if (id == "FLIP") return
        if (id == "FF") {
            if (down) { fastForwardOn = !fastForwardOn; listener?.onFastForwardToggled(fastForwardOn) }
            return
        }
        if (down && mode == ControllerMode.ARCADE && id.startsWith("SP")) { listener?.onTriggerMacro(id.drop(2).toInt() - 1); return }
        emit()
    }

    private fun hatFromStick(): Int {
        val dz = deadzonePct / 100f; if (hypot(sx, sy) < dz) return 8
        val norm = (Math.toDegrees(atan2(sy.toDouble(), sx.toDouble())) + 90.0 + 360.0) % 360.0
        return ((norm + 22.5) / 45.0).toInt() % 8
    }

    private fun emit(force: Boolean = false) {
        var btn = 0
        for (id in btnPtrs.values) btn = btn or when (id) {
            "A" -> MoveCatalog.BTN_A; "B" -> MoveCatalog.BTN_B; "C" -> MoveCatalog.BTN_C; "D" -> MoveCatalog.BTN_D
            "AB" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B; "BC" -> MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "CD" -> MoveCatalog.BTN_C or MoveCatalog.BTN_D; "AC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_C; "BD" -> MoveCatalog.BTN_B or MoveCatalog.BTN_D; "ABC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "X" -> MoveCatalog.BTN_X; "Y" -> MoveCatalog.BTN_Y; "L1" -> MoveCatalog.BTN_L1; "R1" -> MoveCatalog.BTN_R1
            "L2" -> MoveCatalog.BTN_L2; "R2" -> MoveCatalog.BTN_R2; "L3" -> MoveCatalog.BTN_L3; "R3" -> MoveCatalog.BTN_R3
            "COIN" -> MoveCatalog.BTN_COIN; "START" -> MoveCatalog.BTN_START; else -> 0
        }
        if (turboA && !turboPhase) btn = btn and MoveCatalog.BTN_A.inv()

        // One direction channel at a time: hat (x = y = 0) for D-pad / arcade stick, analog (hat = 8) for the standard analog stick.
        var hat = 8; var ax = 0; var ay = 0
        if (!macroLocked && stickPid != -1) {
            if (mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.ANALOG) {
                val dz = deadzonePct / 100f; val sens = sensitivityPct / 100f; val mag = hypot(sx, sy)
                if (mag >= dz) {
                    val adj = (((mag - dz) / (1f - dz).coerceAtLeast(.05f)) * sens).coerceIn(0f, 1f)
                    ax = ((sx / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                    ay = ((sy / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                }
            } else hat = hatFromStick()
        }

        // 25 ms directional debounce: a direction change is held back until DIR_DEBOUNCE_MS passed since the last accepted one.
        val dirChanged = hat != lastH || ax != lastX || ay != lastY
        var oh = hat; var ox = ax; var oy = ay
        if (force) { macroHandler.removeCallbacks(dirRecheck); lastDirAt = 0L }
        else if (!dirChanged) macroHandler.removeCallbacks(dirRecheck)
        else {
            val now = SystemClock.uptimeMillis(); val since = now - lastDirAt
            if (lastDirAt != 0L && since < DIR_DEBOUNCE_MS) {
                oh = lastH; ox = lastX; oy = lastY
                macroHandler.removeCallbacks(dirRecheck); macroHandler.postDelayed(dirRecheck, DIR_DEBOUNCE_MS - since)
            } else { lastDirAt = now; macroHandler.removeCallbacks(dirRecheck) }
        }
        if (force || btn != lastB || oh != lastH || ox != lastX || oy != lastY) {
            lastB = btn; lastH = oh; lastX = ox; lastY = oy
            listener?.onGamepadStateChanged(btn, oh, ox, oy)
        }
    }

    /** Re-sends the real finger state (used right after a macro is released). */
    fun resyncOutput() { emit(true) }

    /** Drops every stuck input in the view; the caller sends the neutral HID report. */
    fun panicReset() {
        btnPtrs.clear(); podPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; dragPid = -1
        macroPid = -1; fastForwardOn = false
        macroHandler.removeCallbacks(turboTick); macroHandler.removeCallbacks(dirRecheck)
        turboRunning = false; turboPhase = true
        lastB = 0; lastH = 8; lastX = 0; lastY = 0; lastDirAt = 0L
        pressScale.clear(); pressVel.clear()
        invalidate()
    }

    private fun handleFlipTap() { listener?.onFlipDirectionTapped() }

    private fun aHeld() = btnPtrs.values.any { it == "A" || it == "AB" || it == "AC" || it == "ABC" }

    private fun kickTurbo() {
        if (turboA && !turboRunning && aHeld()) { turboRunning = true; turboPhase = true; macroHandler.postDelayed(turboTick, TURBO_HALF_MS) }
    }

    private fun stepSpring(id: String, target: Float): Float {
        var cur = pressScale[id] ?: 1f; var vel = pressVel[id] ?: 0f
        vel = (vel + (target - cur) * .30f) * .58f
        cur += vel
        if (abs(target - cur) < .002f && abs(vel) < .002f) { cur = target; vel = 0f } else springActive = true
        pressScale[id] = cur; pressVel[id] = vel
        return cur
    }

    private fun dm(col: Int) = if (oledDim) alp(col, 153) else col

    private companion object {
        const val PRESS_SCALE = .94f
        const val OLED_K = .6f
        const val DIR_DEBOUNCE_MS = 25L
        const val TURBO_HALF_MS = 33L
    }

    private fun alp(col: Int, a: Int) = Color.argb((Color.alpha(col) * a / 255).coerceIn(0, 255), Color.red(col), Color.green(col), Color.blue(col))
    private fun dp(v: Float) = v * resources.displayMetrics.density
}
'''

MAIN_KT = r'''package com.neonpad.gamepad

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.bluetooth.BluetoothDevice
import android.content.*
import android.content.pm.PackageManager
import android.content.res.ColorStateList
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.RenderEffect
import android.graphics.Shader
import android.graphics.Typeface
import android.graphics.drawable.ClipDrawable
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.LayerDrawable
import android.graphics.drawable.RippleDrawable
import android.media.AudioManager
import android.os.*
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.*
import android.view.animation.DecelerateInterpolator
import android.view.animation.OvershootInterpolator
import android.widget.*

class MainActivity : Activity(), GamepadCanvasView.Listener {
    private lateinit var root: FrameLayout
    private lateinit var canvas: GamepadCanvasView
    private lateinit var macro: MacroEngine
    private var hid: BluetoothHidService? = null
    private var bound = false
    private val prefs by lazy { getSharedPreferences(BluetoothHidService.PREFS_NAME, Context.MODE_PRIVATE) }

    private var gameId = ""
    private val team = mutableListOf("", "", "")
    private var activeSlot = 0
    private var editTeamSlot = 0
    private var vibPct = 60
    private var clickVol = 70
    private var customSlot = 0
    private var clickSound = false
    private var testHud = false
    private var macroSafe = false
    private var settingsTab = 0
    private var audio: AudioManager? = null
    private var curButtons = 0
    private var curHat = 8
    private var curX = 0
    private var curY = 0
    private var lastLivePulse = 0L

    @Suppress("DEPRECATION")
    private val vibrator: Vibrator? by lazy {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) (getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
        else getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
    }

    private var editBar: View? = null
    private var keysMenu: View? = null
    private var editSizeSet: ((Int) -> Unit)? = null
    private var editOpacitySet: ((Int) -> Unit)? = null
    private var editHideBtn: TextView? = null
    private var modal: FrameLayout? = null
    private var modalLocked = false
    private var settingsRefresh: (() -> Unit)? = null
    private var settingsCard: FrameLayout? = null
    private var hudView: TextView? = null

    private val discoveredDevices = linkedMapOf<String, BluetoothDevice>()
    private var btModalNearbyCol: LinearLayout? = null
    private var btModalPairedCol: LinearLayout? = null
    private var pendingBondAddr: String? = null
    private var btReceiverRegistered = false

    private val btReceiver = object : BroadcastReceiver() {
        @SuppressLint("MissingPermission")
        override fun onReceive(context: Context?, intent: Intent?) {
            when (intent?.action) {
                BluetoothDevice.ACTION_FOUND -> {
                    val dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    else @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE) ?: return
                    if (dev == null) return
                    val bonded = try { dev.bondState == BluetoothDevice.BOND_BONDED } catch (_: SecurityException) { false }
                    if (!bonded) { discoveredDevices[dev.address] = dev; refreshBtModalLists() }
                }
                BluetoothDevice.ACTION_BOND_STATE_CHANGED -> {
                    val dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    else @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE) ?: return
                    if (dev == null) return
                    if (intent.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE, BluetoothDevice.BOND_NONE) == BluetoothDevice.BOND_BONDED && dev.address == pendingBondAddr) {
                        pendingBondAddr = null; discoveredDevices.remove(dev.address); hid?.connectToDevice(dev); closeModal()
                    } else refreshBtModalLists()
                }
            }
        }
    }

    private val conn = object : ServiceConnection {
        override fun onServiceConnected(n: ComponentName?, s: IBinder?) {
            hid = (s as? BluetoothHidService.LocalBinder)?.getService() ?: return
            bound = true; hid?.initBluetooth()
            hid?.setStateListener { st, _ -> runOnUiThread { canvas.btState = st } }
            hid?.autoReconnect()
        }
        override fun onServiceDisconnected(n: ComponentName?) { hid = null; bound = false; runOnUiThread { canvas.btState = BluetoothHidService.ConnState.DISCONNECTED } }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) window.attributes.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        root = FrameLayout(this).apply { keepScreenOn = true }
        canvas = GamepadCanvasView(this).apply { listener = this@MainActivity }
        root.addView(canvas, FrameLayout.LayoutParams(-1, -1))
        setContentView(root)

        root.setOnApplyWindowInsetsListener { _, ins ->
            var l = 0; var t = 0; var r = 0; var b = 0
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) ins.displayCutout?.let { dc -> l = dc.safeInsetLeft; t = dc.safeInsetTop; r = dc.safeInsetRight; b = dc.safeInsetBottom }
            canvas.setSafeInsets(l, t, r, b); ins
        }
        immersive()
        audio = getSystemService(Context.AUDIO_SERVICE) as? AudioManager
        try { audio?.loadSoundEffects() } catch (_: Exception) {}
        loadPrefs()
        macro = MacroEngine({ b, h, _, _ ->
            sendPad(b, h, 0, 0)
            if (hudView != null) updateTesterStatus("Macro", String.format("btn=0x%04X hat=%d", b, h))
        }, { run -> canvas.macroLocked = run; if (!run) canvas.resyncOutput() })
        macro.stepMs = if (macroSafe) 32L else 22L
        applyHud()
        checkPermsAndStart()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) { super.onWindowFocusChanged(hasFocus); if (hasFocus) immersive() }
    override fun onDestroy() { unregisterBtReceiver(); macro.stop(); if (bound) { unbindService(conn); bound = false }; super.onDestroy() }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (modal != null) { closeModal(); return }
        if (canvas.editMode) { canvas.cancelEditChanges(); hideEditBar(); return }
        onBackButtonChanged(true)
        canvas.macroHandler.postDelayed({ onBackButtonChanged(false) }, 45L)
    }

    @Suppress("DEPRECATION")
    private fun immersive() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            window.setDecorFitsSystemWindows(false)
            window.insetsController?.let { it.hide(WindowInsets.Type.systemBars()); it.systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE }
        } else {
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_STABLE or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
        }
    }

    private fun checkPermsAndStart() {
        val perms = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            arrayOf(Manifest.permission.BLUETOOTH_CONNECT, Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_ADVERTISE, Manifest.permission.ACCESS_FINE_LOCATION)
        } else arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
        val need = perms.filter { checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED }
        if (need.isNotEmpty()) { requestPermissions(need.toTypedArray(), 901); return }
        val i = Intent(this, BluetoothHidService::class.java); startService(i); bindService(i, conn, Context.BIND_AUTO_CREATE)
    }

    override fun onRequestPermissionsResult(rc: Int, p: Array<out String>, gr: IntArray) {
        super.onRequestPermissionsResult(rc, p, gr)
        if (rc == 901) { val i = Intent(this, BluetoothHidService::class.java); startService(i); bindService(i, conn, Context.BIND_AUTO_CREATE) }
    }

    // ---------------------------------------------------------------- prefs / auto-save

    private fun loadPrefs() {
        canvas.mode = ControllerMode.values()[prefs.getInt("ctrl_mode", 0).coerceIn(0, 1)]
        canvas.standardLeftType = StandardLeftType.values()[prefs.getInt("std_left", 0).coerceIn(0, 1)]
        canvas.theme = GamepadTheme.values()[prefs.getInt("theme_pro", 0).coerceIn(0, GamepadTheme.values().lastIndex)]
        canvas.oledDim = prefs.getBoolean("oled_dim", false)
        canvas.turboA = prefs.getBoolean("turbo_a", false)
        canvas.showFastForward = prefs.getBoolean("show_ff", false)
        canvas.showL3R3 = prefs.getBoolean("show_l3r3", true)
        canvas.deadzonePct = prefs.getInt("deadzone", 15).coerceIn(5, 35)
        canvas.sensitivityPct = prefs.getInt("sensitivity", 100).coerceIn(50, 150)
        canvas.facingLeft = prefs.getBoolean("facing_left", false)
        vibPct = prefs.getInt("vibration", 60).coerceIn(0, 100)
        clickVol = prefs.getInt("click_vol", 70).coerceIn(0, 100)
        clickSound = prefs.getBoolean("click_sound", false)
        testHud = prefs.getBoolean("test_hud", false)
        macroSafe = prefs.getBoolean("macro_safe", false)

        val spec = MoveCatalog.getGame(prefs.getString("last_game", "") ?: "")
        gameId = spec?.id ?: ""
        activeSlot = 0
        if (spec != null) {
            for (i in 0..2) {
                val saved = prefs.getString("last_team_$i", null) ?: prefs.getString("team_${spec.id}_$i", null)
                team[i] = if (saved != null && spec.roster.contains(saved)) saved else spec.roster.getOrElse(i % spec.roster.size) { spec.roster[0] }
            }
            activeSlot = prefs.getInt("last_active_slot", 0).coerceIn(0, 2)
        }
        editTeamSlot = activeSlot
        syncFighter()
    }

    /** Persists the selected game and all 3 team slots so they come back after a restart. */
    private fun saveSelection() {
        val ed = prefs.edit().putString("last_game", gameId).putInt("last_active_slot", activeSlot)
        for (i in 0..2) {
            ed.putString("last_team_$i", team[i])
            if (gameId.isNotEmpty() && team[i].isNotEmpty()) ed.putString("team_${gameId}_$i", team[i])
        }
        ed.apply()
    }

    private fun loadTeamFor(g: GameSpec) {
        for (i in 0..2) {
            val s = prefs.getString("team_${g.id}_$i", null)
            team[i] = if (s != null && g.roster.contains(s)) s else g.roster.getOrElse(i % g.roster.size) { g.roster[0] }
        }
    }

    /** ABC follows the game (power-up games only) unless the player forced it ON or OFF from "+ Keys". */
    private fun abcOn(): Boolean {
        val p = prefs.getInt("abc_${gameId.ifEmpty { "none" }}", -1)
        return if (p == -1) MoveCatalog.getGame(gameId)?.hasAbc == true else p == 1
    }

    private fun applyKeys() {
        canvas.showAbcButton = abcOn()
        canvas.showAc = prefs.getBoolean("show_ac", false)
        canvas.showBd = prefs.getBoolean("show_bd", false)
    }

    private fun syncFighter() {
        val spec = MoveCatalog.getGame(gameId)
        canvas.selectedEdition = spec?.id ?: ""
        applyKeys()
        if (spec == null) { canvas.activeFighterCode = ""; canvas.superLabels = listOf(null, null, null); return }
        val f = team[activeSlot]
        canvas.activeFighterCode = f
        canvas.superLabels = (0..2).map { i -> val lbl = spec.supers.getOrNull(i); if (lbl != null && getMacro(gameId, f, i).isNotBlank()) lbl else null }
    }

    private fun getMacro(gid: String, f: String, slot: Int) = prefs.getString("cm_${gid}_${f}_$slot", null) ?: MoveCatalog.getDefaultMoves(gid, f).getOrElse(slot) { "" }

    // ---------------------------------------------------------------- HID output

    /** Single exit point: hat in 0..7 -> analog is zeroed; no hat -> hat = 8 and analog passes through. */
    private fun sendPad(b: Int, h: Int, x: Int, y: Int) {
        val hat = if (h in 0..7) h else 8
        val ax = if (hat == 8) x else 0
        val ay = if (hat == 8) y else 0
        hid?.sendGamepadReport(b, hat, ax, ay, 0)
    }

    override fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int) {
        curButtons = buttons; curHat = hat; curX = x; curY = y
        sendPad(buttons, hat, x, y)
        if (hudView != null) updateTesterStatus("Pad", String.format("btn=0x%04X hat=%d x=%d y=%d", buttons, hat, x, y))
    }

    /** Original Android TV BACK: Consumer Control AC Back (0x0224) plus gamepad BTN_B. */
    override fun onBackButtonChanged(pressed: Boolean) {
        if (pressed) {
            hid?.sendConsumerBack(true)
            sendPad(curButtons or MoveCatalog.BTN_B, curHat, curX, curY)
            canvas.macroHandler.postDelayed({ sendPad(curButtons, curHat, curX, curY) }, 40L)
        } else {
            hid?.sendConsumerBack(false)
            sendPad(curButtons, curHat, curX, curY)
        }
        updateTesterStatus("BACK", if (pressed) "AC Back 0x0224 + BTN_B" else "Released")
    }

    override fun onFastForwardToggled(active: Boolean) {
        hid?.sendKeyboardKey(if (active) MoveCatalog.KEY_SPACE else 0x00)
        updateTesterStatus("FF (${if (active) "ON" else "OFF"})", if (active) "Space 0x2C Held" else "0x00 Released")
    }

    override fun onTriggerMacro(slotIndex: Int) {
        if (gameId.isEmpty() || team[activeSlot].isEmpty()) return
        val seq = getMacro(gameId, team[activeSlot], slotIndex)
        if (seq.isNotBlank()) macro.hold(seq, canvas.facingLeft)
    }

    override fun onMacroRelease() { macro.release() }

    override fun onFlipDirectionTapped() { canvas.facingLeft = !canvas.facingLeft; prefs.edit().putBoolean("facing_left", canvas.facingLeft).apply() }

    override fun onTeamCycleTapped() {
        if (gameId.isEmpty()) return
        activeSlot = (activeSlot + 1) % 3; editTeamSlot = activeSlot
        syncFighter(); saveSelection()
    }

    /** Flushes every stuck input: buttons = 0, hat = 8, x = 0, y = 0 and keyboard 0x00. */
    private fun panicReset() {
        macro.release()
        canvas.panicReset()
        curButtons = 0; curHat = 8; curX = 0; curY = 0
        hid?.sendNeutralAll()
        updateTesterStatus("PANIC RESET", "btn=0x0000 hat=8 x=0 y=0 kbd=0x00")
    }

    override fun onHapticTap() {
        if (vibPct <= 0) return
        val v = vibrator ?: return
        val amp = (1 + (vibPct - 1) * 254 / 99).coerceIn(1, 255)
        val ms = (8 + (vibPct - 1) * 27 / 99).toLong().coerceIn(8L, 35L)
        try { v.vibrate(VibrationEffect.createOneShot(ms, amp)) } catch (_: Exception) {}
    }

    private fun playClick(volPct: Int) {
        if (volPct <= 0) return
        try { audio?.playSoundEffect(AudioManager.FX_KEY_CLICK, volPct / 100f) } catch (_: Exception) {}
    }

    override fun onButtonClick() { if (clickSound) playClick(clickVol) }

    /** Live slider preview: fires a pulse / click at the new intensity, throttled so dragging stays smooth. */
    private fun livePreview(fromUser: Boolean, action: () -> Unit) {
        if (!fromUser) return
        val now = SystemClock.uptimeMillis()
        if (now - lastLivePulse < 70L) return
        lastLivePulse = now; action()
    }

    override fun onEditSelectionChanged(ctrl: ControlConfig) {
        editSizeSet?.invoke((ctrl.scale * 100f).toInt().coerceIn(50, 180))
        editOpacitySet?.invoke((ctrl.alpha * 100f).toInt().coerceIn(20, 100))
        editHideBtn?.text = if (ctrl.visible) "Hide" else "Show"
    }

    // ---------------------------------------------------------------- floating test HUD

    private fun applyHud() {
        if (testHud) {
            if (hudView == null) {
                val tv = TextView(this).apply {
                    setTextColor(0xFF00E676.toInt()); textSize = 11f; typeface = Typeface.MONOSPACE; text = "Test: waiting for input"
                    setPadding(dp(10), dp(5), dp(10), dp(5)); background = bg(0xAA000000.toInt(), 0x5500E676, 10f)
                }
                root.addView(tv, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(10) })
                hudView = tv
                if (canvas.editMode) tv.visibility = View.GONE
            }
            modal?.bringToFront()
        } else {
            hudView?.let { root.removeView(it) }; hudView = null
        }
    }

    private fun updateTesterStatus(name: String, detail: String) {
        val h = hudView ?: return
        val st = if (hid?.getConnectionState() == BluetoothHidService.ConnState.CONNECTED) "HID: Connected" else "HID: Local Preview"
        h.text = "Pressed: $name | $detail | $st"
    }

    // ---------------------------------------------------------------- Bluetooth dialog

    private fun registerBtReceiver() {
        if (btReceiverRegistered) return
        val f = IntentFilter().apply { addAction(BluetoothDevice.ACTION_FOUND); addAction(BluetoothDevice.ACTION_BOND_STATE_CHANGED) }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) registerReceiver(btReceiver, f, Context.RECEIVER_EXPORTED) else registerReceiver(btReceiver, f)
        btReceiverRegistered = true
    }

    private fun unregisterBtReceiver() {
        if (!btReceiverRegistered) return
        try { unregisterReceiver(btReceiver) } catch (_: Exception) {}
        btReceiverRegistered = false
    }

    override fun onOpenBluetoothModal() {
        closeModal(); discoveredDevices.clear(); registerBtReceiver(); hid?.startDiscovery()
        val bd = backdrop(false); val card = glassCard(460); val col = vcol(); card.addView(col)
        col.addView(grabber()); col.addView(title("Bluetooth TV Connection", 16f))
        val st = hid?.getConnectionState() ?: BluetoothHidService.ConnState.DISCONNECTED
        col.addView(TextView(this).apply {
            text = when (st) { BluetoothHidService.ConnState.CONNECTED -> "Connected: ${hid?.getConnectedDeviceName() ?: "TV"}"; BluetoothHidService.ConnState.CONNECTING -> "Connecting..."; else -> "Scanning nearby TVs..." }
            setTextColor(if (st == BluetoothHidService.ConnState.CONNECTED) 0xFF00E676.toInt() else 0xFFB0BEC5.toInt()); textSize = 13f; setPadding(0, dp(2), 0, dp(8))
        })
        val topRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        topRow.addView(actionBtn("Scan / Refresh", 0xFF7AD7FF.toInt()) { discoveredDevices.clear(); hid?.startDiscovery(); refreshBtModalLists() })
        if (hid?.getLastDeviceAddress() != null) topRow.addView(actionBtn("Reconnect Last", 0xFF00E676.toInt()) { hid?.reconnectLastDevice(); closeModal() })
        if (st == BluetoothHidService.ConnState.CONNECTED) topRow.addView(actionBtn("Disconnect", 0xFFFF3B30.toInt()) { hid?.disconnectCurrent(); closeModal() })
        col.addView(topRow, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })

        val sc = ScrollView(this); val inner = vcol(); sc.addView(inner)
        inner.addView(title("Available Devices (Nearby TVs)", 13f))
        val nearCol = vcol(); btModalNearbyCol = nearCol; inner.addView(nearCol)
        inner.addView(title("Paired Devices", 13f))
        val pairCol = vcol(); btModalPairedCol = pairCol; inner.addView(pairCol)

        // The list takes only what is left so the bottom button is never squeezed or clipped.
        val listH = ((resources.displayMetrics.heightPixels * .88f).toInt() - dp(250)).coerceIn(dp(90), dp(190))
        col.addView(sc, LinearLayout.LayoutParams(-1, listH))

        val openBtn = actionBtn("Open Bluetooth Settings", 0xFF7AD7FF.toInt()) { startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS)) }
        openBtn.setPadding(dp(16), dp(14), dp(16), dp(14)); openBtn.minHeight = dp(48)
        col.addView(openBtn, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(12); bottomMargin = dp(4) })
        showModal(bd, card, false)
        refreshBtModalLists()
    }

    @SuppressLint("MissingPermission")
    private fun refreshBtModalLists() {
        val near = btModalNearbyCol ?: return; val pair = btModalPairedCol ?: return
        near.removeAllViews(); pair.removeAllViews()
        if (discoveredDevices.isEmpty()) near.addView(TextView(this).apply { text = "Scanning for nearby Bluetooth TVs..."; setTextColor(0xFF90A4AE.toInt()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        else for (d in discoveredDevices.values) {
            val dn = try { d.name ?: "Bluetooth TV" } catch (_: SecurityException) { d.address }
            near.addView(TextView(this).apply {
                text = "$dn (${d.address}) - Tap to Pair & Connect"; setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                background = bg(0x227AD7FF, 0x447AD7FF, 10f); setOnClickListener { pendingBondAddr = d.address; try { d.createBond() } catch (_: SecurityException) {} }
            }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
        val paired = hid?.getPairedDevices() ?: emptyList()
        if (paired.isEmpty()) pair.addView(TextView(this).apply { text = "No paired devices yet."; setTextColor(0xFF90A4AE.toInt()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        else for (d in paired) {
            val dn = try { d.name ?: d.address } catch (_: SecurityException) { d.address }
            pair.addView(TextView(this).apply {
                text = "$dn (${d.address})"; setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                background = bg(0x22FFFFFF, 0x33FFFFFF, 10f); setOnClickListener { hid?.connectToDevice(d); closeModal() }
            }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
    }

    // ---------------------------------------------------------------- Settings dialog (4 tabs, frosted glass)

    override fun onOpenSettingsModal() {
        closeModal()
        val bd = backdrop(true); val card = glassCard(660); settingsCard = card
        val outer = vcol(); card.addView(outer)

        val header = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val tabBar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setPadding(dp(3), dp(3), dp(3), dp(3)); background = bg(0x22FFFFFF, 0x33FFFFFF, 16f) }
        val tabNames = listOf("Game & Team", "Controls", "Feel & Sliders", "Themes")
        val tabViews = mutableListOf<TextView>()
        val bodies = listOf(vcol(), vcol(), vcol(), vcol())

        fun styleTabs() {
            tabViews.forEachIndexed { j, v ->
                if (j == settingsTab) { v.setTextColor(onAcc()); v.background = pillBg(true, canvas.theme.acc, 12) }
                else { v.setTextColor(0xFFB0BEC5.toInt()); v.background = bg(0, 0, 12f) }
            }
        }
        fun showTab(i: Int, animate: Boolean) {
            val prev = settingsTab; settingsTab = i; styleTabs()
            if (!animate || prev == i) {
                bodies.forEachIndexed { j, v -> v.animate().cancel(); v.visibility = if (j == i) View.VISIBLE else View.GONE; v.alpha = 1f; v.translationX = 0f }
                return
            }
            val old = bodies[prev]; val nw = bodies[i]; val dir = if (i > prev) 1 else -1
            old.animate().cancel(); nw.animate().cancel()
            old.animate().alpha(0f).translationX(-dir * dp(18).toFloat()).setDuration(110L).withEndAction {
                if (bodies[settingsTab] !== old) old.visibility = View.GONE
                old.alpha = 1f; old.translationX = 0f
            }.start()
            nw.alpha = 0f; nw.translationX = dir * dp(18).toFloat(); nw.visibility = View.VISIBLE
            nw.animate().alpha(1f).translationX(0f).setDuration(200L).setStartDelay(70L).setInterpolator(DecelerateInterpolator()).start()
        }
        tabNames.forEachIndexed { i, n ->
            val tv = TextView(this).apply { text = n; textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(4), dp(8), dp(4), dp(8)); setOnClickListener { showTab(i, true) } }
            fx(tv, 12); tabViews.add(tv); tabBar.addView(tv, LinearLayout.LayoutParams(0, -2, 1f))
        }
        val closeBtn = IconView(this, IconView.CLOSE).apply { tint = Color.WHITE; background = pillBg(false, canvas.theme.acc, 18); setOnClickListener { closeModal() } }
        fx(closeBtn, 18)
        header.addView(tabBar, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(closeBtn, LinearLayout.LayoutParams(dp(38), dp(38)).apply { leftMargin = dp(8) })
        outer.addView(header)

        val bodyMax = (resources.displayMetrics.heightPixels - dp(20) - dp(24) - dp(46) - dp(48) - dp(16)).coerceAtLeast(dp(120))
        val sc = MaxHeightScrollView(this, bodyMax).apply { isVerticalScrollBarEnabled = false; overScrollMode = View.OVER_SCROLL_NEVER }
        val host = FrameLayout(this); sc.addView(host)
        bodies.forEach { host.addView(it, FrameLayout.LayoutParams(-1, -2)) }
        outer.addView(sc, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })

        // Permanent footer: slim glass-red Exit App, visible on every tab.
        val exit = TextView(this).apply {
            text = "Exit App"; setTextColor(0xFFFF8A80.toInt()); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            setPadding(dp(12), dp(8), dp(12), dp(8)); background = glassRed()
            setOnClickListener { macro.stop(); hid?.shutdownAndExit(); finishAffinity() }
        }
        fx(exit, 12)
        outer.addView(exit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })

        fun fill() {
            bodies.forEach { it.removeAllViews() }
            buildGameTab(bodies[0]); buildControlsTab(bodies[1]); buildFeelTab(bodies[2]); buildThemesTab(bodies[3])
        }
        settingsRefresh = {
            card.background = frostedBg(); fill(); styleTabs()
            closeBtn.background = pillBg(false, canvas.theme.acc, 18); fx(closeBtn, 18)
            exit.background = glassRed()
        }
        fill(); settingsTab = settingsTab.coerceIn(0, 3)
        showTab(settingsTab, false)
        showModal(bd, card, true)
    }

    /** Rebuilds every open Settings control with the new theme so no old color can stay behind. */
    private fun refreshDialogTheme() { settingsRefresh?.invoke() }

    private fun buildGameTab(t: LinearLayout) {
        t.addView(label("Controller Mode"))
        val arcSec = vcol(); val stdSec = vcol()
        lateinit var ac: TextView; lateinit var stc: TextView
        fun refMode() {
            val a = canvas.mode == ControllerMode.ARCADE
            styleChip(ac, a); styleChip(stc, !a)
            arcSec.visibility = if (a) View.VISIBLE else View.GONE; stdSec.visibility = if (a) View.GONE else View.VISIBLE
        }
        ac = chip("Arcade Fighting") { canvas.mode = ControllerMode.ARCADE; prefs.edit().putInt("ctrl_mode", 0).apply(); refMode() }
        stc = chip("Standard Gamepad") { canvas.mode = ControllerMode.STANDARD; prefs.edit().putInt("ctrl_mode", 1).apply(); refMode() }
        t.addView(rowOf(ac, stc))

        stdSec.addView(label("Left Control Type (Standard Mode)"))
        lateinit var dpC: TextView; lateinit var anC: TextView
        fun refLeft() { val d = canvas.standardLeftType == StandardLeftType.DPAD; styleChip(dpC, d); styleChip(anC, !d) }
        dpC = chip("Classic Plus (+) D-Pad") { canvas.standardLeftType = StandardLeftType.DPAD; prefs.edit().putInt("std_left", 0).apply(); refLeft() }
        anC = chip("Analog Joystick") { canvas.standardLeftType = StandardLeftType.ANALOG; prefs.edit().putInt("std_left", 1).apply(); refLeft() }
        stdSec.addView(rowOf(dpC, anC)); refLeft(); t.addView(stdSec)

        buildArcadeUi(arcSec); t.addView(arcSec); refMode()
    }

    private fun buildControlsTab(t: LinearLayout) {
        val turbo = toggle({ if (canvas.turboA) "Turbo (A): ON" else "Turbo (A): OFF" }, { canvas.turboA }) {
            canvas.turboA = !canvas.turboA; prefs.edit().putBoolean("turbo_a", canvas.turboA).apply()
        }
        val ff = toggle({ if (canvas.showFastForward) "Fast Forward: ON" else "Fast Forward: OFF" }, { canvas.showFastForward }) {
            canvas.showFastForward = !canvas.showFastForward
            if (!canvas.showFastForward && canvas.fastForwardOn) { canvas.fastForwardOn = false; hid?.sendKeyboardKey(0x00) }
            prefs.edit().putBoolean("show_ff", canvas.showFastForward).apply()
        }
        val l3 = toggle({ if (canvas.showL3R3) "L3 / R3: ON" else "L3 / R3: OFF" }, { canvas.showL3R3 }) {
            canvas.showL3R3 = !canvas.showL3R3; prefs.edit().putBoolean("show_l3r3", canvas.showL3R3).apply()
        }
        val test = toggle({ if (testHud) "Test: ON" else "Test: OFF" }, { testHud }) {
            testHud = !testHud; prefs.edit().putBoolean("test_hud", testHud).apply(); applyHud()
        }
        val spd = toggle({ if (macroSafe) "Macro Speed: Safe" else "Macro Speed: Normal" }, { macroSafe }) {
            macroSafe = !macroSafe; macro.stepMs = if (macroSafe) 32L else 22L; prefs.edit().putBoolean("macro_safe", macroSafe).apply()
        }
        val edit = actionBtn("Edit Layout", 0xFF7AD7FF.toInt()) { closeModal(); canvas.editMode = true; showEditBar() }
        val panic = actionBtn("Panic Reset", 0xFFFF5252.toInt()) { panicReset() }
        t.addView(rowOf(turbo, ff)); t.addView(rowOf(l3, test)); t.addView(rowOf(spd, edit)); t.addView(rowOf(panic))
    }

    private fun buildFeelTab(t: LinearLayout) {
        t.addView(neonSlider("Joystick Deadzone", 5, 35, canvas.deadzonePct) { v, _ -> canvas.deadzonePct = v; prefs.edit().putInt("deadzone", v).apply() })
        t.addView(neonSlider("Stick Sensitivity", 50, 150, canvas.sensitivityPct) { v, _ -> canvas.sensitivityPct = v; prefs.edit().putInt("sensitivity", v).apply() })
        t.addView(neonSlider("Haptic / Vibration Strength", 0, 100, vibPct) { v, u ->
            vibPct = v; prefs.edit().putInt("vibration", v).apply(); livePreview(u) { onHapticTap() }
        })
        val snd = toggle({ if (clickSound) "Click Sound: ON" else "Click Sound: OFF" }, { clickSound }) {
            clickSound = !clickSound; prefs.edit().putBoolean("click_sound", clickSound).apply()
            if (clickSound) playClick(clickVol)
        }
        t.addView(rowOf(snd))
        t.addView(neonSlider("Click Volume", 0, 100, clickVol) { v, u ->
            clickVol = v; prefs.edit().putInt("click_vol", v).apply(); livePreview(u) { playClick(v) }
        })
    }

    private fun buildThemesTab(t: LinearLayout) {
        t.addView(label("Pro Themes"))
        val btns = mutableListOf<TextView>()
        fun refThemes() { GamepadTheme.values().forEachIndexed { i, th -> btns[i].background = themeBtnBg(th, canvas.theme == th) } }
        GamepadTheme.values().forEachIndexed { i, th ->
            val b = TextView(this).apply {
                text = th.title; setTextColor(th.btnTxt); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
                setPadding(dp(8), dp(14), dp(8), dp(14)); background = themeBtnBg(th, canvas.theme == th)
                setOnClickListener { v ->
                    canvas.theme = th; canvas.invalidate()
                    prefs.edit().putInt("theme_pro", i).apply(); refThemes()
                    v.post { refreshDialogTheme() }
                }
            }
            fx(b, 14); btns.add(b)
        }
        t.addView(rowOf(btns[0], btns[1])); t.addView(rowOf(btns[2], btns[3]))
        val oled = toggle({ if (canvas.oledDim) "OLED Dim Mode: ON" else "OLED Dim Mode: OFF" }, { canvas.oledDim }) {
            canvas.oledDim = !canvas.oledDim; prefs.edit().putBoolean("oled_dim", canvas.oledDim).apply()
        }
        t.addView(rowOf(oled))
    }

    private fun buildArcadeUi(p: LinearLayout) {
        p.addView(label("Arcade Game / Edition (tap to select, tap again to deselect)"))
        val gs = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }
        val gr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; gs.addView(gr); p.addView(gs)
        val gChips = mutableMapOf<String, TextView>()

        val teamBox = vcol(); teamBox.visibility = if (gameId.isEmpty()) View.GONE else View.VISIBLE
        p.addView(teamBox)

        teamBox.addView(label("3-Player Team Picker (search to fill the active slot)"))
        val slRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; teamBox.addView(slRow)
        val slChips = mutableListOf<TextView>()
        val search = EditText(this).apply {
            hint = "Type a name (e.g. KYO, MAY, O. IORI)..."; setHintTextColor(0xFF8A96A8.toInt()); setTextColor(Color.WHITE); textSize = 12f
            setSingleLine(true); setPadding(dp(12), dp(7), dp(12), dp(7)); background = bg(0x22FFFFFF, 0x44FFFFFF, 12f)
        }
        teamBox.addView(search, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })
        val rsSc = HorizontalScrollView(this).apply { visibility = View.GONE; isHorizontalScrollBarEnabled = false }
        val rsRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; rsSc.addView(rsRow)
        teamBox.addView(rsSc, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })

        val cPanel = vcol().apply { visibility = View.GONE; setPadding(dp(10), dp(8), dp(10), dp(8)); background = bg(0x18FFFFFF, 0x33FFFFFF, 14f) }
        val cBtn = actionBtn("+ Create / Edit Custom Macro", 0xFFFFB300.toInt()) {}
        teamBox.addView(cBtn, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })
        teamBox.addView(cPanel, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })

        val mEdit = EditText(this).apply { hint = "D DF R D DF R+A"; setHintTextColor(0xFF8A96A8.toInt()); setTextColor(Color.WHITE); textSize = 12f; setPadding(dp(10), dp(7), dp(10), dp(7)); background = bg(0x22000000, 0x44FFFFFF, 10f) }
        val ssRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        fun refCustom() {
            val sp = MoveCatalog.getGame(gameId) ?: return
            val f = team[activeSlot]; if (f.isEmpty()) return
            mEdit.setText(getMacro(gameId, f, customSlot)); ssRow.removeAllViews()
            sp.supers.forEachIndexed { idx, l -> if (l != null) { val ch = chip("$f $l") { customSlot = idx; refCustom() }; styleChip(ch, customSlot == idx); ssRow.addView(ch) } }
        }
        cBtn.setOnClickListener { cPanel.visibility = if (cPanel.visibility == View.VISIBLE) View.GONE else View.VISIBLE; if (cPanel.visibility == View.VISIBLE) refCustom() }
        val ssSc = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }; ssSc.addView(ssRow)
        cPanel.addView(ssSc); cPanel.addView(mEdit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })
        cPanel.addView(TextView(this).apply { text = "Syntax: U D L R DF DB UF UB A B C D! AB BC CD AC BD ABC WAIT  |  L*30 = hold 30 steps  |  DF+B = together (last token stays held)"; setTextColor(0xFF90A4AE.toInt()); textSize = 10f; setPadding(0, dp(4), 0, dp(4)) })
        val tkSc = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }; val tkRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (tk in listOf("D", "DF", "R", "DB", "L", "U", "A", "B", "C", "D!", "AB", "BC", "CD", "AC", "BD", "WAIT")) tkRow.addView(chip(tk) { val cur = mEdit.text.toString().trim(); mEdit.setText(if (cur.isEmpty()) tk else "$cur $tk"); mEdit.setSelection(mEdit.text.length) })
        tkSc.addView(tkRow); cPanel.addView(tkSc)
        val br = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        br.addView(actionBtn("Clear", 0xFF90A4AE.toInt()) { mEdit.setText("") })
        br.addView(actionBtn("Test", 0xFF00E676.toInt()) { val q = mEdit.text.toString(); if (q.isNotBlank()) macro.play(q, canvas.facingLeft) })
        br.addView(actionBtn("Save", 0xFF7AD7FF.toInt()) { if (gameId.isNotEmpty() && team[activeSlot].isNotEmpty()) { prefs.edit().putString("cm_${gameId}_${team[activeSlot]}_$customSlot", mEdit.text.toString().trim()).apply(); syncFighter() } })
        cPanel.addView(br, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })

        fun refSlots() { slChips.forEachIndexed { i, v -> v.text = "Slot ${i + 1}: ${team[i].ifEmpty { "-" }}"; styleChip(v, editTeamSlot == i) } }
        fun refRoster(q: String) {
            rsRow.removeAllViews()
            val uq = q.trim().uppercase(); val spec = MoveCatalog.getGame(gameId)
            if (uq.isEmpty() || spec == null) { rsSc.visibility = View.GONE; return }
            val hits = spec.roster.filter { it.contains(uq) }
            rsSc.visibility = if (hits.isEmpty()) View.GONE else View.VISIBLE
            for (code in hits) {
                val ch = chip(code) {
                    // Fill the active slot, clear the search box and auto-advance Slot 1 -> Slot 2 -> Slot 3.
                    team[editTeamSlot] = code
                    prefs.edit().putString("team_${gameId}_$editTeamSlot", code).apply()
                    val next = (editTeamSlot + 1).coerceAtMost(2)
                    editTeamSlot = next; activeSlot = next
                    syncFighter(); saveSelection(); refSlots()
                    search.setText("")
                    if (cPanel.visibility == View.VISIBLE) refCustom()
                }
                styleChip(ch, team[editTeamSlot] == code); rsRow.addView(ch)
            }
        }
        for (i in 0..2) {
            val sc = chip("Slot ${i + 1}") { editTeamSlot = i; activeSlot = i; syncFighter(); saveSelection(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom() }
            slChips.add(sc); slRow.addView(sc)
        }
        for (g in MoveCatalog.games) {
            val gc = chip(g.chip) {
                if (gameId == g.id) {
                    gameId = ""; teamBox.visibility = View.GONE; search.setText("")
                } else {
                    gameId = g.id; teamBox.visibility = View.VISIBLE
                    loadTeamFor(g); activeSlot = 0; editTeamSlot = 0
                }
                gChips.forEach { (id, v) -> styleChip(v, id == gameId) }
                syncFighter(); saveSelection(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom()
            }
            gChips[g.id] = gc; styleChip(gc, g.id == gameId); gr.addView(gc)
        }
        search.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, st: Int, c: Int, a: Int) = Unit
            override fun onTextChanged(s: CharSequence?, st: Int, b: Int, c: Int) = Unit
            override fun afterTextChanged(s: Editable?) = refRoster(s?.toString() ?: "")
        })
        refSlots(); refRoster("")
    }

    // ---------------------------------------------------------------- Edit Layout toolbar

    private fun showEditBar() {
        hideEditBar()
        hudView?.visibility = View.GONE
        val tint = canvas.theme.acc

        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10), dp(8), dp(10), dp(8))
            background = GradientDrawable().apply { setColor(0xE60D131F.toInt()); cornerRadius = dp(22).toFloat(); setStroke(dp(1), withAlpha(tint, 0x88)) }
        }
        // Left group: HUD stepper capsules
        val size = stepperPill("Size", 50, 180, 100) { v -> canvas.updateSelectedScale(v / 100f) }
        val opacity = stepperPill("Opacity", 20, 100, 94) { v -> canvas.updateSelectedAlpha(v / 100f) }
        editSizeSet = size.second; editOpacitySet = opacity.second
        bar.addView(size.first, LinearLayout.LayoutParams(dp(150), -2).apply { rightMargin = dp(8) })
        bar.addView(opacity.first, LinearLayout.LayoutParams(dp(158), -2))
        bar.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f).apply { leftMargin = dp(10) })

        // Right group: vector icons + actions
        val grid = IconView(this, IconView.GRID).apply { background = pillBg(false, tint, 14) }
        fun refGrid() { grid.tint = if (canvas.gridEnabled) tint else Color.WHITE; grid.invalidate() }
        refGrid(); grid.setOnClickListener { canvas.gridEnabled = !canvas.gridEnabled; refGrid() }
        fx(grid, 14)
        bar.addView(grid, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        val hBtn = textPill("Hide") { }
        hBtn.setOnClickListener { hBtn.text = if (canvas.toggleSelectedVisibility()) "Hide" else "Show" }
        editHideBtn = hBtn; bar.addView(hBtn, LinearLayout.LayoutParams(-2, dp(36)).apply { rightMargin = dp(6) })

        val keysBtn = textPill("+ Keys") { toggleKeysMenu() }
        bar.addView(keysBtn, LinearLayout.LayoutParams(-2, dp(36)).apply { rightMargin = dp(6) })

        val reset = IconView(this, IconView.RESET).apply { background = pillBg(false, 0xFFFFB300.toInt(), 14); tint = 0xFFFFB300.toInt() }
        reset.setOnClickListener { canvas.resetCurrentLayoutDefaults() }; fx(reset, 14)
        bar.addView(reset, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        val cancel = IconView(this, IconView.CLOSE).apply { background = pillBg(false, 0xFFFF3B30.toInt(), 14); tint = 0xFFFF6B60.toInt() }
        cancel.setOnClickListener { canvas.cancelEditChanges(); hideEditBar() }; fx(cancel, 14)
        bar.addView(cancel, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        val ok = IconView(this, IconView.CHECK).apply { background = pillBg(true, 0xFF00C853.toInt(), 14); tint = Color.WHITE }
        ok.setOnClickListener { canvas.saveEditChanges(); hideEditBar() }; fx(ok, 14)
        bar.addView(ok, LinearLayout.LayoutParams(dp(40), dp(36)))

        val scroll = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; isFillViewport = true; addView(bar, FrameLayout.LayoutParams(-1, -2)) }
        root.addView(scroll, FrameLayout.LayoutParams(-1, -2).apply { gravity = Gravity.TOP; topMargin = dp(10); leftMargin = dp(10); rightMargin = dp(10) })
        editBar = scroll
        canvas.getSelectedControl()?.let { onEditSelectionChanged(it) }
    }

    private fun hideEditBar() {
        keysMenu?.let { root.removeView(it) }; keysMenu = null
        editBar?.let { root.removeView(it) }; editBar = null
        editSizeSet = null; editOpacitySet = null; editHideBtn = null
        hudView?.visibility = View.VISIBLE
    }

    /** Compact popup with toggles for AC, BD and ABC. */
    private fun toggleKeysMenu() {
        if (keysMenu != null) { root.removeView(keysMenu); keysMenu = null; return }
        val card = vcol().apply {
            setPadding(dp(10), dp(8), dp(10), dp(10)); background = frostedBg()
            alpha = 0f; scaleX = .94f; scaleY = .94f
        }
        card.addView(TextView(this).apply { text = "Extra keys"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(2), 0, 0, dp(4)) })
        val ac = toggle({ if (canvas.showAc) "AC: ON" else "AC: OFF" }, { canvas.showAc }) { canvas.showAc = !canvas.showAc; prefs.edit().putBoolean("show_ac", canvas.showAc).apply() }
        val bd = toggle({ if (canvas.showBd) "BD: ON" else "BD: OFF" }, { canvas.showBd }) { canvas.showBd = !canvas.showBd; prefs.edit().putBoolean("show_bd", canvas.showBd).apply() }
        val abc = toggle({ if (canvas.showAbcButton) "ABC: ON" else "ABC: OFF" }, { canvas.showAbcButton }) {
            val now = !canvas.showAbcButton
            prefs.edit().putInt("abc_${gameId.ifEmpty { "none" }}", if (now) 1 else 0).apply(); canvas.showAbcButton = now
        }
        card.addView(rowOf(ac, bd, abc))
        root.addView(card, FrameLayout.LayoutParams(dp(276), -2).apply { gravity = Gravity.TOP or Gravity.END; topMargin = dp(70); rightMargin = dp(14) })
        keysMenu = card
        card.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(170L).setInterpolator(OvershootInterpolator(1.2f)).start()
    }

    /** "Size [ - 100% + ]" style capsule: tap -/+ for 5% steps (with haptic tick) or drag the capsule to slide smoothly. */
    private fun stepperPill(name: String, min: Int, max: Int, start: Int, onValue: (Int) -> Unit): Pair<View, (Int) -> Unit> {
        val tint = canvas.theme.acc
        var cur = start
        val box = vcol().apply { setPadding(dp(8), dp(5), dp(8), dp(6)); background = pillBg(false, tint, 14) }
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val lbl = TextView(this).apply { text = name; setTextColor(0xFFB0BEC5.toInt()); textSize = 10.5f; typeface = Typeface.DEFAULT_BOLD }
        val minus = TextView(this).apply { text = "-"; setTextColor(Color.WHITE); textSize = 17f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; background = bg(0x22FFFFFF, 0x33FFFFFF, 10f) }
        val value = TextView(this).apply { text = "$cur%"; setTextColor(Color.WHITE); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER }
        val plus = TextView(this).apply { text = "+"; setTextColor(Color.WHITE); textSize = 17f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; background = bg(0x22FFFFFF, 0x33FFFFFF, 10f) }
        val neon = NeonBar(this).apply { color = tint }
        fun frac() = (cur - min).toFloat() / (max - min).toFloat()
        fun setValue(v: Int, notify: Boolean) {
            val nv = v.coerceIn(min, max); cur = nv; value.text = "$nv%"; neon.progress = frac(); if (notify) onValue(nv)
        }
        neon.progress = frac()
        minus.setOnClickListener { setValue(cur - 5, true); onHapticTap() }
        plus.setOnClickListener { setValue(cur + 5, true); onHapticTap() }
        fx(minus, 10); fx(plus, 10)
        row.addView(lbl, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(5) })
        row.addView(minus, LinearLayout.LayoutParams(dp(24), dp(24)))
        row.addView(value, LinearLayout.LayoutParams(0, -2, 1f))
        row.addView(plus, LinearLayout.LayoutParams(dp(24), dp(24)))
        box.addView(row); box.addView(neon, LinearLayout.LayoutParams(-1, dp(4)).apply { topMargin = dp(5) })
        var downX = 0f; var startVal = 0
        val drag = View.OnTouchListener { v, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { downX = e.rawX; startVal = cur; v.parent?.requestDisallowInterceptTouchEvent(true) }
                MotionEvent.ACTION_MOVE -> setValue(startVal + ((e.rawX - downX) / dp(3).toFloat()).toInt(), true)
            }
            true
        }
        value.setOnTouchListener(drag); neon.setOnTouchListener(drag); neon.minimumHeight = dp(4)
        return Pair(box, { v: Int -> setValue(v, false) })
    }

    private fun textPill(t: String, oc: () -> Unit): TextView = TextView(this).apply {
        text = t; setTextColor(Color.WHITE); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
        setPadding(dp(12), 0, dp(12), 0); background = pillBg(false, canvas.theme.acc, 14); setOnClickListener { oc() }
        fx(this, 14)
    }

    // ---------------------------------------------------------------- modal plumbing and view helpers

    private fun showModal(bd: FrameLayout, card: FrameLayout, locked: Boolean) {
        modalLocked = locked
        bd.alpha = 0f; card.alpha = 0f; card.scaleX = .9f; card.scaleY = .9f
        bd.addView(card); root.addView(bd); modal = bd
        bd.animate().alpha(1f).setDuration(170L).start()
        card.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(240L).setInterpolator(OvershootInterpolator(1.15f)).start()
        setBackgroundBlur(true)
    }

    private fun closeModal() {
        hid?.cancelDiscovery(); unregisterBtReceiver(); btModalNearbyCol = null; btModalPairedCol = null
        settingsRefresh = null; settingsCard = null
        val m = modal ?: return
        modal = null; modalLocked = false
        setBackgroundBlur(false)
        (m.getChildAt(0))?.animate()?.alpha(0f)?.scaleX(.94f)?.scaleY(.94f)?.setDuration(150L)?.start()
        m.animate().alpha(0f).setDuration(170L).withEndAction { root.removeView(m) }.start()
    }

    /** Android 12+ frosted look: blur the gamepad canvas behind the dialog. Older versions keep the translucent card only. */
    private fun setBackgroundBlur(on: Boolean) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            canvas.setRenderEffect(if (on) RenderEffect.createBlurEffect(18f, 18f, Shader.TileMode.CLAMP) else null)
        }
    }

    /** A locked backdrop swallows outside taps: tapping outside never dismisses Settings (same as setCanceledOnTouchOutside(false)). */
    private fun backdrop(locked: Boolean) = FrameLayout(this).apply {
        setBackgroundColor(0x66000000); isClickable = true
        setOnClickListener { if (!locked) closeModal() }
    }

    private fun frostedBg(): GradientDrawable = GradientDrawable().apply {
        setColor(0xCC0D131F.toInt()); cornerRadius = dp(22).toFloat(); setStroke(dp(1), withAlpha(canvas.theme.acc, 0x99))
    }

    private fun glassRed(): Drawable = LayerDrawable(arrayOf<Drawable>(
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x55FF5252, 0x22FF3B30)).apply { cornerRadius = dp(12).toFloat(); setStroke(dp(1), 0x99FF5252.toInt()) },
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x30FFFFFF, 0x00FFFFFF)).apply { cornerRadii = floatArrayOf(dp(12).toFloat(), dp(12).toFloat(), dp(12).toFloat(), dp(12).toFloat(), 0f, 0f, 0f, 0f) }
    )).apply { setLayerInset(1, dp(2), dp(2), dp(2), 0); if (Build.VERSION.SDK_INT >= 23) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(10)) } }

    private fun glassCard(wDp: Int): FrameLayout {
        val mw = (resources.displayMetrics.widthPixels * .94f).toInt()
        return FrameLayout(this).apply {
            background = frostedBg(); setPadding(dp(14), dp(12), dp(14), dp(12)); isClickable = true
            layoutParams = FrameLayout.LayoutParams(minOf(dp(wDp), mw), -2).apply { gravity = Gravity.CENTER; topMargin = dp(10); bottomMargin = dp(10) }
        }
    }

    private fun vcol() = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
    private fun grabber() = View(this).apply { background = bg(0x55FFFFFF, 0, 4f); layoutParams = LinearLayout.LayoutParams(dp(42), dp(4)).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(8) } }
    private fun title(t: String, sp: Float) = TextView(this).apply { text = t; setTextColor(Color.WHITE); textSize = sp; typeface = Typeface.DEFAULT_BOLD; setPadding(0, dp(8), 0, dp(4)) }
    private fun label(t: String) = TextView(this).apply { text = t; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(2), dp(8), 0, dp(3)) }

    /** Springy press-scale (0.94) with a glow ripple on tap. */
    @SuppressLint("ClickableViewAccessibility")
    private fun fx(v: View, rDp: Int = 14): View {
        v.setOnTouchListener { view, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { view.animate().cancel(); view.animate().scaleX(.94f).scaleY(.94f).setDuration(70L).setInterpolator(DecelerateInterpolator()).start() }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> view.animate().scaleX(1f).scaleY(1f).setDuration(280L).setInterpolator(OvershootInterpolator(3.4f)).start()
            }
            false
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            val mask = GradientDrawable().apply { setColor(Color.WHITE); cornerRadius = dp(rDp).toFloat() }
            v.foreground = RippleDrawable(ColorStateList.valueOf(withAlpha(canvas.theme.acc, 0x77)), null, mask)
        }
        return v
    }

    private fun chip(l: String, oc: () -> Unit): TextView {
        val tv = TextView(this).apply {
            text = l; textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(12), dp(7), dp(12), dp(7)); setOnClickListener { oc() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) }
        }
        styleChip(tv, false)
        return fx(tv, 14) as TextView
    }

    private fun onAcc() = if (canvas.theme.light) 0xFFFFFFFF.toInt() else 0xFF0A0D14.toInt()

    private fun styleChip(v: TextView, sel: Boolean) {
        if (sel) { v.setTextColor(onAcc()); v.background = pillBg(true, canvas.theme.acc, 14) }
        else { v.setTextColor(0xFFE0E6F0.toInt()); v.background = pillBg(false, canvas.theme.acc, 14) }
    }

    private fun actionBtn(l: String, col: Int, oc: () -> Unit): TextView {
        val tv = TextView(this).apply {
            text = l; setTextColor(col); textSize = 12.5f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            setPadding(dp(12), dp(9), dp(12), dp(9)); background = pillBg(false, col, 14); setOnClickListener { oc() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) }
        }
        return fx(tv, 14) as TextView
    }

    /** Equal-width grid cell inside a horizontal row. */
    private fun cell(v: View): View {
        v.layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = dp(5); topMargin = dp(5) }
        if (v is TextView) v.gravity = Gravity.CENTER
        return v
    }

    private fun rowOf(vararg vs: View) = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; vs.forEach { addView(cell(it)) } }

    private fun toggle(labelFn: () -> String, isOn: () -> Boolean, flip: () -> Unit): TextView {
        val tv = chip("") {}
        fun ref() { tv.text = labelFn(); styleChip(tv, isOn()) }
        tv.setOnClickListener { flip(); ref() }
        ref()
        return tv
    }

    // ---- glossy glass and neon drawables

    private fun withAlpha(col: Int, a: Int) = Color.argb(a, Color.red(col), Color.green(col), Color.blue(col))
    private fun lighten(c: Int, f: Float) = Color.argb(Color.alpha(c), (Color.red(c) + (255 - Color.red(c)) * f).toInt(), (Color.green(c) + (255 - Color.green(c)) * f).toInt(), (Color.blue(c) + (255 - Color.blue(c)) * f).toInt())
    private fun darken(c: Int, f: Float) = Color.argb(Color.alpha(c), (Color.red(c) * (1f - f)).toInt(), (Color.green(c) * (1f - f)).toInt(), (Color.blue(c) * (1f - f)).toInt())

    /** Glossy glass pill: vertical gradient, thin rim and a top highlight. */
    private fun pillBg(sel: Boolean, tint: Int, rDp: Int): Drawable {
        val r = dp(rDp).toFloat()
        val base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, if (sel) intArrayOf(lighten(tint, .3f), tint) else intArrayOf(0x3AFFFFFF, 0x14FFFFFF)).apply {
            cornerRadius = r; setStroke(dp(1), if (sel) withAlpha(lighten(tint, .45f), 0xDD) else 0x44FFFFFF)
        }
        val gloss = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(if (sel) 0x55FFFFFF else 0x30FFFFFF, 0x00FFFFFF)).apply {
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
        }
        return LayerDrawable(arrayOf<Drawable>(base, gloss)).apply {
            setLayerInset(1, dp(2), dp(2), dp(2), 0)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(12)) }
        }
    }

    /** Self-colored theme selector: its own background, neon border (with glow ring when selected) and text color. */
    private fun themeBtnBg(t: GamepadTheme, sel: Boolean): Drawable {
        val base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(lighten(t.btnBg, .08f), t.btnBg)).apply {
            cornerRadius = dp(14).toFloat()
            setStroke(dp(if (sel) 2 else 1), if (sel) t.btnStroke else withAlpha(t.btnStroke, 0x99))
        }
        if (!sel) return base
        val glow = GradientDrawable().apply { setColor(Color.TRANSPARENT); cornerRadius = dp(16).toFloat(); setStroke(dp(4), withAlpha(t.btnStroke, 0x55)) }
        return LayerDrawable(arrayOf<Drawable>(glow, base)).apply { setLayerInset(1, dp(3), dp(3), dp(3), dp(3)) }
    }

    private fun sliderTrack(): Drawable {
        val acc = canvas.theme.acc; val h = dp(8); val gh = dp(14)
        val back = GradientDrawable().apply { setColor(0x33FFFFFF); cornerRadius = h / 2f; setStroke(dp(1), 0x44FFFFFF) }
        val glow = GradientDrawable().apply { setColor(withAlpha(acc, 0x44)); cornerRadius = gh / 2f }
        val fill = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(darken(acc, .25f), acc, lighten(acc, .35f))).apply { cornerRadius = h / 2f }
        val fillStack = LayerDrawable(arrayOf<Drawable>(glow, fill)).apply {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerHeight(0, gh); setLayerHeight(1, h); setLayerGravity(0, Gravity.CENTER_VERTICAL); setLayerGravity(1, Gravity.CENTER_VERTICAL) }
        }
        val clip = ClipDrawable(fillStack, Gravity.START, ClipDrawable.HORIZONTAL)
        val ld = LayerDrawable(arrayOf<Drawable>(back, clip))
        ld.setId(0, android.R.id.background); ld.setId(1, android.R.id.progress)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { ld.setLayerHeight(0, h); ld.setLayerGravity(0, Gravity.CENTER_VERTICAL); ld.setLayerHeight(1, gh); ld.setLayerGravity(1, Gravity.CENTER_VERTICAL) }
        return ld
    }

    private fun sliderThumb(): Drawable {
        val acc = canvas.theme.acc; val big = dp(26); val inner = dp(18)
        val halo = GradientDrawable().apply { shape = GradientDrawable.OVAL; setColor(withAlpha(acc, 0x55)); setSize(big, big) }
        val knob = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(Color.WHITE, lighten(acc, .55f))).apply { shape = GradientDrawable.OVAL; setStroke(dp(2), acc); setSize(inner, inner) }
        return LayerDrawable(arrayOf<Drawable>(halo, knob)).apply { setLayerInset(1, dp(4), dp(4), dp(4), dp(4)) }
    }

    /** PUBG / COD style slider: thick glossy track, glowing neon fill, glowing thumb and a live percentage badge. */
    private fun neonSlider(lbl: String, min: Int, max: Int, cur: Int, onChange: (Int, Boolean) -> Unit): LinearLayout {
        val acc = canvas.theme.acc
        val box = vcol().apply { setPadding(dp(2), dp(8), dp(2), 0) }
        val top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val tv = TextView(this).apply { text = lbl; setTextColor(0xFFE0E6F0.toInt()); textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD }
        val badge = TextView(this).apply {
            text = "$cur%"; setTextColor(onAcc()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            setPadding(dp(9), dp(2), dp(9), dp(2)); minWidth = dp(48); background = pillBg(true, acc, 10)
        }
        top.addView(tv, LinearLayout.LayoutParams(0, -2, 1f)); top.addView(badge, LinearLayout.LayoutParams(-2, -2))
        val sb = SeekBar(this).apply {
            this.max = max - min; progress = (cur - min).coerceIn(0, max - min)
            progressDrawable = sliderTrack(); thumb = sliderThumb(); splitTrack = false
            setPadding(dp(13), dp(6), dp(13), dp(6))
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, u: Boolean) { val v = p + min; badge.text = "$v%"; onChange(v, u) }
                override fun onStartTrackingTouch(s: SeekBar?) = Unit
                override fun onStopTrackingTouch(s: SeekBar?) = Unit
            })
        }
        box.addView(top); box.addView(sb, LinearLayout.LayoutParams(-1, dp(34)))
        return box
    }

    private fun bg(fill: Int, strk: Int, rDp: Float) = GradientDrawable().apply { setColor(fill); cornerRadius = dp(rDp.toInt()).toFloat(); if (strk != 0) setStroke(dp(1), strk) }
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}

/** ScrollView whose height is capped, so the fixed Exit footer below it never gets squeezed out. */
class MaxHeightScrollView(ctx: Context, private val maxHeightPx: Int) : ScrollView(ctx) {
    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        super.onMeasure(widthMeasureSpec, MeasureSpec.makeMeasureSpec(maxHeightPx, MeasureSpec.AT_MOST))
    }
}

/** Thin neon progress bar used under the Edit Layout stepper capsules. */
class NeonBar(ctx: Context) : View(ctx) {
    var color = Color.CYAN
    var progress = 0f
        set(v) { field = v.coerceIn(0f, 1f); invalidate() }
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    private val rf = RectF()
    override fun onDraw(c: Canvas) {
        val w = width.toFloat(); val h = height.toFloat(); val r = h / 2f
        p.color = 0x33FFFFFF; rf.set(0f, 0f, w, h); c.drawRoundRect(rf, r, r, p)
        if (progress > 0f) {
            val fw = (w * progress).coerceAtLeast(h)
            p.color = Color.argb(0x55, Color.red(color), Color.green(color), Color.blue(color)); rf.set(0f, -h * .6f, fw, h * 1.6f); c.drawRoundRect(rf, r * 2f, r * 2f, p)
            p.color = color; rf.set(0f, 0f, fw, h); c.drawRoundRect(rf, r, r, p)
        }
    }
}

/** Crisp vector toolbar icons (grid, reset, close, check) drawn with paths. */
class IconView(ctx: Context, private val kind: Int) : View(ctx) {
    var tint = Color.WHITE
    private val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
    private val path = Path()
    private val rf = RectF()
    override fun onDraw(c: Canvas) {
        val cx = width / 2f; val cy = height / 2f; val u = minOf(width, height) / 24f
        p.color = tint; p.strokeWidth = 2.1f * u
        path.reset()
        when (kind) {
            GRID -> {
                rf.set(cx - 6.5f * u, cy - 6.5f * u, cx + 6.5f * u, cy + 6.5f * u); c.drawRoundRect(rf, 2f * u, 2f * u, p)
                path.moveTo(cx, cy - 6.5f * u); path.lineTo(cx, cy + 6.5f * u); path.moveTo(cx - 6.5f * u, cy); path.lineTo(cx + 6.5f * u, cy); c.drawPath(path, p)
            }
            RESET -> {
                val r = 6.5f * u; rf.set(cx - r, cy - r, cx + r, cy + r)
                c.drawArc(rf, -40f, 290f, false, p)
                val th = Math.toRadians(250.0); val ex = cx + r * Math.cos(th).toFloat(); val ey = cy + r * Math.sin(th).toFloat()
                val tx = -Math.sin(th).toFloat(); val ty = Math.cos(th).toFloat(); val nx = Math.cos(th).toFloat(); val ny = Math.sin(th).toFloat()
                path.moveTo(ex - tx * 3.4f * u + nx * 3f * u, ey - ty * 3.4f * u + ny * 3f * u); path.lineTo(ex, ey); path.lineTo(ex - tx * 3.4f * u - nx * 3f * u, ey - ty * 3.4f * u - ny * 3f * u)
                c.drawPath(path, p)
            }
            CLOSE -> {
                path.moveTo(cx - 5.5f * u, cy - 5.5f * u); path.lineTo(cx + 5.5f * u, cy + 5.5f * u); path.moveTo(cx + 5.5f * u, cy - 5.5f * u); path.lineTo(cx - 5.5f * u, cy + 5.5f * u); c.drawPath(path, p)
            }
            else -> {
                p.strokeWidth = 2.6f * u
                path.moveTo(cx - 6f * u, cy + .5f * u); path.lineTo(cx - 1.8f * u, cy + 4.8f * u); path.lineTo(cx + 6.5f * u, cy - 5f * u); c.drawPath(path, p)
            }
        }
    }
    companion object { const val GRID = 0; const val RESET = 1; const val CLOSE = 2; const val CHECK = 3 }
}
'''

if __name__ == "__main__":
    clean_old()
    write("res/values/strings.xml", STRINGS)
    write("res/drawable/ic_launcher_background.xml", IC_BG)
    write("res/drawable/ic_launcher_foreground.xml", IC_FG)
    write("res/drawable/ic_bt_notif.xml", IC_NOTIF)
    write("res/mipmap-anydpi-v26/ic_launcher.xml", IC_ANY)
    write("res/mipmap-anydpi-v26/ic_launcher_round.xml", IC_ANY)
    write("java/com/neonpad/gamepad/BluetoothHidService.kt", BT_SERVICE_KT)
    write("java/com/neonpad/gamepad/MacroEngine.kt", MACRO_KT)
    write("java/com/neonpad/gamepad/GamepadCanvasView.kt", CANVAS_KT)
    write("java/com/neonpad/gamepad/MainActivity.kt", MAIN_KT)
    print("TV GAMEPAD update complete: 4 Kotlin files + icon resources written.")
