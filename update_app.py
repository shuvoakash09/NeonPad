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


# Borderless cutout icon: the adaptive background layer is @android:color/transparent (no black box) and the
# artwork is scaled up 1.16x around the viewport center.
ICON_SCALE = "1.16"


def build_foreground():
    out = ['<?xml version="1.0" encoding="utf-8"?>\n',
           '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n',
           '    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\n',
           '    <group android:scaleX="%s" android:scaleY="%s" android:pivotX="54" android:pivotY="54">\n' % (ICON_SCALE, ICON_SCALE)]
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
    out.append('    </group>\n')
    out.append('</vector>\n')
    return "".join(out)


STRINGS = r'''<?xml version="1.0" encoding="utf-8"?>
<resources><string name="app_name">TV GAMEPAD</string></resources>
'''

IC_FG = build_foreground()

IC_NOTIF = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M12,3v18l5.5,-5l-11,-8M12,21l5.5,-5l-11,3M12,3l5.5,5l-11,8"/>
</vector>
'''

IC_ANY = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/transparent"/>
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

    private var binder = LocalBinder()
    private var executor = Executors.newSingleThreadExecutor()
    private var svcHandler = Handler(Looper.getMainLooper())
    private var btAdapter: BluetoothAdapter? = null
    private var hidDevice: BluetoothHidDevice? = null
    private var hostDevice: BluetoothDevice? = null
    private var isAppRegistered = false
    private var connState = ConnState.DISCONNECTED
    private var stateListener: ((ConnState, String?) -> Unit)? = null
    private val prefs by lazy { getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE) }

    companion object {
        const val PREFS_NAME = "tv_gamepad_prefs_v11"
        private const val KEY_LAST_BT = "last_bt_addr"
        private const val NOTIF_ID = 7111
        private const val CH_ID = "tv_gamepad_hid"

        var HID_REPORT_DESC = byteArrayOf(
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
        var adapter = (getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter ?: return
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
        var adapter = getAdapter() ?: return emptyList()
        return try { adapter.bondedDevices?.toList() ?: emptyList() } catch (_: SecurityException) { emptyList() }
    }

    @SuppressLint("MissingPermission")
    fun startDiscovery(): Boolean {
        var adapter = getAdapter() ?: return false
        return try { if (adapter.isDiscovering) adapter.cancelDiscovery(); adapter.startDiscovery() } catch (_: SecurityException) { false }
    }

    @SuppressLint("MissingPermission")
    fun cancelDiscovery() {
        var adapter = getAdapter() ?: return
        try { if (adapter.isDiscovering) adapter.cancelDiscovery() } catch (_: SecurityException) {}
    }

    @SuppressLint("MissingPermission")
    fun connectToDevice(device: BluetoothDevice): Boolean {
        if (!hasBtPermissions()) return false
        cancelDiscovery()
        var hid = hidDevice ?: run { initBluetooth(); return false }
        if (!isAppRegistered) registerHidApp()
        return try {
            hostDevice = device; connState = ConnState.CONNECTING; notifyState()
            hid.connect(device)
        } catch (_: SecurityException) { connState = ConnState.DISCONNECTED; notifyState(); false }
    }

    /** Manual 1-tap helper used by the Bluetooth dialog only. There is NO startup auto-reconnect. */
    fun reconnectLastDevice(): Boolean {
        var addr = getLastDeviceAddress() ?: return false
        var dev = getPairedDevices().firstOrNull { it.address == addr } ?: return false
        return connectToDevice(dev)
    }

    @SuppressLint("MissingPermission")
    fun disconnectCurrent() {
        if (!hasBtPermissions()) return
        sendNeutralAll()
        var hid = hidDevice; var dev = hostDevice
        if (hid != null && dev != null) try { hid.disconnect(dev) } catch (_: SecurityException) {}
        hostDevice = null; connState = ConnState.DISCONNECTED; notifyState()
    }

    @SuppressLint("MissingPermission")
    fun sendGamepadReport(buttons: Int, hat: Int = 8, x: Int = 0, y: Int = 0, z: Int = 0) {
        if (!hasBtPermissions() || connState != ConnState.CONNECTED) return
        var hid = hidDevice ?: return; var dev = hostDevice ?: return
        var rep = byteArrayOf(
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
        var hid = hidDevice ?: return; var dev = hostDevice ?: return
        var rep = if (pressed) byteArrayOf(0x24.toByte(), 0x02.toByte()) else byteArrayOf(0x00.toByte(), 0x00.toByte())
        try { hid.sendReport(dev, 2, rep) } catch (_: SecurityException) {}
    }

    @SuppressLint("MissingPermission")
    fun sendKeyboardKey(keyCode: Int) {
        if (!hasBtPermissions() || connState != ConnState.CONNECTED) return
        var hid = hidDevice ?: return; var dev = hostDevice ?: return
        var rep = byteArrayOf(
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
            var hid = hidDevice; var dev = hostDevice
            if (hid != null && dev != null) try { hid.disconnect(dev) } catch (_: Exception) {}
            if (hid != null && isAppRegistered) try { hid.unregisterApp() } catch (_: Exception) {}
            try { if (hid != null) btAdapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE, hid) } catch (_: Exception) {}
        }
        isAppRegistered = false; hidDevice = null; hostDevice = null; connState = ConnState.DISCONNECTED; notifyState()
    }

    private fun startNotif() {
        var nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        nm.createNotificationChannel(NotificationChannel(CH_ID, "TV GAMEPAD HID", NotificationManager.IMPORTANCE_LOW))
        var n = Notification.Builder(this, CH_ID).setContentTitle("TV GAMEPAD")
            .setContentText("Bluetooth HID Active").setSmallIcon(R.drawable.ic_bt_notif).setOngoing(true).build()
        try { startForeground(NOTIF_ID, n) } catch (_: Exception) {}
    }

    @SuppressLint("MissingPermission")
    private fun registerHidApp() {
        if (!hasBtPermissions()) return
        var hid = hidDevice ?: return
        var sdp = BluetoothHidDeviceAppSdpSettings("Wireless Controller", "Composite Gamepad & Hotkeys", "TV GAMEPAD", BluetoothHidDevice.SUBCLASS2_GAMEPAD, HID_REPORT_DESC)
        try { hid.registerApp(sdp, null, null, executor, hidCallback) } catch (_: SecurityException) {}
    }

    private var profileListener = object : BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile: Int, proxy: BluetoothProfile?) {
            if (profile == BluetoothProfile.HID_DEVICE && proxy is BluetoothHidDevice) { hidDevice = proxy; registerHidApp() }
        }
        override fun onServiceDisconnected(profile: Int) {
            if (profile == BluetoothProfile.HID_DEVICE) { hidDevice = null; isAppRegistered = false; connState = ConnState.DISCONNECTED; notifyState() }
        }
    }

    private var hidCallback = object : BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            isAppRegistered = registered; if (registered && pluggedDevice != null) hostDevice = pluggedDevice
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
import android.os.SystemClock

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
    const val KEY_P = 0x13

    // Motions (facing right: L = back, R = forward). A final "+X" token means direction and button together.
    private const val QCF = "D DF R"
    private const val QCB = "D DB L"
    private const val HCF = "L DB D DF R"
    private const val HCB = "R DF D DB L"
    private const val DPM = "R D DF"
    private const val F360 = "R DF D DB L UB U UF"

    // ------------------------------------------------------------------ strictly isolated rosters (authentic arcade names)
    private var r97 = listOf("KYO", "BENIMARU", "DAIMON", "TERRY", "RYO", "ROBERT", "YURI", "LEONA", "RALF", "CLARK", "ATHENA", "KENSOU", "CHIN", "KIM", "CHANG", "CHOI", "MAI", "IORI", "CHIZURU", "SHINGO", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "OROCHI", "O. IORI", "O. LEONA", "O. YASHIRO", "O. SHERMIE", "O. CHRIS")
    private var r98 = listOf("KYO", "BENIMARU", "DAIMON", "TERRY", "RYO", "ROBERT", "TAKUMA", "YURI", "LEONA", "RALF", "CLARK", "ATHENA", "KENSOU", "CHIN", "KIM", "CHANG", "CHOI", "MAI", "IORI", "MATURE", "VICE", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "HEIDERN", "SAISYU", "LUCKY", "BRIAN", "RUGAL")
    private var r99 = listOf("K'", "MAXIMA", "WHIP", "KYO", "IORI", "BENIMARU", "SHINGO", "TERRY", "RYO", "ROBERT", "YURI", "TAKUMA", "ATHENA", "KENSOU", "BAO", "KIM", "CHOI", "CHANG", "JHUN", "LEONA", "RALF", "CLARK", "MAI", "BLUE MARY", "KASUMI", "LI XIANGFEI", "KRIZALID", "KYO-1", "KYO-2")
    private var r2001 = listOf("K'", "MAXIMA", "WHIP", "LIN", "KYO", "IORI", "BENIMARU", "DAIMON", "TERRY", "RYO", "ROBERT", "YURI", "TAKUMA", "ATHENA", "KENSOU", "BAO", "KIM", "CHOI", "CHANG", "MAY LEE", "LEONA", "RALF", "CLARK", "HEIDERN", "MAI", "BLUE MARY", "HINAKO", "LI XIANGFEI", "KULA", "ANGEL", "FOXY", "K9999", "VANESSA", "RAMON", "SETH", "IGNIZ", "ZERO")
    private var r2002 = listOf("KYO", "KUSANAGI", "BENIMARU", "DAIMON", "TERRY", "RYO", "ROBERT", "TAKUMA", "LEONA", "RALF", "CLARK", "ATHENA", "KENSOU", "CHIN", "KIM", "JHUN", "CHANG", "MAI", "YURI", "MAY LEE", "KING", "IORI", "MATURE", "VICE", "YASHIRO", "SHERMIE", "CHRIS", "BILLY", "YAMAZAKI", "BLUE MARY", "K'", "MAXIMA", "WHIP", "K9999", "ANGEL", "KULA", "RUGAL", "GOENITZ", "SHINGO", "GEESE", "O. IORI", "O. YASHIRO", "O. SHERMIE", "O. CHRIS")
    private var r2002third = (r2002 + listOf("BAO", "O. LEONA", "IGNIZ", "ZERO", "KRIZALID")).distinct()
    private var r2003 = listOf("ASH", "DUO LON", "SHEN WOO", "ADELHEID", "MUKAI", "KYO", "IORI", "TERRY", "RYO", "MAI", "K9999", "KULA", "CHIZURU")
    private var r2004 = listOf("KUSANAGI", "KYO", "IORI", "K9999", "KULA", "ANGEL", "MAI", "TERRY", "RYO", "ROBERT", "YURI", "ATHENA", "KENSOU", "BAO", "KIM", "CHOI", "CHANG", "BENIMARU", "DAIMON", "LEONA", "RALF", "CLARK", "WHIP", "VANESSA", "RAMON", "SETH", "CHRIS", "SHERMIE", "YASHIRO", "O. CHRIS", "O. SHERMIE", "O. YASHIRO", "O. IORI", "O. LEONA", "BLUE MARY", "YAMAZAKI", "BILLY", "RUGAL", "OMEGA RUGAL", "GEESE", "KRAUSER", "MR. BIG", "MAXIMA", "TAKUMA", "HINAKO", "JHUN")
    private var r2005 = (listOf("KYO", "IORI", "K9999", "KULA", "KUSANAGI", "O. IORI", "O. LEONA", "OMEGA RUGAL", "IGNIZ", "ZERO", "KRIZALID") + r2004).distinct()
    private var rXI = listOf("ASH", "OSWALD", "ELISABETH", "SHEN WOO", "DUO LON", "ADELHEID", "MUKAI", "MAGAKI", "SHINGO", "TIZOC", "B. JENET", "KYO", "IORI", "TERRY", "RYO", "K9999", "KULA", "GEESE", "MR. BIG")
    private var rROD = listOf("BILLY", "JIMMY", "LYNN", "RADEL", "ANNIE", "CASSANDRA", "ONI", "PEPE", "PUPA", "SONIA", "ELIAS", "MR. JONES", "ABUBO", "JOHANN")
    private var rSF = listOf("RYU", "KEN", "AKUMA", "CHUN-LI", "GUILE", "SAGAT", "M. BISON", "CAMMY", "ZANGIEF", "DHALSIM", "VEGA", "BLANKA")
    private var rDD = listOf("BILLY", "JIMMY", "ABOBO", "BURNOV", "MARIAN", "SHU")
    private var rS3 = listOf("KAGETORA", "FALCON", "KONGOH", "RED", "BYAKKI", "OKUNI")
    private var rTK = listOf("HEIHACHI", "PAUL", "LAW", "KING", "HWOARANG", "NINA", "EDDY", "BRYAN")

    // Power buttons (ABC) are on by default only on the power-up games.
    var games = listOf(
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
    private var projectile = t("$QCF $QCF+A", "$QCF $QCF+AC", "$QCB $QCB+BD")
    private var fireHcf = t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCF $QCF+BD")
    private var crossHcb = t("$QCF $HCB+A", "$QCF $HCB+AC", "$QCB $QCB+BD")
    private var backQcb = t("$QCB $QCB+A", "$QCB $QCB+AC", "$QCF $QCF+BD")
    private var grappler = t("$HCB $HCB+A", "$HCB $HCB+AC", "$F360+BD")
    private var kickQcf = t("$QCF $QCF+B", "$QCF $QCF+BD", "$QCB $QCB+AC")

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
        "IORI" to crossHcb, "BENIMARU" to projectile, "DAIMON" to grappler, "TERRY" to fireHcf,
        "RYO" to crossHcb, "ROBERT" to t("$QCF $HCB+B", "$QCF $HCB+BD", "$QCB $QCB+BD"), "TAKUMA" to projectile, "YURI" to kickQcf,
        "LEONA" to t("$QCB $QCB+B", "$QCB $QCB+BD", "$QCF $QCF+BD"), "RALF" to projectile, "CLARK" to grappler,
        "ATHENA" to projectile, "KENSOU" to projectile, "BAO" to projectile, "CHIN" to backQcb, "KIM" to kickQcf,
        "JHUN" to kickQcf, "CHANG" to grappler, "CHOI" to backQcb, "MAI" to t("$QCB $QCB+B", "$QCB $QCB+BD", "$QCF $QCF+BD"),
        "KING" to kickQcf, "MATURE" to backQcb, "VICE" to backQcb, "YASHIRO" to projectile, "SHERMIE" to kickQcf,
        "CHRIS" to projectile, "BILLY" to projectile, "YAMAZAKI" to projectile, "BLUE MARY" to kickQcf,
        "O. YASHIRO" to projectile, "O. SHERMIE" to kickQcf, "O. CHRIS" to projectile, "O. LEONA" to backQcb,
        "OROCHI" to t("$QCF $QCF+A", "$QCB $QCF+AC", "$QCF $QCB+BD"), "K'" to fireHcf, "MAXIMA" to backQcb, "WHIP" to kickQcf,
        "SHINGO" to projectile, "GEESE" to t("$QCB $HCF+A", "$QCB $HCF+AC", "$QCF $QCF+BD"), "HEIDERN" to projectile,
        "SAISYU" to fireHcf, "LUCKY" to projectile, "BRIAN" to grappler, "CHIZURU" to backQcb, "KASUMI" to projectile,
        "LI XIANGFEI" to kickQcf, "KRIZALID" to projectile, "LIN" to backQcb, "SETH" to kickQcf, "VANESSA" to kickQcf,
        "RAMON" to grappler, "HINAKO" to grappler, "IGNIZ" to projectile, "ZERO" to projectile, "KRAUSER" to fireHcf,
        "MR. BIG" to projectile, "ASH" to projectile, "DUO LON" to projectile, "SHEN WOO" to projectile,
        "ADELHEID" to kickQcf, "MUKAI" to projectile, "MAGAKI" to projectile, "OSWALD" to projectile,
        "ELISABETH" to kickQcf, "TIZOC" to grappler, "B. JENET" to kickQcf
    )

    // Street Fighter: A/B = weak punch/kick, C = strong punch. "TOKEN*N" holds a token for N steps (charge moves).
    private var sfMoves = mapOf(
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
    private var tekkenMoves = mapOf(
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
        var spec = getGame(gameId) ?: return listOf("", "", "")
        var mv = when (gameId) {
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
 * Hold-to-fire macro engine, frame-synced.
 * Every step is ONE combined HID report (hat + multi-button bitmask such as AC / BD / ABC / ABCD together).
 * Steps run on absolute uptime deadlines (no drift) at stepMs per step: 30 ms Normal / 45 ms Safe.
 * The final (power) input is held for FINAL_HOLD_MS (90 ms), then the engine sends neutral (0, 8, 0, 0) and cancels
 * itself even while the finger is still down. release() (finger lifted) does the same immediately.
 */
class MacroEngine(private val onFrame: (Int, Int, Int, Int) -> Unit, private val onState: (Boolean) -> Unit) {
    private var macroHandler = Handler(Looper.getMainLooper())
    private var tasks = mutableListOf<Runnable>()
    private var token = Any()
    var stepMs = 30L
    var isRunning = false; private set

    fun hold(seq: String, flip: Boolean) = start(seq, flip)

    /** One-shot preview used by the custom macro Test button (same timing and the same auto-cancel). */
    fun play(seq: String, flip: Boolean) = start(seq, flip)

    private fun start(seq: String, flip: Boolean) {
        var steps = compile(seq, flip)
        if (steps.isEmpty()) return
        release()
        isRunning = true; onState(true)
        var t0 = SystemClock.uptimeMillis()
        for ((i, s) in steps.withIndex()) {
            if (i == 0) onFrame(s.first, s.second, 0, 0)
            else {
                var r = Runnable { if (isRunning) onFrame(s.first, s.second, 0, 0) }
                tasks.add(r); macroHandler.postAtTime(r, token, t0 + i * stepMs)
            }
        }
        // Hold the final power input for FINAL_HOLD_MS, then auto-neutral + cancel (finger may still be down).
        var end = Runnable { release() }
        tasks.add(end); macroHandler.postAtTime(end, token, t0 + (steps.size - 1) * stepMs + FINAL_HOLD_MS)
    }

    fun release() {
        cancelTasks()
        if (isRunning) { isRunning = false; onFrame(0, 8, 0, 0); onState(false) }
    }

    fun stop() = release()

    private fun cancelTasks() { macroHandler.removeCallbacksAndMessages(token); tasks.clear() }

    companion object { const val FINAL_HOLD_MS = 90L }

    private fun compile(seq: String, flip: Boolean): List<Pair<Int, Int>> {
        var raw = seq.trim().uppercase().replace(",", " ").split(Regex("\\s+")).filter { it.isNotEmpty() }
        var out = mutableListOf<Pair<Int, Int>>()
        for (i in raw.indices) {
            var tk = raw[i]
            var base = tk.substringBefore('*')
            var cnt = if (tk.contains('*')) (tk.substringAfter('*').toIntOrNull() ?: 1).coerceIn(1, 80) else 1
            if (base == "WAIT" || base == "N") { repeat(cnt) { out.add(Pair(0, 8)) }; continue }
            var hat = 8; var btn = 0
            for ((pi, p) in base.split("+").withIndex()) {
                // After a "+", a bare D is the D button (e.g. R+D); a lone "D!" is also the D button.
                var h = if (pi > 0 && p == "D") -1 else parseHat(p, flip)
                if (h != -1) hat = h else btn = btn or parseBtns(p)
            }
            for (r in 0 until cnt) {
                out.add(Pair(btn, hat))
                var isLast = i == raw.lastIndex && r == cnt - 1
                // A release frame is only needed between two button presses; never after the final state.
                if (btn != 0 && hat == 8 && !isLast) out.add(Pair(0, 8))
            }
        }
        return out
    }

    private fun parseHat(tk: String, flip: Boolean): Int {
        var t = if (!flip) tk else when (tk) {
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
    ),
    // PS5 Chroma Pearl: warm pearl-cream background, charcoal keys, rose-gold neon glow
    PEARL(
        "PS5 Chroma Pearl", 0xFFF5EFEA.toInt(), 0xFFE6DCD3.toInt(), 0xFFD97757.toInt(), 0x55D97757, 0xFF1C1E24.toInt(), 0xCCD97757.toInt(), 0xFFFFEFE6.toInt(),
        0xFF3B3F4B.toInt(), 0xFFFFEFE6.toInt(), 0xFFF2B8A0.toInt(), true,
        0xFF1C1E24.toInt(), 0xFFD97757.toInt(), 0xFFFFD9C8.toInt(), 0x44D97757, 0x33FFFFFF
    ),
    // PS5 Galactic Lavender: frosted lavender-white background, deep indigo keys, soft violet neon glow
    LAVENDER(
        "PS5 Galactic Lavender", 0xFFEAE6F5.toInt(), 0xFFD5CEEB.toInt(), 0xFF7B2CBF.toInt(), 0x557B2CBF, 0xFF1B172B.toInt(), 0xCC7B2CBF.toInt(), 0xFFF1EAFF.toInt(),
        0xFF3A3262.toInt(), 0xFFF1EAFF.toInt(), 0xFFC9A7F5.toInt(), true,
        0xFF1B172B.toInt(), 0xFF7B2CBF.toInt(), 0xFFDCC8FF.toInt(), 0x447B2CBF, 0x33FFFFFF
    ),
    // PS5 Mint Frost: ice-mint white background, dark slate keys, emerald-teal neon glow
    MINT(
        "PS5 Mint Frost", 0xFFE3F2EE.toInt(), 0xFFCBE4DD.toInt(), 0xFF009688.toInt(), 0x55009688, 0xFF132421.toInt(), 0xCC009688.toInt(), 0xFFE6FFF9.toInt(),
        0xFF2B4C45.toInt(), 0xFFE6FFF9.toInt(), 0xFF7FE3D4.toInt(), true,
        0xFF132421.toInt(), 0xFF009688.toInt(), 0xFFB9F5EA.toInt(), 0x44009688, 0x33FFFFFF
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
    var macroHandler = Handler(Looper.getMainLooper())

    // Arcade and Standard keep completely separate saved layouts (ly_arc_* / ly_std_*): switching mode reloads that mode's own set.
    var mode = ControllerMode.ARCADE
        set(v) { field = v; clearAllStuckPointers(); loadLayout(); invalidate() }
    var standardLeftType = StandardLeftType.DPAD
        set(v) { field = v; stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8; invalidate() }
    var theme = GamepadTheme.PRISM
        set(v) { field = v; rebuildThemePaints(); invalidate(); postInvalidateOnAnimation() }
    var btState = BluetoothHidService.ConnState.DISCONNECTED
        set(v) { field = v; invalidate() }
    var facingLeft = false
        set(v) { field = v; invalidate() }
    var selectedEdition = ""
        set(v) { field = v; invalidate() }
    var activeFighterCode = ""
        set(v) { field = v; invalidate() }
    var superLabels: List<String?> = listOf(null, null, null)
        set(v) { field = v; invalidate() }
    var showAbcButton = false
        set(v) { field = v; invalidate() }
    var showAbcd = false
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

    /** Turbo target chosen in Settings: 0 = OFF, 1 = A, 2 = B, 3 = C, 4 = D. There is no on-screen Turbo button. */
    var turboMode = 0
        set(v) {
            field = v.coerceIn(0, 4)
            macroHandler.removeCallbacks(turboTick); turboRunning = false; turboPhase = true
            emit(); kickTurbo(); invalidate()
        }
    var deadzonePct = 15
    var sensitivityPct = 100

    /** Stick Mode: Fixed (stick sits at its place) or Dynamic (stick appears under the finger, bottom-left zone only). */
    var dynamicStick = false
        set(v) { field = v; if (stickPid != -1) { stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; emit() }; dynActive = false; invalidate() }
    var macroLocked = false
        set(v) { field = v; if (v) { stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8 }; invalidate() }
    var editMode = false
        set(v) {
            field = v
            cancelSetHold()
            if (v) {
                btnPtrs.clear(); stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8
                snap = snapshot(); undoStack.clear()
                if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
                selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }
            }
            invalidate()
        }
    var gridEnabled = false
        set(v) { field = v; invalidate() }

    private var sL = 0f; private var sT = 0f; private var sR = 0f; private var sB = 0f
    private var prefs = context.getSharedPreferences(BluetoothHidService.PREFS_NAME, Context.MODE_PRIVATE)
    private var controls = linkedMapOf<String, ControlConfig>()
    private var snap: Map<String, ControlConfig> = emptyMap()
    private var undoStack = ArrayList<Map<String, ControlConfig>>()
    private var dragStartSnap: Map<String, ControlConfig>? = null
    private var dragMoved = false
    private var selId: String? = null
    private var btnPtrs = mutableMapOf<Int, String>()
    private var stickPid = -1; private var sx = 0f; private var sy = 0f; private var lastSector = 8
    private var dynActive = false; private var dynCx = 0f; private var dynCy = 0f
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
    private var setHoldStart = 0L
    private var pressScale = HashMap<String, Float>()
    private var pressVel = HashMap<String, Float>()
    private var dirRecheck = Runnable { emit() }
    private var setHoldRun = Runnable {
        if (btnPtrs.containsValue("SET")) {
            btnPtrs.values.removeAll { it == "SET" }
            setHoldStart = 0L
            listener?.onHapticTap(); listener?.onOpenSettingsModal(); invalidate()
        }
    }
    private var turboTick = object : Runnable {
        override fun run() {
            if (turboHeld()) {
                turboPhase = !turboPhase; emit()
                macroHandler.postDelayed(this, TURBO_HALF_MS)
            } else { turboRunning = false; turboPhase = true; emit() }
        }
    }
    private var ticker = object : Runnable {
        override fun run() {
            if (btState != BluetoothHidService.ConnState.DISCONNECTED) { pulse = (pulse + 0.05f) % 1f; invalidate() }
            macroHandler.postDelayed(this, 45L)
        }
    }

    private var pFill = Paint(Paint.ANTI_ALIAS_FLAG)
    private var pStrk = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private var pTxt = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; typeface = Typeface.DEFAULT_BOLD }
    private var pDash = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; pathEffect = DashPathEffect(floatArrayOf(12f, 10f), 0f) }
    private var path = Path(); private var rf = RectF()
    private var kp = Path()

    init { isFocusable = true; keepScreenOn = true; loadLayout(); macroHandler.post(ticker) }
    override fun onDetachedFromWindow() {
        macroHandler.removeCallbacks(ticker); macroHandler.removeCallbacks(dirRecheck); macroHandler.removeCallbacks(turboTick); macroHandler.removeCallbacks(setHoldRun)
        super.onDetachedFromWindow()
    }

    fun setSafeInsets(l: Int, t: Int, r: Int, b: Int) {
        sL = l.toFloat(); sT = t.toFloat(); sR = r.toFloat(); sB = b.toFloat()
        if (!editMode) loadLayout()
        invalidate()
    }

    // ---------------------------------------------------------------- Edit Layout API (undo, selection, size, opacity, hide)

    fun getSelectedControl() = selId?.let { controls[it] }
    fun updateSelectedScale(sc: Float) { selId?.let { controls[it]?.let { c -> c.scale = sc.coerceIn(.5f, 1.8f); invalidate() } } }
    fun updateSelectedAlpha(al: Float) { selId?.let { controls[it]?.let { c -> c.alpha = al.coerceIn(.2f, 1f); invalidate() } } }
    fun toggleSelectedVisibility(): Boolean { var c = selId?.let { controls[it] } ?: return true; pushUndo(); c.visible = !c.visible; invalidate(); return c.visible }
    fun cancelEditChanges() { controls.clear(); snap.forEach { (k, v) -> controls[k] = v.copy() }; editMode = false }

    private fun snapshot(): Map<String, ControlConfig> = controls.mapValues { it.value.copy() }

    /** Records the current layout so the next change can be undone (a no-op when nothing changed since the last record). */
    fun pushUndo() { pushUndoSnap(snapshot()) }

    private fun pushUndoSnap(s: Map<String, ControlConfig>) {
        if (undoStack.isNotEmpty() && undoStack[undoStack.size - 1] == s) return
        undoStack.add(s)
        if (undoStack.size > 60) undoStack.removeAt(0)
    }

    fun canUndo() = undoStack.isNotEmpty()

    fun undoLastChange(): Boolean {
        if (undoStack.isEmpty()) return false
        var s = undoStack.removeAt(undoStack.size - 1)
        controls.clear(); s.forEach { (k, v) -> controls[k] = v.copy() }
        if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
        selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }
        invalidate(); return true
    }

    /** Resets this mode's layout to its defaults in memory (OK saves it, Cancel drops it, Undo reverts it). */
    fun resetCurrentLayoutDefaults() {
        pushUndo()
        controls.clear(); defaults(mode).forEach { (id, d) -> controls[id] = d.copy() }
        if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
        selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }
        invalidate()
    }

    fun saveEditChanges() {
        var px = prefix(); var ed = prefs.edit()
        controls.forEach { (id, c) -> ed.putFloat("$px${id}_cx", c.cx).putFloat("$px${id}_cy", c.cy).putFloat("$px${id}_sc", c.scale).putFloat("$px${id}_al", c.alpha).putBoolean("$px${id}_vis", c.visible) }
        ed.putInt("ly_ver", 2)
        ed.apply(); editMode = false
    }

    private fun prefix() = if (mode == ControllerMode.ARCADE) "ly_arc_" else "ly_std_"
    private fun loadLayout() {
        if (prefs.getInt("ly_ver", 0) < 2) {
            // One-time migration: the 1P/2P flip default moved left (cx = 0.54), so drop its old saved spot.
            prefs.edit().remove("ly_arc_FLIP_cx").remove("ly_arc_FLIP_cy").putInt("ly_ver", 2).apply()
        }
        controls.clear(); var px = prefix()
        defaults(mode).forEach { (id, d) ->
            controls[id] = ControlConfig(id, prefs.getFloat("$px${id}_cx", d.cx), prefs.getFloat("$px${id}_cy", d.cy),
                prefs.getFloat("$px${id}_sc", d.scale), prefs.getFloat("$px${id}_al", d.alpha), prefs.getBoolean("$px${id}_vis", d.visible), d.rDp, d.isStick, d.isPill)
        }
        if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
    }

    private fun topY(): Float { var h = height.toFloat(); return if (h > 0f) ((sT + dp(14f) + dp(20f)) / h).coerceIn(.05f, .2f) else .10f }
    private fun leftX(): Float { var w = width.toFloat(); return if (w > 0f) ((sL + dp(16f) + dp(21f)) / w).coerceIn(.03f, .3f) else .05f }
    private fun rightX(): Float { var w = width.toFloat(); return if (w > 0f) (1f - (sR + dp(16f) + dp(21f)) / w).coerceIn(.7f, .97f) else .955f }
    private fun teamX(): Float { var w = width.toFloat(); return if (w > 0f) rightX() - (dp(21f) + dp(10f) + teamHalfW()) / w else .80f }

    private fun defaults(m: ControllerMode): Map<String, ControlConfig> {
        var ty = topY()
        var bt = ControlConfig("BT", leftX(), ty, 1f, .96f, true, 21f)
        var st = ControlConfig("SET", rightX(), ty, 1f, .96f, true, 21f)
        return if (m == ControllerMode.ARCADE) linkedMapOf(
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
            "ABCD" to ControlConfig("ABCD", .585f, .72f, 1f, .92f, true, 22f),
            "AC" to ControlConfig("AC", .60f, .40f, 1f, .92f, true, 22f),
            "BD" to ControlConfig("BD", .73f, .34f, 1f, .92f, true, 22f),
            "SP1" to ControlConfig("SP1", .58f, .30f, 1f, .94f, true, 24f, false, true),
            "SP2" to ControlConfig("SP2", .72f, .27f, 1f, .94f, true, 24f, false, true),
            "SP3" to ControlConfig("SP3", .86f, .24f, 1f, .94f, true, 24f, false, true),
            "FLIP" to ControlConfig("FLIP", .54f, ty, 1f, .94f, true, 26f, false, true),
            "TEAM" to ControlConfig("TEAM", teamX(), ty, 1f, .96f, true, 20f, false, true),
            "BT" to bt,
            "SET" to st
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
            "R2" to ControlConfig("R2", .74f, .25f, 1f, .92f, true, 25f, false, true),
            "BT" to bt,
            "SET" to st
        )
    }

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh); rebuildThemePaints()
        if (!editMode) loadLayout()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && w > 0 && h > 0) {
            var e = dp(52f).roundToInt()
            systemGestureExclusionRects = listOf(Rect(0, 0, e, h), Rect(w - e, 0, w, h))
        }
    }

    // ---------------------------------------------------------------- geometry helpers (round vs pill vs wide team pill)

    private fun teamHalfW(): Float {
        pTxt.textSize = dp(13f)
        var t = if (activeFighterCode.isEmpty()) "TEAM" else activeFighterCode
        return (pTxt.measureText(t) + dp(44f)).coerceIn(dp(78f), dp(176f)) / 2f
    }
    private fun halfW(c: ControlConfig): Float {
        var r = dp(c.rDp) * c.scale
        return if (c.id == "TEAM") teamHalfW() * c.scale else if (c.isPill) r * 1.45f else r
    }
    private fun halfH(c: ControlConfig): Float {
        var r = dp(c.rDp) * c.scale
        return if (c.id == "TEAM") r else if (c.isPill) r * .72f else r
    }

    /** The Settings and Bluetooth buttons stay as a faint ghost when "hidden" so they can never be lost. */
    private fun isGhost(c: ControlConfig) = c.id == "SET" || c.id == "BT"

    override fun onDraw(canvas: Canvas) {
        var w = width.toFloat(); var h = height.toFloat(); if (w <= 0f || h <= 0f) return
        springActive = false
        drawBg(canvas, w, h)
        if (editMode && gridEnabled) drawGrid(canvas, w, h)
        for (c in controls.values) {
            if (!isActiveCtrl(c) || (!c.visible && !editMode && !isGhost(c))) continue
            drawCtrl(canvas, c, w, h)
        }
        if (springActive) postInvalidateOnAnimation()
    }

    private fun isActiveCtrl(c: ControlConfig): Boolean {
        if (c.id == "FF") return showFastForward
        if (c.id == "TEAM") return mode == ControllerMode.ARCADE && (editMode || (selectedEdition.isNotEmpty() && activeFighterCode.isNotEmpty()))
        if (mode == ControllerMode.STANDARD && (c.id == "L3" || c.id == "R3")) return showL3R3
        if (mode != ControllerMode.ARCADE) return true
        return when (c.id) {
            "ABC" -> showAbcButton
            "ABCD" -> showAbcd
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
        bgShader = null; glowShaderA = null; glowShaderB = null; bgW = 0f; bgH = 0f
        pFill.shader = null; pStrk.shader = null; pTxt.shader = null
        pFill.color = Color.TRANSPARENT; pStrk.color = Color.TRANSPARENT; pTxt.color = Color.TRANSPARENT
        var w = width.toFloat(); var h = height.toFloat()
        if (w <= 0f || h <= 0f) return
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
        pFill.color = alp(theme.acc, 20); var step = dp(24f); var y = step * .5f
        while (y < h) { var x = step * .5f; while (x < w) { c.drawCircle(x, y, dp(.9f), pFill); x += step }; y += step }
    }

    private fun drawGrid(c: Canvas, w: Float, h: Float) {
        pStrk.color = if (theme.light) 0x26000000 else 0x26FFFFFF; pStrk.strokeWidth = dp(1f)
        for (i in 1 until 20) c.drawLine(w * i / 20f, 0f, w * i / 20f, h, pStrk)
        for (j in 1 until 12) c.drawLine(0f, h * j / 12f, w, h * j / 12f, pStrk)
        pStrk.color = if (theme.light) 0x66005AA8 else 0x447AD7FF; c.drawLine(w * .5f, 0f, w * .5f, h, pStrk); c.drawLine(0f, h * .5f, w, h * .5f, pStrk)
    }

    private fun useDpadNow() = mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.DPAD

    private fun drawCtrl(c: Canvas, cfg: ControlConfig, w: Float, h: Float) {
        var cx = cfg.cx * w; var cy = cfg.cy * h
        if (cfg.isStick && dynActive && !editMode) { cx = dynCx; cy = dynCy }
        var r = dp(cfg.rDp) * cfg.scale
        var pr = !editMode && (btnPtrs.containsValue(cfg.id) || (cfg.id == "FF" && fastForwardOn))
        var ghost = !cfg.visible && isGhost(cfg) && !editMode
        var a = (255 * (if (!cfg.visible) (if (ghost) .16f else .25f) else cfg.alpha) * (if (oledDim) OLED_K else 1f)).roundToInt()
        var ps = stepSpring(cfg.id, if (pr && cfg.id != "FF") PRESS_SCALE else 1f)
        c.save(); c.translate(cx, cy); if (ps != 1f) c.scale(ps, ps)
        when {
            cfg.isStick && useDpadNow() -> drawCrossDpad(c, r, a)
            cfg.isStick -> drawStick(c, r, a)
            cfg.id == "COIN" -> drawSystemMetal(c, r, a, pr, 0)
            cfg.id == "START" -> drawSystemMetal(c, r, a, pr, 1)
            cfg.id == "BACK" -> drawSystemMetal(c, r, a, pr, 2)
            cfg.id == "FF" -> drawSystemMetal(c, r, a, fastForwardOn, 3)
            cfg.id == "BT" -> drawBtPod(c, r, a, pr)
            cfg.id == "SET" -> drawSetPod(c, r, a, pr)
            cfg.id == "TEAM" -> drawTeamPod(c, cfg, r, a, pr)
            cfg.isPill -> drawKeyPill(c, cfg, r, a, pr)
            else -> drawKeyRound(c, cfg, r, a, pr)
        }
        c.restore()
        if (editMode) {
            if (!cfg.visible) { pDash.color = if (theme.light) 0x88000000.toInt() else 0x66FFFFFF; pDash.strokeWidth = dp(1.5f); c.drawCircle(cx, cy, max(halfW(cfg), halfH(cfg)) + dp(4f), pDash) }
            if (cfg.id == selId) drawSelFrame(c, cx, cy, halfW(cfg), halfH(cfg))
        }
    }

    // ---------------------------------------------------------------- 3D tactile keycap engine

    private fun lum(col: Int) = (0.299f * Color.red(col) + 0.587f * Color.green(col) + 0.114f * Color.blue(col)) / 255f
    private fun fillLight() = lum(theme.fill) > .55f

    private fun roundPath(out: Path, r: Float) { out.reset(); out.addCircle(0f, 0f, r, Path.Direction.CW) }
    private fun pillPath(out: Path, hw: Float, hh: Float) { out.reset(); rf.set(-hw, -hh, hw, hh); out.addRoundRect(rf, hh, hh, Path.Direction.CW) }

    private fun crossPath(out: Path, arm: Float, th: Float, rad: Float) {
        out.reset(); out.moveTo(-th, -arm + rad); out.quadTo(-th, -arm, -th + rad, -arm)
        out.lineTo(th - rad, -arm); out.quadTo(th, -arm, th, -arm + rad); out.lineTo(th, -th)
        out.lineTo(arm - rad, -th); out.quadTo(arm, -th, arm, -th + rad)
        out.lineTo(arm, th - rad); out.quadTo(arm, th, arm - rad, th); out.lineTo(th, th)
        out.lineTo(th, arm - rad); out.quadTo(th, arm, th - rad, arm)
        out.lineTo(-th + rad, arm); out.quadTo(-th, arm, -th, arm - rad); out.lineTo(-th, th)
        out.lineTo(-arm + rad, th); out.quadTo(-arm, th, -arm, th - rad)
        out.lineTo(-arm, -th + rad); out.quadTo(-arm, -th, -arm + rad, -th); out.lineTo(-th, -th); out.close()
    }

    /**
     * Realistic keycap: soft outer drop shadow, domed body (top light -> bottom shade), glass specular, metallic bevel rim
     * (bright top-left / dark bottom-right) and a neon accent hairline. Pressed = shadow collapses, bevel flips, inner top
     * shadow and an inner accent glow appear (the 0.92 press-down scale comes from the spring in drawCtrl).
     */
    private fun drawKeycap(c: Canvas, shape: Path, hw: Float, hh: Float, a: Int, pr: Boolean, topCol: Int, botCol: Int, edge: Int, glow: Int) {
        var big = max(hw, hh); var lite = fillLight()
        pFill.shader = null
        var dy = if (pr) dp(1.2f) else dp(4f)
        for (i in 3 downTo 1) {
            c.save(); c.translate(0f, dy + dp(.9f * i))
            pFill.color = alp(Color.argb(if (pr) 30 else 46, 0, 0, 0), a); c.drawPath(shape, pFill); c.restore()
        }
        if (pr) { pStrk.shader = null; pStrk.color = dm(glow); pStrk.strokeWidth = dp(9f); c.drawPath(shape, pStrk) }
        c.save(); c.clipPath(shape)
        pFill.shader = LinearGradient(0f, -hh, 0f, hh, alp(topCol, a), alp(botCol, a), Shader.TileMode.CLAMP)
        c.drawRect(-hw - 2f, -hh - 2f, hw + 2f, hh + 2f, pFill)
        pFill.shader = RadialGradient(-hw * .28f, -hh * .55f, big * 1.15f, alp(if (lite) 0xAAFFFFFF.toInt() else 0x48FFFFFF, a), 0x00FFFFFF, Shader.TileMode.CLAMP)
        c.drawRect(-hw - 2f, -hh - 2f, hw + 2f, hh + 2f, pFill)
        if (pr) {
            pFill.shader = RadialGradient(0f, 0f, big * 1.05f, alp(ca(theme.acc, 0x77), a), ca(theme.acc, 0), Shader.TileMode.CLAMP)
            c.drawRect(-hw - 2f, -hh - 2f, hw + 2f, hh + 2f, pFill)
            pFill.shader = LinearGradient(0f, -hh, 0f, hh * .25f, alp(0x77000000, a), 0x00000000, Shader.TileMode.CLAMP)
            c.drawRect(-hw - 2f, -hh - 2f, hw + 2f, hh + 2f, pFill)
        } else {
            pFill.shader = LinearGradient(0f, hh * .2f, 0f, hh, 0x00000000, alp(0x55000000, a), Shader.TileMode.CLAMP)
            c.drawRect(-hw - 2f, -hh - 2f, hw + 2f, hh + 2f, pFill)
            pFill.shader = null
            pFill.color = alp(if (lite) 0x99FFFFFF.toInt() else 0x2CFFFFFF, a)
            rf.set(-hw * .62f, -hh * .92f, hw * .62f, -hh * .16f); c.drawOval(rf, pFill)
        }
        pFill.shader = null
        c.restore()
        pStrk.shader = if (pr) LinearGradient(-hw, -hh, hw, hh, alp(0xAA000000.toInt(), a), alp(0xCCFFFFFF.toInt(), a), Shader.TileMode.CLAMP)
        else LinearGradient(-hw, -hh, hw, hh, alp(0xDDFFFFFF.toInt(), a), alp(0x99000000.toInt(), a), Shader.TileMode.CLAMP)
        pStrk.strokeWidth = dp(2.6f); c.drawPath(shape, pStrk); pStrk.shader = null
        c.save(); c.scale(max(.1f, (hw - dp(3.2f)) / hw), max(.1f, (hh - dp(3.2f)) / hh))
        pStrk.color = alp(edge, a); pStrk.strokeWidth = dp(if (pr) 2.4f else 1.5f); c.drawPath(shape, pStrk); c.restore()
    }

    private fun drawStick(c: Canvas, r: Float, a: Int) {
        pFill.color = alp(0xAA04060B.toInt(), a); c.drawCircle(0f, dp(3f), r + dp(3f), pFill)
        roundPath(kp, r)
        pFill.shader = RadialGradient(0f, 0f, r, alp(0xFF0A0E17.toInt(), a), alp(0xFF1A2232.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill)
        c.save(); c.clipPath(kp)
        pFill.shader = LinearGradient(0f, -r, 0f, 0f, alp(0x99000000.toInt(), a), 0x00000000, Shader.TileMode.CLAMP)
        c.drawRect(-r, -r, r, 0f, pFill); pFill.shader = null
        c.restore()
        pStrk.shader = LinearGradient(-r, -r, r, r, alp(0x66000000, a), alp(0xBBFFFFFF.toInt(), a), Shader.TileMode.CLAMP)
        pStrk.strokeWidth = dp(3f); c.drawCircle(0f, 0f, r, pStrk); pStrk.shader = null
        pStrk.color = alp(if (macroLocked) 0xFFFFB300.toInt() else theme.acc, a); pStrk.strokeWidth = dp(2f); c.drawCircle(0f, 0f, r - dp(3f), pStrk)
        pStrk.color = alp(0x38FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, r * .62f, pStrk)
        var kx = sx * r * .52f; var ky = sy * r * .52f; var kr = r * .42f
        c.save(); c.translate(kx, ky)
        roundPath(kp, kr)
        drawKeycap(c, kp, kr, kr, a, stickPid != -1, 0xFF4A5875.toInt(), 0xFF0E131E.toInt(), theme.acc, theme.accSoft)
        c.restore()
    }

    private fun drawCrossDpad(c: Canvas, r: Float, a: Int) {
        var arm = r * .92f; var th = r * .32f; var rad = dp(8f)
        crossPath(kp, arm, th, rad)
        var held = stickPid != -1
        drawKeycap(c, kp, arm, arm, a, held, 0xFF39445C.toInt(), 0xFF0C111B.toInt(), theme.stroke, theme.accSoft)
        var h = if (stickPid != -1) hatFromStick() else 8
        var upLit = h == 0 || h == 1 || h == 7
        var rtLit = h == 1 || h == 2 || h == 3
        var dnLit = h == 3 || h == 4 || h == 5
        var ltLit = h == 5 || h == 6 || h == 7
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
        roundPath(kp, r)
        drawKeycap(c, kp, r, r, a, pr, 0xFF5A6478.toInt(), 0xFF161B26.toInt(), if (pr) theme.acc else 0xFFD0D8E8.toInt(), theme.accSoft)
        c.save(); if (pr) c.translate(0f, dp(1f))
        var fg = alp(if (pr) theme.acc else 0xFFF2F7FF.toInt(), a)
        when (kind) {
            0 -> { pTxt.color = fg; pTxt.textSize = r * .40f; c.drawText("COIN", 0f, pTxt.textSize * .36f, pTxt) }
            1 -> {
                var t = r * .36f; path.reset(); path.moveTo(-t * .42f, -t * .72f); path.lineTo(t * .85f, 0f); path.lineTo(-t * .42f, t * .72f); path.close()
                pFill.color = fg; c.drawPath(path, pFill)
            }
            2 -> {
                var s = r * .34f; pStrk.color = fg; pStrk.strokeWidth = dp(2.2f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
                path.reset(); path.moveTo(s, 0f); path.lineTo(-s, 0f); path.moveTo(-s * .22f, -s * .65f); path.lineTo(-s, 0f); path.lineTo(-s * .22f, s * .65f)
                c.drawPath(path, pStrk)
            }
            else -> {
                var t = r * .28f; pFill.color = fg
                path.reset(); path.moveTo(-t * 1.15f, -t * .75f); path.lineTo(-t * .05f, 0f); path.lineTo(-t * 1.15f, t * .75f); path.close()
                path.moveTo(t * .05f, -t * .75f); path.lineTo(t * 1.15f, 0f); path.lineTo(t * .05f, t * .75f); path.close()
                c.drawPath(path, pFill)
            }
        }
        c.restore()
    }

    private fun drawKeyRound(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        roundPath(kp, r)
        drawKeycap(c, kp, r, r, a, pr, theme.inner, theme.fill, if (pr) theme.acc else theme.stroke, theme.accSoft)
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (cfg.id.length >= 3) r * .48f else r * .6f
        c.drawText(cfg.id, 0f, pTxt.textSize * .36f + (if (pr) dp(1f) else 0f), pTxt)
    }

    private fun drawKeyPill(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        var hw = r * 1.45f; var hh = r * .72f
        pillPath(kp, hw, hh)
        var edge = if (pr) theme.acc else if (cfg.id.startsWith("SP") || cfg.id == "FLIP") theme.accent else theme.stroke
        drawKeycap(c, kp, hw, hh, a, pr, theme.inner, theme.fill, edge, theme.accSoft)
        if (cfg.id == "FLIP") { drawFlipContent(c, hh, a, pr); return }
        var lbl = when (cfg.id) { "SP1" -> superLabels.getOrNull(0) ?: "SP1"; "SP2" -> superLabels.getOrNull(1) ?: "SP2"; "SP3" -> superLabels.getOrNull(2) ?: "SP3"; else -> cfg.id }
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (lbl.length >= 4) hh * .60f else hh * .70f
        c.drawText(lbl, 0f, pTxt.textSize * .36f + (if (pr) dp(1f) else 0f), pTxt)
    }

    /** 1P + vector right arrow, or vector left arrow + 2P. */
    private fun drawFlipContent(c: Canvas, hh: Float, a: Int, pr: Boolean) {
        var col = alp(if (pr) theme.acc else theme.txt, a)
        var t = if (facingLeft) "2P" else "1P"
        pTxt.color = col; pTxt.textSize = hh * .74f
        var tw = pTxt.measureText(t); var al = hh * 1.0f; var gap = hh * .32f; var total = tw + gap + al
        var x0 = -total / 2f; var ty = pTxt.textSize * .36f + (if (pr) dp(1f) else 0f)
        var ay = if (pr) dp(1f) else 0f; var hs = hh * .30f
        pStrk.color = col; pStrk.strokeWidth = dp(2.1f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset()
        if (!facingLeft) {
            c.drawText(t, x0 + tw / 2f, ty, pTxt)
            var s = x0 + tw + gap; var e = s + al
            path.moveTo(s, ay); path.lineTo(e, ay); path.moveTo(e - hs, ay - hs); path.lineTo(e, ay); path.lineTo(e - hs, ay + hs)
        } else {
            var s = x0; var e = s + al
            path.moveTo(e, ay); path.lineTo(s, ay); path.moveTo(s + hs, ay - hs); path.lineTo(s, ay); path.lineTo(s + hs, ay + hs)
            c.drawText(t, x0 + al + gap + tw / 2f, ty, pTxt)
        }
        c.drawPath(path, pStrk)
    }

    private fun drawBtPod(c: Canvas, r: Float, a: Int, pr: Boolean) {
        var conn = btState == BluetoothHidService.ConnState.CONNECTED; var ing = btState == BluetoothHidService.ConnState.CONNECTING
        var col = dm(if (conn) 0xFF00E676.toInt() else if (ing) 0xFFFFB300.toInt() else 0xFFFF3B30.toInt())
        if (ing) {
            var g = (.5f + .5f * sin(pulse * 2.0 * Math.PI)).toFloat(); var ex = dp(3f) + dp(7f) * g
            pFill.color = alp(col, (35 + 85 * g).roundToInt()); c.drawCircle(0f, 0f, r + ex, pFill)
        }
        if (conn || ing) { pStrk.color = alp(col, ((1f - pulse) * 150).roundToInt()); pStrk.strokeWidth = dp(2f); c.drawCircle(0f, 0f, r + dp(4f) * pulse, pStrk) }
        roundPath(kp, r)
        drawKeycap(c, kp, r, r, a, pr, 0xFF3A4458.toInt(), 0xFF10141D.toInt(), alp(col, 220), ca(col, 0x55))
        var s = r * .48f; var oy = if (pr) dp(1f) else 0f
        pStrk.color = alp(col, a); pStrk.strokeWidth = dp(1.9f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(0f, -s + oy); path.lineTo(0f, s + oy); path.lineTo(s * .55f, s * .42f + oy); path.lineTo(-s * .5f, -s * .42f + oy)
        path.moveTo(0f, -s + oy); path.lineTo(s * .55f, -s * .42f + oy); path.lineTo(-s * .5f, s * .42f + oy); c.drawPath(path, pStrk)
        var arcR = s * 1.15f; pStrk.strokeWidth = dp(1.5f)
        c.drawArc(-arcR * 1.25f, -arcR * .75f + oy, -arcR * .2f, arcR * .75f + oy, 130f, 100f, false, pStrk)
        c.drawArc(arcR * .2f, -arcR * .75f + oy, arcR * 1.25f, arcR * .75f + oy, -50f, 100f, false, pStrk)
        if (!conn && !ing) { pStrk.strokeWidth = dp(2.2f); c.drawLine(-s * 1.15f, s * .85f + oy, s * 1.15f, -s * .85f + oy, pStrk) }
    }

    private fun drawSetPod(c: Canvas, r: Float, a: Int, pr: Boolean) {
        roundPath(kp, r)
        drawKeycap(c, kp, r, r, a, pr, 0xFF3A4458.toInt(), 0xFF10141D.toInt(), if (pr) theme.acc else 0xAAFFFFFF.toInt(), theme.accSoft)
        var go = r * .54f; var oy = if (pr) dp(1f) else 0f
        pStrk.color = alp(dm(Color.WHITE), a); pStrk.strokeWidth = dp(1.8f); pStrk.strokeCap = Paint.Cap.ROUND
        c.drawCircle(0f, oy, go * .35f, pStrk); c.drawCircle(0f, oy, go * .68f, pStrk)
        for (i in 0 until 8) { var ang = i * (Math.PI / 4.0); c.drawLine((cos(ang) * go * .72f).toFloat(), oy + (sin(ang) * go * .72f).toFloat(), (cos(ang) * go * 1.12f).toFloat(), oy + (sin(ang) * go * 1.12f).toFloat(), pStrk) }
        if (setHoldStart > 0L && !editMode) {
            var p = ((SystemClock.uptimeMillis() - setHoldStart).toFloat() / SETTINGS_HOLD_MS.toFloat()).coerceIn(0f, 1f)
            pStrk.color = theme.acc; pStrk.strokeWidth = dp(3f)
            rf.set(-r - dp(5f), -r - dp(5f), r + dp(5f), r + dp(5f)); c.drawArc(rf, -90f, 360f * p, false, pStrk)
            if (p < 1f) springActive = true
        }
    }

    private fun drawTeamPod(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        var hw = halfW(cfg); var k = cfg.scale
        pillPath(kp, hw, r)
        drawKeycap(c, kp, hw, r, a, pr, 0xFF3B4660.toInt(), 0xFF111722.toInt(), alp(theme.acc, 230), theme.accSoft)
        var label = if (activeFighterCode.isEmpty()) "TEAM" else activeFighterCode
        pTxt.color = alp(dm(Color.WHITE), a); pTxt.textSize = dp(13f) * k
        var room = hw * 2f - dp(38f) * k; var nw = pTxt.measureText(label)
        if (nw > room) pTxt.textSize = pTxt.textSize * room / nw
        var oy = if (pr) dp(1f) else 0f
        c.drawText(label, -hw + dp(12f) * k + room / 2f, pTxt.textSize * .35f + oy, pTxt)
        // vector swap icon: top arrow right, bottom arrow left
        var ix = hw - dp(15f) * k; var iy = oy; var aw = dp(5.5f) * k; var ah = dp(2.4f) * k; var gp = dp(2.6f) * k
        pStrk.color = alp(dm(Color.WHITE), 190 * a / 255); pStrk.strokeWidth = dp(1.6f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset()
        path.moveTo(ix - aw, iy - gp); path.lineTo(ix + aw, iy - gp); path.moveTo(ix + aw - ah, iy - gp - ah); path.lineTo(ix + aw, iy - gp); path.lineTo(ix + aw - ah, iy - gp + ah)
        path.moveTo(ix + aw, iy + gp); path.lineTo(ix - aw, iy + gp); path.moveTo(ix - aw + ah, iy + gp - ah); path.lineTo(ix - aw, iy + gp); path.lineTo(ix - aw + ah, iy + gp + ah)
        c.drawPath(path, pStrk)
    }

    private fun drawSelFrame(c: Canvas, cx: Float, cy: Float, bw: Float, bh: Float) {
        var pad = dp(8f); var hw = bw + pad; var hh = bh + pad
        rf.set(cx - hw, cy - hh, cx + hw, cy + hh); pStrk.shader = null; pStrk.color = theme.acc; pStrk.strokeWidth = dp(2f); c.drawRoundRect(rf, dp(10f), dp(10f), pStrk)
        var d = dp(5f); pFill.color = theme.acc
        for ((ax, ay, dx, dy) in listOf(listOf(cx, rf.top - dp(4f), 0f, -d), listOf(cx, rf.bottom + dp(4f), 0f, d), listOf(rf.left - dp(4f), cy, -d, 0f), listOf(rf.right + dp(4f), cy, d, 0f))) {
            path.reset()
            if (dx == 0f) { var s = abs(dy); path.moveTo(ax, ay + dy); path.lineTo(ax - s * .7f, ay); path.lineTo(ax + s * .7f, ay) }
            else { var s = abs(dx); path.moveTo(ax + dx, ay); path.lineTo(ax, ay - s * .7f); path.lineTo(ax, ay + s * .7f) }
            path.close(); c.drawPath(path, pFill)
        }
    }

    // ---------------------------------------------------------------- touch

    override fun onTouchEvent(e: MotionEvent): Boolean {
        var act = e.actionMasked; var idx = e.actionIndex; var pid = e.getPointerId(idx); var x = e.getX(idx); var y = e.getY(idx)
        if (editMode) {
            var w = width.toFloat().coerceAtLeast(1f); var h = height.toFloat().coerceAtLeast(1f)
            when (act) {
                MotionEvent.ACTION_DOWN -> hitCtrl(x, y, true)?.let {
                    selId = it.id; dragPid = pid; dragOx = it.cx * w - x; dragOy = it.cy * h - y
                    dragStartSnap = snapshot(); dragMoved = false
                    listener?.onEditSelectionChanged(it); invalidate()
                }
                MotionEvent.ACTION_MOVE -> if (pid == dragPid) dragSelected(x, y, w, h)
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> dragPid = -1
            }
            return true
        }
        when (act) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                var hit = hitCtrl(x, y, false)
                if (hit != null && !hit.isStick) {
                    btnPtrs[pid] = hit.id; listener?.onHapticTap(); listener?.onButtonClick()
                    if (mode == ControllerMode.ARCADE && hit.id.startsWith("SP")) macroPid = pid
                    if (hit.id == "SET") beginSetHold()
                    onBtn(hit.id, true); kickTurbo()
                } else if (stickPid == -1 && !macroLocked) {
                    var st = controls["JOY"]
                    if (st != null && isActiveCtrl(st) && st.visible) {
                        // Dynamic: only the bottom-left joystick zone can start the stick. Fixed: only the stick itself.
                        if (dynamicStick) { if (inStickZone(x, y)) beginStick(st, pid, x, y, true) }
                        else if (hit != null && hit.isStick) beginStick(st, pid, x, y, false)
                    }
                }
                invalidate()
            }
            MotionEvent.ACTION_MOVE -> if (stickPid != -1 && !macroLocked) {
                var si = e.findPointerIndex(stickPid)
                if (si != -1) controls["JOY"]?.let { updateStick(it, e.getX(si), e.getY(si)); emit(); invalidate() }
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP, MotionEvent.ACTION_CANCEL -> {
                if (pid == stickPid) { stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8; emit(); invalidate() }
                btnPtrs.remove(pid)?.let { id ->
                    if (mode == ControllerMode.ARCADE && id.startsWith("SP")) {
                        if (pid == macroPid) { macroPid = -1; listener?.onMacroRelease() }
                    } else {
                        onBtn(id, false)
                        if (id == "SET") cancelSetHold()
                        if (act != MotionEvent.ACTION_CANCEL) afterRelease(id, x, y)
                    }
                    invalidate()
                }
            }
        }
        // Every finger is off the screen (pointerCount == 0 after this event) or the gesture was cancelled: nothing may stay pressed.
        if (act == MotionEvent.ACTION_UP || act == MotionEvent.ACTION_CANCEL) clearAllStuckPointers()
        return true
    }

    private fun inStickZone(x: Float, y: Float) = x < width * 0.42f && y > height * 0.35f

    private fun beginStick(st: ControlConfig, pid: Int, x: Float, y: Float, dyn: Boolean) {
        stickPid = pid; dynActive = dyn; listener?.onHapticTap()
        if (dyn) {
            var r = dp(st.rDp) * st.scale
            var loX = r; var hiX = max(loX, width * 0.42f)
            var loY = height * 0.35f; var hiY = max(loY, height - r)
            dynCx = x.coerceIn(loX, hiX); dynCy = y.coerceIn(loY, hiY)
        }
        updateStick(st, x, y); emit()
    }

    private fun dragSelected(x: Float, y: Float, w: Float, h: Float) {
        var c = selId?.let { controls[it] } ?: return
        var nx = ((x + dragOx) / w).coerceIn(.03f, .97f); var ny = ((y + dragOy) / h).coerceIn(.04f, .94f)
        if (gridEnabled) { nx = (nx * 20f).roundToInt() / 20f; ny = (ny * 12f).roundToInt() / 12f }
        if (!dragMoved) {
            if (abs(nx - c.cx) * w < dp(3f) && abs(ny - c.cy) * h < dp(3f)) return
            dragMoved = true; dragStartSnap?.let { pushUndoSnap(it) }
        }
        c.cx = nx; c.cy = ny; invalidate()
    }

    private fun afterRelease(id: String, x: Float, y: Float) {
        when (id) {
            "FLIP" -> handleFlipTap()
            "BT" -> if (hitCtrl(x, y, false)?.id == "BT") listener?.onOpenBluetoothModal()
            "TEAM" -> if (hitCtrl(x, y, false)?.id == "TEAM") listener?.onTeamCycleTapped()
            else -> Unit
        }
    }

    private fun beginSetHold() {
        setHoldStart = SystemClock.uptimeMillis()
        macroHandler.removeCallbacks(setHoldRun); macroHandler.postDelayed(setHoldRun, SETTINGS_HOLD_MS)
    }

    private fun cancelSetHold() { macroHandler.removeCallbacks(setHoldRun); setHoldStart = 0L }

    private fun hitCtrl(x: Float, y: Float, incHidden: Boolean): ControlConfig? {
        var w = width.toFloat(); var h = height.toFloat()
        for (c in controls.values.reversed()) {
            if (!isActiveCtrl(c) || (!c.visible && !incHidden && !isGhost(c))) continue
            var cx = c.cx * w; var cy = c.cy * h
            if (c.isPill) { if (abs(x - cx) <= halfW(c) + dp(2f) && abs(y - cy) <= halfH(c) + dp(2f)) return c }
            else if (hypot(x - cx, y - cy) <= dp(c.rDp) * c.scale * 1.12f) return c
        }
        return null
    }

    private fun updateStick(st: ControlConfig, tx: Float, ty: Float) {
        var cx = if (dynActive) dynCx else st.cx * width; var cy = if (dynActive) dynCy else st.cy * height
        var maxT = dp(st.rDp) * st.scale * .72f
        var dx = tx - cx; var dy = ty - cy; var d = hypot(dx, dy)
        if (d <= 0.001f) { sx = 0f; sy = 0f } else { var cl = min(d, maxT); sx = (dx / d) * (cl / maxT); sy = (dy / d) * (cl / maxT) }
        var sec = hatFromStick()
        if (sec != lastSector) { if (sec != 8) listener?.onHapticTap(); lastSector = sec }
    }

    private fun onBtn(id: String, down: Boolean) {
        if (id == "BACK") { listener?.onBackButtonChanged(down); return }
        if (id == "FLIP" || id == "BT" || id == "SET" || id == "TEAM") return
        if (id == "FF") {
            if (down) { fastForwardOn = !fastForwardOn; listener?.onFastForwardToggled(fastForwardOn) }
            return
        }
        if (down && mode == ControllerMode.ARCADE && id.startsWith("SP")) { listener?.onTriggerMacro(id.drop(2).toInt() - 1); return }
        emit()
    }

    private fun hatFromStick(): Int {
        var dz = deadzonePct / 100f; if (hypot(sx, sy) < dz) return 8
        var norm = (Math.toDegrees(atan2(sy.toDouble(), sx.toDouble())) + 90.0 + 360.0) % 360.0
        return ((norm + 22.5) / 45.0).toInt() % 8
    }

    private fun maskOf(id: String): Int = when (id) {
        "A" -> MoveCatalog.BTN_A
        "B" -> MoveCatalog.BTN_B
        "C" -> MoveCatalog.BTN_C
        "D" -> MoveCatalog.BTN_D
        "AB" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B
        "BC" -> MoveCatalog.BTN_B or MoveCatalog.BTN_C
        "CD" -> MoveCatalog.BTN_C or MoveCatalog.BTN_D
        "AC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_C
        "BD" -> MoveCatalog.BTN_B or MoveCatalog.BTN_D
        "ABC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B or MoveCatalog.BTN_C
        "ABCD" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B or MoveCatalog.BTN_C or MoveCatalog.BTN_D
        "X" -> MoveCatalog.BTN_X
        "Y" -> MoveCatalog.BTN_Y
        "L1" -> MoveCatalog.BTN_L1
        "R1" -> MoveCatalog.BTN_R1
        "L2" -> MoveCatalog.BTN_L2
        "R2" -> MoveCatalog.BTN_R2
        "L3" -> MoveCatalog.BTN_L3
        "R3" -> MoveCatalog.BTN_R3
        "COIN" -> MoveCatalog.BTN_COIN
        "START" -> MoveCatalog.BTN_START
        else -> 0
    }

    private fun turboBit(): Int = when (turboMode) {
        1 -> MoveCatalog.BTN_A
        2 -> MoveCatalog.BTN_B
        3 -> MoveCatalog.BTN_C
        4 -> MoveCatalog.BTN_D
        else -> 0
    }

    private fun turboHeld(): Boolean {
        var tb = turboBit(); if (tb == 0) return false
        for (id in btnPtrs.values) if ((maskOf(id) and tb) != 0) return true
        return false
    }

    private fun emit(force: Boolean = false) {
        var btn = 0
        for (id in btnPtrs.values) btn = btn or maskOf(id)
        var tb = turboBit()
        if (tb != 0 && !turboPhase) btn = btn and tb.inv()

        // One direction channel at a time: hat (x = y = 0) for D-pad / arcade stick, analog (hat = 8) for the standard analog stick.
        var hat = 8; var ax = 0; var ay = 0
        if (!macroLocked && stickPid != -1) {
            if (mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.ANALOG) {
                var dz = deadzonePct / 100f; var sens = sensitivityPct / 100f; var mag = hypot(sx, sy)
                if (mag >= dz) {
                    var adj = (((mag - dz) / (1f - dz).coerceAtLeast(.05f)) * sens).coerceIn(0f, 1f)
                    ax = ((sx / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                    ay = ((sy / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                }
            } else hat = hatFromStick()
        }

        // 25 ms directional debounce: a direction change is held back until DIR_DEBOUNCE_MS passed since the last accepted one.
        var dirChanged = hat != lastH || ax != lastX || ay != lastY
        var oh = hat; var ox = ax; var oy = ay
        if (force) { macroHandler.removeCallbacks(dirRecheck); lastDirAt = 0L }
        else if (!dirChanged) macroHandler.removeCallbacks(dirRecheck)
        else {
            var now = SystemClock.uptimeMillis(); var since = now - lastDirAt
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

    /**
     * Called whenever all fingers leave the screen (pointerCount == 0), on ACTION_CANCEL, on mode switches and when the app loses focus:
     * forgets every tracked pointer and sends a neutral state if anything was still reported as pressed.
     */
    fun clearAllStuckPointers() {
        cancelSetHold()
        btnPtrs.clear(); stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8; dragPid = -1
        macroHandler.removeCallbacks(turboTick); turboRunning = false; turboPhase = true
        if (macroPid != -1) { macroPid = -1; listener?.onMacroRelease() }
        if (lastB != 0 || lastH != 8 || lastX != 0 || lastY != 0) emit(true)
        invalidate()
    }

    /** Drops every stuck input in the view; the caller sends the neutral HID report. */
    fun panicReset() {
        cancelSetHold()
        btnPtrs.clear(); stickPid = -1; dynActive = false; sx = 0f; sy = 0f; lastSector = 8; dragPid = -1
        macroPid = -1; fastForwardOn = false
        macroHandler.removeCallbacks(turboTick); macroHandler.removeCallbacks(dirRecheck)
        turboRunning = false; turboPhase = true
        lastB = 0; lastH = 8; lastX = 0; lastY = 0; lastDirAt = 0L
        pressScale.clear(); pressVel.clear()
        invalidate()
    }

    private fun handleFlipTap() { listener?.onFlipDirectionTapped() }

    private fun kickTurbo() {
        if (!turboRunning && turboHeld()) { turboRunning = true; turboPhase = true; macroHandler.postDelayed(turboTick, TURBO_HALF_MS) }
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
        const val PRESS_SCALE = .92f
        const val OLED_K = .6f
        const val DIR_DEBOUNCE_MS = 25L
        const val TURBO_HALF_MS = 33L
        const val SETTINGS_HOLD_MS = 300L
    }

    private fun ca(col: Int, a: Int) = Color.argb(a, Color.red(col), Color.green(col), Color.blue(col))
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
import android.graphics.Outline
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
    private var team = mutableListOf("", "", "")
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
    private var settingsPaused = false
    private var macroLayer: FrameLayout? = null
    private var hudView: TextView? = null

    private var discoveredDevices = linkedMapOf<String, BluetoothDevice>()
    private var btModalNearbyCol: LinearLayout? = null
    private var btModalPairedCol: LinearLayout? = null
    private var pendingBondAddr: String? = null
    private var btReceiverRegistered = false

    private var btReceiver = object : BroadcastReceiver() {
        @SuppressLint("MissingPermission")
        override fun onReceive(context: Context?, intent: Intent?) {
            when (intent?.action) {
                BluetoothDevice.ACTION_FOUND -> {
                    var dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    else @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE) ?: return
                    if (dev == null) return
                    var bonded = try { dev.bondState == BluetoothDevice.BOND_BONDED } catch (_: SecurityException) { false }
                    if (!bonded) { discoveredDevices[dev.address] = dev; refreshBtModalLists() }
                }
                BluetoothDevice.ACTION_BOND_STATE_CHANGED -> {
                    var dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    else @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE) ?: return
                    if (dev == null) return
                    if (intent.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE, BluetoothDevice.BOND_NONE) == BluetoothDevice.BOND_BONDED && dev.address == pendingBondAddr) {
                        pendingBondAddr = null; discoveredDevices.remove(dev.address); hid?.connectToDevice(dev); closeModal()
                    } else refreshBtModalLists()
                }
            }
        }
    }

    private var conn = object : ServiceConnection {
        override fun onServiceConnected(n: ComponentName?, s: IBinder?) {
            hid = (s as? BluetoothHidService.LocalBinder)?.getService() ?: return
            bound = true; hid?.initBluetooth()
            hid?.setStateListener { st, _ -> runOnUiThread { canvas.btState = st } }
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
        macro.stepMs = if (macroSafe) 45L else 30L
        applyHud()
        checkPermsAndStart()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) immersive() else neutralizeInputs()
    }

    override fun onPause() { neutralizeInputs(); super.onPause() }

    /** Focus / app loss: cancel macros, clear stuck pointers and send neutral (0x00) so nothing can stay pressed on the TV. */
    private fun neutralizeInputs() {
        if (!::macro.isInitialized || !::canvas.isInitialized) return
        macro.release()
        canvas.panicReset()
        curButtons = 0; curHat = 8; curX = 0; curY = 0
        hid?.sendNeutralAll()
    }

    override fun onDestroy() { unregisterBtReceiver(); macro.stop(); if (bound) { unbindService(conn); bound = false }; super.onDestroy() }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (macroLayer != null) { closeMacroLayer(true); return }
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
        var perms = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            arrayOf(Manifest.permission.BLUETOOTH_CONNECT, Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_ADVERTISE, Manifest.permission.ACCESS_FINE_LOCATION)
        } else arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
        var need = perms.filter { checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED }
        if (need.isNotEmpty()) { requestPermissions(need.toTypedArray(), 901); return }
        var i = Intent(this, BluetoothHidService::class.java); startService(i); bindService(i, conn, Context.BIND_AUTO_CREATE)
    }

    override fun onRequestPermissionsResult(rc: Int, p: Array<out String>, gr: IntArray) {
        super.onRequestPermissionsResult(rc, p, gr)
        if (rc == 901) { var i = Intent(this, BluetoothHidService::class.java); startService(i); bindService(i, conn, Context.BIND_AUTO_CREATE) }
    }

    // ---------------------------------------------------------------- prefs / auto-save

    private fun loadPrefs() {
        canvas.mode = ControllerMode.values()[prefs.getInt("ctrl_mode", 0).coerceIn(0, 1)]
        canvas.standardLeftType = StandardLeftType.values()[prefs.getInt("std_left", 0).coerceIn(0, 1)]
        canvas.theme = GamepadTheme.values()[prefs.getInt("theme_pro", 0).coerceIn(0, GamepadTheme.values().lastIndex)]
        canvas.oledDim = prefs.getBoolean("oled_dim", false)
        canvas.turboMode = prefs.getInt("turbo_mode", if (prefs.getBoolean("turbo_a", false)) 1 else 0).coerceIn(0, 4)
        canvas.dynamicStick = prefs.getBoolean("stick_dynamic", false)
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

        var spec = MoveCatalog.getGame(prefs.getString("last_game", "") ?: "")
        gameId = spec?.id ?: ""
        activeSlot = 0
        if (spec != null) {
            for (i in 0..2) {
                var saved = prefs.getString("last_team_$i", null) ?: prefs.getString("team_${spec.id}_$i", null)
                team[i] = if (saved != null && spec.roster.contains(saved)) saved else spec.roster.getOrElse(i % spec.roster.size) { spec.roster[0] }
            }
            activeSlot = prefs.getInt("last_active_slot", 0).coerceIn(0, 2)
        }
        editTeamSlot = activeSlot
        syncFighter()
    }

    /** Persists the selected game and all 3 team slots so they come back after a restart. */
    private fun saveSelection() {
        var ed = prefs.edit().putString("last_game", gameId).putInt("last_active_slot", activeSlot)
        for (i in 0..2) {
            ed.putString("last_team_$i", team[i])
            if (gameId.isNotEmpty() && team[i].isNotEmpty()) ed.putString("team_${gameId}_$i", team[i])
        }
        ed.apply()
    }

    private fun loadTeamFor(g: GameSpec) {
        for (i in 0..2) {
            var s = prefs.getString("team_${g.id}_$i", null)
            team[i] = if (s != null && g.roster.contains(s)) s else g.roster.getOrElse(i % g.roster.size) { g.roster[0] }
        }
    }

    /** ABC follows the game (power-up games only) unless the player forced it ON or OFF from "+ Keys". */
    private fun abcOn(): Boolean {
        var p = prefs.getInt("abc_${gameId.ifEmpty { "none" }}", -1)
        return if (p == -1) MoveCatalog.getGame(gameId)?.hasAbc == true else p == 1
    }

    private fun applyKeys() {
        canvas.showAbcButton = abcOn()
        canvas.showAc = prefs.getBoolean("show_ac", false)
        canvas.showAbcd = prefs.getBoolean("show_abcd", false)
        canvas.showBd = prefs.getBoolean("show_bd", false)
    }

    private fun syncFighter() {
        var spec = MoveCatalog.getGame(gameId)
        canvas.selectedEdition = spec?.id ?: ""
        applyKeys()
        if (spec == null) { canvas.activeFighterCode = ""; canvas.superLabels = listOf(null, null, null); return }
        var f = team[activeSlot]
        canvas.activeFighterCode = f
        canvas.superLabels = (0..2).map { i -> var lbl = spec.supers.getOrNull(i); if (lbl != null && getMacro(gameId, f, i).isNotBlank()) lbl else null }
    }

    private fun getMacro(gid: String, f: String, slot: Int) = prefs.getString("cm_${gid}_${f}_$slot", null) ?: MoveCatalog.getDefaultMoves(gid, f).getOrElse(slot) { "" }

    // ---------------------------------------------------------------- HID output

    /** Single exit point: hat in 0..7 -> analog is zeroed; no hat -> hat = 8 and analog passes through. */
    private fun sendPad(b: Int, h: Int, x: Int, y: Int) {
        var hat = if (h in 0..7) h else 8
        var ax = if (hat == 8) x else 0
        var ay = if (hat == 8) y else 0
        hid?.sendGamepadReport(b, hat, ax, ay, 0)
    }

    override fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int) {
        curButtons = buttons; curHat = hat; curX = x; curY = y
        sendPad(buttons, hat, x, y)
        if (hudView != null) updateTesterStatus("Pad", String.format("btn=0x%04X hat=%d x=%d y=%d", buttons, hat, x, y))
    }

    /**
     * BACK is fully isolated from B: it sends ONLY the Android TV remote back key (Consumer Control AC Back 0x0224).
     * No gamepad report is built from it, so BTN_B (0x0002) can never be triggered by BACK (buttons stay 0x0000 for BACK).
     */
    override fun onBackButtonChanged(pressed: Boolean) {
        hid?.sendConsumerBack(pressed)
        updateTesterStatus("BACK", if (pressed) "AC Back 0x0224 (btn=0x0000)" else "Released")
    }

    override fun onFastForwardToggled(active: Boolean) {
        hid?.sendKeyboardKey(if (active) MoveCatalog.KEY_SPACE else 0x00)
        updateTesterStatus("FF (${if (active) "ON" else "OFF"})", if (active) "Space 0x2C Held" else "0x00 Released")
    }

    override fun onTriggerMacro(slotIndex: Int) {
        if (gameId.isEmpty() || team[activeSlot].isEmpty()) return
        var seq = getMacro(gameId, team[activeSlot], slotIndex)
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
        var v = vibrator ?: return
        var amp = (1 + (vibPct - 1) * 254 / 99).coerceIn(1, 255)
        var ms = (8 + (vibPct - 1) * 27 / 99).toLong().coerceIn(8L, 35L)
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
        var now = SystemClock.uptimeMillis()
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
                var tv = TextView(this).apply {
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
        var h = hudView ?: return
        var st = if (hid?.getConnectionState() == BluetoothHidService.ConnState.CONNECTED) "HID: Connected" else "HID: Local Preview"
        h.text = "Pressed: $name | $detail | $st"
    }

    // ---------------------------------------------------------------- Bluetooth dialog (compact 480dp glass popup)

    private fun registerBtReceiver() {
        if (btReceiverRegistered) return
        var f = IntentFilter().apply { addAction(BluetoothDevice.ACTION_FOUND); addAction(BluetoothDevice.ACTION_BOND_STATE_CHANGED) }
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
        var bd = backdrop(false); var card = glassCard(480); var col = vcol(); card.addView(col)
        col.addView(grabber()); col.addView(title("Bluetooth TV Connection", 16f))
        var st = hid?.getConnectionState() ?: BluetoothHidService.ConnState.DISCONNECTED
        col.addView(TextView(this).apply {
            text = when (st) { BluetoothHidService.ConnState.CONNECTED -> "Connected: ${hid?.getConnectedDeviceName() ?: "TV"}"; BluetoothHidService.ConnState.CONNECTING -> "Connecting..."; else -> "Scanning nearby TVs..." }
            setTextColor(if (st == BluetoothHidService.ConnState.CONNECTED) (if (lt()) 0xFF007A4D.toInt() else 0xFF00E676.toInt()) else ink2()); textSize = 13f; setPadding(0, dp(2), 0, dp(8))
        })
        var topRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        topRow.addView(actionBtn("Scan / Refresh", 0xFF7AD7FF.toInt()) { discoveredDevices.clear(); hid?.startDiscovery(); refreshBtModalLists() })
        if (hid?.getLastDeviceAddress() != null) topRow.addView(actionBtn("Reconnect Last", 0xFF00E676.toInt()) { hid?.reconnectLastDevice(); closeModal() })
        if (st == BluetoothHidService.ConnState.CONNECTED) topRow.addView(actionBtn("Disconnect", 0xFFFF3B30.toInt()) { hid?.disconnectCurrent(); closeModal() })
        col.addView(topRow, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })

        var sc = ScrollView(this).apply { background = insetBg(14); setPadding(dp(8), dp(4), dp(8), dp(4)) }
        var inner = vcol(); sc.addView(inner)
        inner.addView(title("Available Devices (Nearby TVs)", 13f))
        var nearCol = vcol(); btModalNearbyCol = nearCol; inner.addView(nearCol)
        inner.addView(title("Paired Devices", 13f))
        var pairCol = vcol(); btModalPairedCol = pairCol; inner.addView(pairCol)

        // The list takes only what is left so the bottom button is never squeezed or clipped.
        var listH = ((resources.displayMetrics.heightPixels * .88f).toInt() - dp(250)).coerceIn(dp(90), dp(190))
        col.addView(sc, LinearLayout.LayoutParams(-1, listH))

        var openBtn = actionBtn("Open Bluetooth Settings", 0xFF7AD7FF.toInt()) { startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS)) }
        openBtn.setPadding(dp(16), dp(14), dp(16), dp(14)); openBtn.minHeight = dp(48)
        col.addView(openBtn, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(12); bottomMargin = dp(4) })
        showModal(bd, card, false)
        refreshBtModalLists()
    }

    /** Tapping a paired / nearby device keeps the original one-tap connect flow: connectToDevice(d) straight away. */
    @SuppressLint("MissingPermission")
    private fun refreshBtModalLists() {
        var near = btModalNearbyCol ?: return; var pair = btModalPairedCol ?: return
        near.removeAllViews(); pair.removeAllViews()
        if (discoveredDevices.isEmpty()) near.addView(TextView(this).apply { text = "Scanning for nearby Bluetooth TVs..."; setTextColor(ink3()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        else for (d in discoveredDevices.values) {
            var dn = try { d.name ?: "Bluetooth TV" } catch (_: SecurityException) { d.address }
            near.addView(TextView(this).apply {
                text = "$dn (${d.address}) - Tap to Pair & Connect"; setTextColor(ink()); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                background = bg(0x227AD7FF, 0x447AD7FF, 10f); setOnClickListener { pendingBondAddr = d.address; try { d.createBond() } catch (_: SecurityException) {} }
            }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
        var paired = hid?.getPairedDevices() ?: emptyList()
        if (paired.isEmpty()) pair.addView(TextView(this).apply { text = "No paired devices yet."; setTextColor(ink3()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        else for (d in paired) {
            var dn = try { d.name ?: d.address } catch (_: SecurityException) { d.address }
            pair.addView(TextView(this).apply {
                text = "$dn (${d.address})"; setTextColor(ink()); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                background = bg(wash(0x22), wash(0x33), 10f); setOnClickListener { hid?.connectToDevice(d); closeModal() }
            }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
        }
    }

    // ---------------------------------------------------------------- Settings dialog (4 tabs, compact 3D layered glass)

    /** 300 ms hold on the gear button opens this. It pauses RetroArch / the emulator with a short keyboard P (0x13) tap. */
    override fun onOpenSettingsModal() {
        closeModal()
        macro.release(); canvas.clearAllStuckPointers()
        pauseGameForSettings()
        var bd = backdrop(true); var card = glassCard(480); settingsCard = card
        var outer = vcol(); card.addView(outer)

        var header = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        var tabBar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setPadding(dp(3), dp(3), dp(3), dp(3)); background = insetBg(16) }
        var tabNames = listOf("Game & Team", "Controls", "Feel & Sliders", "Themes")
        var tabViews = mutableListOf<TextView>()
        var bodies = listOf(vcol(), vcol(), vcol(), vcol())

        fun styleTabs() {
            tabBar.background = insetBg(16)
            tabViews.forEachIndexed { j, v ->
                if (j == settingsTab) { v.setTextColor(selTxt()); v.background = selBg(12) }
                else { v.setTextColor(ink2()); v.background = bg(0, 0, 12f) }
            }
        }
        fun showTab(i: Int, animate: Boolean) {
            var prev = settingsTab; settingsTab = i; styleTabs()
            if (!animate || prev == i) {
                bodies.forEachIndexed { j, v -> v.animate().cancel(); v.visibility = if (j == i) View.VISIBLE else View.GONE; v.alpha = 1f; v.translationX = 0f }
                return
            }
            var old = bodies[prev]; var nw = bodies[i]; var dir = if (i > prev) 1 else -1
            old.animate().cancel(); nw.animate().cancel()
            old.animate().alpha(0f).translationX(-dir * dp(18).toFloat()).setDuration(110L).withEndAction {
                if (bodies[settingsTab] !== old) old.visibility = View.GONE
                old.alpha = 1f; old.translationX = 0f
            }.start()
            nw.alpha = 0f; nw.translationX = dir * dp(18).toFloat(); nw.visibility = View.VISIBLE
            nw.animate().alpha(1f).translationX(0f).setDuration(200L).setStartDelay(70L).setInterpolator(DecelerateInterpolator()).start()
        }
        tabNames.forEachIndexed { i, n ->
            var tv = TextView(this).apply { text = n; textSize = 10.5f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; maxLines = 1; setPadding(dp(3), dp(8), dp(3), dp(8)); setOnClickListener { showTab(i, true) } }
            fx(tv, 12); tabViews.add(tv); tabBar.addView(tv, LinearLayout.LayoutParams(0, -2, 1f))
        }
        var closeBtn = IconView(this, IconView.CLOSE).apply { tint = ink(); background = pillBg(false, canvas.theme.acc, 18); setOnClickListener { closeModal() } }
        fx(closeBtn, 18)
        header.addView(tabBar, LinearLayout.LayoutParams(0, -2, 1f))
        header.addView(closeBtn, LinearLayout.LayoutParams(dp(38), dp(38)).apply { leftMargin = dp(8) })
        outer.addView(header)

        var bodyMax = (resources.displayMetrics.heightPixels - dp(20) - dp(24) - dp(46) - dp(48) - dp(16)).coerceAtLeast(dp(120))
        var sc = MaxHeightScrollView(this, bodyMax).apply { isVerticalScrollBarEnabled = false; overScrollMode = View.OVER_SCROLL_NEVER }
        var host = FrameLayout(this); sc.addView(host)
        bodies.forEach { host.addView(it, FrameLayout.LayoutParams(-1, -2)) }
        outer.addView(sc, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })

        // Permanent footer: slim glass-red Exit App, visible on every tab.
        var exit = TextView(this).apply {
            text = "Exit App"; setTextColor(if (lt()) 0xFFC62828.toInt() else 0xFFFF8A80.toInt()); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            setPadding(dp(12), dp(8), dp(12), dp(8)); background = glassRed()
            setOnClickListener { resumeAfterSettings(); macro.stop(); hid?.shutdownAndExit(); finishAffinity() }
        }
        fx(exit, 12)
        outer.addView(exit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })

        fun fill() {
            bodies.forEach { it.removeAllViews(); it.setPadding(dp(8), dp(4), dp(8), dp(8)); it.background = insetBg(14) }
            buildGameTab(bodies[0]); buildControlsTab(bodies[1]); buildFeelTab(bodies[2]); buildThemesTab(bodies[3])
        }
        settingsRefresh = {
            card.background = frostedBg(); elevate(card, 28, 22); fill(); styleTabs()
            closeBtn.tint = ink(); closeBtn.background = pillBg(false, canvas.theme.acc, 18); fx(closeBtn, 18); closeBtn.invalidate()
            exit.setTextColor(if (lt()) 0xFFC62828.toInt() else 0xFFFF8A80.toInt()); exit.background = glassRed()
        }
        fill(); settingsTab = settingsTab.coerceIn(0, 3)
        showTab(settingsTab, false)
        showModal(bd, card, true)
    }

    /** Opening Settings: brief keyboard P (0x13, 40 ms) pauses RetroArch / emulators. */
    private fun pauseGameForSettings() {
        if (settingsPaused) return
        settingsPaused = true
        hid?.sendKeyboardPulse(MoveCatalog.KEY_P, 40L)
        updateTesterStatus("Settings", "Pause: P 0x13")
    }

    /** Closing Settings (X, Back, Edit Layout, Exit): the same P tap resumes gameplay. */
    private fun resumeAfterSettings() {
        if (!settingsPaused) return
        settingsPaused = false
        hid?.sendKeyboardPulse(MoveCatalog.KEY_P, 40L)
        updateTesterStatus("Settings", "Resume: P 0x13")
    }

    /** Rebuilds every open Settings control with the new theme so no old color can stay behind. */
    private fun refreshDialogTheme() { settingsRefresh?.invoke() }

    /** Live theme switch: the popup and the main gamepad canvas both update in the same tap. */
    private fun applyTheme(th: GamepadTheme, idx: Int) {
        prefs.edit().putInt("theme_pro", idx).apply()
        canvas.theme = th
        canvas.rebuildThemePaints()
        refreshDialogTheme()
        if (modal != null) setBackgroundBlur(true)
        canvas.invalidate()
    }

    private fun buildGameTab(t: LinearLayout) {
        t.addView(label("Controller Mode"))
        var arcSec = vcol(); var stdSec = vcol()
        lateinit var ac: TextView; lateinit var stc: TextView
        fun refMode() {
            var a = canvas.mode == ControllerMode.ARCADE
            styleChip(ac, a); styleChip(stc, !a)
            arcSec.visibility = if (a) View.VISIBLE else View.GONE; stdSec.visibility = if (a) View.GONE else View.VISIBLE
        }
        ac = chip("Arcade Fighting") { canvas.mode = ControllerMode.ARCADE; prefs.edit().putInt("ctrl_mode", 0).apply(); refMode() }
        stc = chip("Standard Gamepad") { canvas.mode = ControllerMode.STANDARD; prefs.edit().putInt("ctrl_mode", 1).apply(); refMode() }
        t.addView(rowOf(ac, stc))

        stdSec.addView(label("Left Control Type (Standard Mode)"))
        lateinit var dpC: TextView; lateinit var anC: TextView
        fun refLeft() { var d = canvas.standardLeftType == StandardLeftType.DPAD; styleChip(dpC, d); styleChip(anC, !d) }
        dpC = chip("Classic Plus (+) D-Pad") { canvas.standardLeftType = StandardLeftType.DPAD; prefs.edit().putInt("std_left", 0).apply(); refLeft() }
        anC = chip("Analog Joystick") { canvas.standardLeftType = StandardLeftType.ANALOG; prefs.edit().putInt("std_left", 1).apply(); refLeft() }
        stdSec.addView(rowOf(dpC, anC)); refLeft(); t.addView(stdSec)

        buildArcadeUi(arcSec); t.addView(arcSec); refMode()
    }

    private fun turboName() = arrayOf("OFF", "A", "B", "C", "D")[canvas.turboMode.coerceIn(0, 4)]

    private fun buildControlsTab(t: LinearLayout) {
        // Turbo: OFF -> A -> B -> C -> D -> OFF. The chosen button rapid-fires while it is held on the main screen.
        var turbo = toggle({ "Turbo: ${turboName()}" }, { canvas.turboMode != 0 }) {
            canvas.turboMode = (canvas.turboMode + 1) % 5; prefs.edit().putInt("turbo_mode", canvas.turboMode).apply()
        }
        var ff = toggle({ if (canvas.showFastForward) "Fast Forward: ON" else "Fast Forward: OFF" }, { canvas.showFastForward }) {
            canvas.showFastForward = !canvas.showFastForward
            if (!canvas.showFastForward && canvas.fastForwardOn) { canvas.fastForwardOn = false; hid?.sendKeyboardKey(0x00) }
            prefs.edit().putBoolean("show_ff", canvas.showFastForward).apply()
        }
        var l3 = toggle({ if (canvas.showL3R3) "L3 / R3: ON" else "L3 / R3: OFF" }, { canvas.showL3R3 }) {
            canvas.showL3R3 = !canvas.showL3R3; prefs.edit().putBoolean("show_l3r3", canvas.showL3R3).apply()
        }
        var test = toggle({ if (testHud) "Test: ON" else "Test: OFF" }, { testHud }) {
            testHud = !testHud; prefs.edit().putBoolean("test_hud", testHud).apply(); applyHud()
        }
        var spd = toggle({ if (macroSafe) "Macro Speed: Safe 45ms" else "Macro Speed: Normal 30ms" }, { macroSafe }) {
            macroSafe = !macroSafe; macro.stepMs = if (macroSafe) 45L else 30L; prefs.edit().putBoolean("macro_safe", macroSafe).apply()
        }
        var edit = actionBtn("Edit Layout", 0xFF7AD7FF.toInt()) { closeModal(); canvas.editMode = true; showEditBar() }
        var panic = actionBtn("Panic Reset", 0xFFFF5252.toInt()) { panicReset() }
        t.addView(rowOf(turbo, ff)); t.addView(rowOf(l3, test)); t.addView(rowOf(spd, edit)); t.addView(rowOf(panic))
    }

    private fun buildFeelTab(t: LinearLayout) {
        t.addView(neonSlider("Joystick Deadzone", 5, 35, canvas.deadzonePct) { v, _ -> canvas.deadzonePct = v; prefs.edit().putInt("deadzone", v).apply() })
        t.addView(neonSlider("Stick Sensitivity", 50, 150, canvas.sensitivityPct) { v, _ -> canvas.sensitivityPct = v; prefs.edit().putInt("sensitivity", v).apply() })
        // Fixed = stick stays at its place. Dynamic = stick appears under the thumb, but ONLY inside the bottom-left zone.
        var stickMode = toggle({ if (canvas.dynamicStick) "Stick Mode: Dynamic" else "Stick Mode: Fixed" }, { canvas.dynamicStick }) {
            canvas.dynamicStick = !canvas.dynamicStick; prefs.edit().putBoolean("stick_dynamic", canvas.dynamicStick).apply()
        }
        t.addView(rowOf(stickMode))
        t.addView(TextView(this).apply { text = "Dynamic: the stick appears under your left thumb, bottom-left zone only. The right side and top bar never move it."; setTextColor(ink3()); textSize = 10f; setPadding(dp(2), dp(2), dp(2), dp(4)) })
        t.addView(neonSlider("Haptic / Vibration Strength", 0, 100, vibPct) { v, u ->
            vibPct = v; prefs.edit().putInt("vibration", v).apply(); livePreview(u) { onHapticTap() }
        })
        var snd = toggle({ if (clickSound) "Click Sound: ON" else "Click Sound: OFF" }, { clickSound }) {
            clickSound = !clickSound; prefs.edit().putBoolean("click_sound", clickSound).apply()
            if (clickSound) playClick(clickVol)
        }
        t.addView(rowOf(snd))
        t.addView(neonSlider("Click Volume", 0, 100, clickVol) { v, u ->
            clickVol = v; prefs.edit().putInt("click_vol", v).apply(); livePreview(u) { playClick(v) }
        })
    }

    private fun buildThemesTab(t: LinearLayout) {
        t.addView(label("Pro Themes (instant live switch)"))
        var all = GamepadTheme.values()
        var btns = mutableListOf<TextView>()
        all.forEachIndexed { i, th ->
            var b = TextView(this).apply {
                text = th.title; setTextColor(th.btnTxt); textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; maxLines = 2
                setPadding(dp(6), dp(11), dp(6), dp(11)); background = themeBtnBg(th, canvas.theme == th)
                setOnClickListener { applyTheme(th, i) }
            }
            fx(b, 14); btns.add(b)
        }
        // Compact 2-column grid: 7 self-colored buttons (the last row holds one button plus an empty cell).
        var k = 0
        while (k < btns.size) {
            if (k + 1 < btns.size) t.addView(rowOf(btns[k], btns[k + 1])) else t.addView(rowOf(btns[k], View(this)))
            k += 2
        }
        var oled = toggle({ if (canvas.oledDim) "OLED Dim Mode: ON" else "OLED Dim Mode: OFF" }, { canvas.oledDim }) {
            canvas.oledDim = !canvas.oledDim; prefs.edit().putBoolean("oled_dim", canvas.oledDim).apply()
        }
        t.addView(rowOf(oled))
    }

    private fun buildArcadeUi(p: LinearLayout) {
        p.addView(label("Arcade Game / Edition (tap to select, tap again to deselect)"))
        var gs = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }
        var gr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; gs.addView(gr); p.addView(gs)
        var gChips = mutableMapOf<String, TextView>()

        var teamBox = vcol(); teamBox.visibility = if (gameId.isEmpty()) View.GONE else View.VISIBLE
        p.addView(teamBox)

        teamBox.addView(label("3-Player Team Picker (search to fill the active slot)"))
        var slRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; teamBox.addView(slRow)
        var slChips = mutableListOf<TextView>()
        var search = EditText(this).apply {
            hint = "Type a name (e.g. KYO, MAY, O. IORI)..."; setHintTextColor(ink3()); setTextColor(ink()); textSize = 12f
            setSingleLine(true); setPadding(dp(12), dp(7), dp(12), dp(7)); background = bg(wash(0x22), wash(0x44), 12f)
        }
        teamBox.addView(search, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })
        var rsSc = HorizontalScrollView(this).apply { visibility = View.GONE; isHorizontalScrollBarEnabled = false }
        var rsRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; rsSc.addView(rsRow)
        teamBox.addView(rsSc, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(5) })

        var cBtn = actionBtn("+ Create / Edit Custom Macro", 0xFFFFB300.toInt()) { openCustomMacroDialog() }
        teamBox.addView(cBtn, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })

        fun refSlots() { slChips.forEachIndexed { i, v -> v.text = "Slot ${i + 1}: ${team[i].ifEmpty { "-" }}"; styleChip(v, editTeamSlot == i) } }
        fun refRoster(q: String) {
            rsRow.removeAllViews()
            var uq = q.trim().uppercase(); var spec = MoveCatalog.getGame(gameId)
            if (uq.isEmpty() || spec == null) { rsSc.visibility = View.GONE; return }
            var hits = spec.roster.filter { it.contains(uq) }
            rsSc.visibility = if (hits.isEmpty()) View.GONE else View.VISIBLE
            for (code in hits) {
                var ch = chip(code) {
                    // Fill the active slot, clear the search box and auto-advance Slot 1 -> Slot 2 -> Slot 3.
                    team[editTeamSlot] = code
                    prefs.edit().putString("team_${gameId}_$editTeamSlot", code).apply()
                    var next = (editTeamSlot + 1).coerceAtMost(2)
                    editTeamSlot = next; activeSlot = next
                    syncFighter(); saveSelection(); refSlots()
                    search.setText("")
                }
                styleChip(ch, team[editTeamSlot] == code); rsRow.addView(ch)
            }
        }
        for (i in 0..2) {
            var sc = chip("Slot ${i + 1}") { editTeamSlot = i; activeSlot = i; syncFighter(); saveSelection(); refSlots(); refRoster(search.text.toString()) }
            slChips.add(sc); slRow.addView(sc)
        }
        for (g in MoveCatalog.games) {
            var gc = chip(g.chip) {
                if (gameId == g.id) {
                    gameId = ""; teamBox.visibility = View.GONE; search.setText("")
                } else {
                    gameId = g.id; teamBox.visibility = View.VISIBLE
                    loadTeamFor(g); activeSlot = 0; editTeamSlot = 0
                }
                gChips.forEach { (id, v) -> styleChip(v, id == gameId) }
                syncFighter(); saveSelection(); refSlots(); refRoster(search.text.toString())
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

    // ---------------------------------------------------------------- Custom Macro popup (tap-to-record keypad)

    private fun padPill(label: String, isBtn: Boolean, oc: () -> Unit): TextView {
        var tv = TextView(this).apply {
            text = label; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(11), dp(8), dp(11), dp(8))
            setTextColor(if (isBtn) (if (lt()) darken(canvas.theme.acc, .25f) else lighten(canvas.theme.acc, .3f)) else ink())
            background = pillBg(false, canvas.theme.acc, 12); setOnClickListener { oc() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(5) }
        }
        return fx(tv, 12) as TextView
    }

    private fun openCustomMacroDialog() {
        var spec = MoveCatalog.getGame(gameId) ?: return
        var fighter = team[activeSlot]; if (fighter.isEmpty()) return
        closeMacroLayer(false)
        var bd = backdrop(true); var card = glassCard(480); var col = vcol(); card.addView(col)
        col.addView(grabber())
        var head = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        head.addView(title("Custom Macro - $fighter", 15f), LinearLayout.LayoutParams(0, -2, 1f))
        var xBtn = IconView(this, IconView.CLOSE).apply { tint = ink(); background = pillBg(false, canvas.theme.acc, 16); setOnClickListener { closeMacroLayer(true) } }
        fx(xBtn, 16); head.addView(xBtn, LinearLayout.LayoutParams(dp(34), dp(34)))
        col.addView(head)

        var body = vcol().apply { setPadding(dp(8), dp(6), dp(8), dp(8)); background = insetBg(14) }
        col.addView(body, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4) })
        var ssRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        var ssSc = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }; ssSc.addView(ssRow)
        body.addView(ssSc)
        var mEdit = EditText(this).apply {
            hint = "D DF R D DF R+A"; setHintTextColor(ink3()); setTextColor(ink()); textSize = 13f; setSingleLine(false); minLines = 2
            setPadding(dp(10), dp(8), dp(10), dp(8)); background = bg(wash(0x18), wash(0x55), 10f)
        }
        body.addView(mEdit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        fun refCustom() {
            mEdit.setText(getMacro(gameId, fighter, customSlot)); ssRow.removeAllViews()
            spec.supers.forEachIndexed { idx, l -> if (l != null) { var ch = chip("$fighter $l") { customSlot = idx; refCustom() }; styleChip(ch, customSlot == idx); ssRow.addView(ch) } }
        }
        if (spec.supers.getOrNull(customSlot) == null) customSlot = spec.supers.indexOfFirst { it != null }.coerceAtLeast(0)

        fun insert(tk: String) {
            var cur = mEdit.text.toString().trim()
            var nw = if (cur.isEmpty()) tk else if (cur.endsWith("+") || tk == "+") cur + tk else "$cur $tk"
            mEdit.setText(nw); mEdit.setSelection(mEdit.text.length)
        }

        // Compact tap-to-insert keypad: directions, then buttons (the button D is entered as D!).
        body.addView(TextView(this).apply { text = "Tap to record: directions, then buttons (+ joins them into one press)"; setTextColor(ink3()); textSize = 10f; setPadding(dp(2), dp(6), 0, dp(3)) })
        var padSc = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false }
        var padRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; padSc.addView(padRow)
        for (tk in listOf("U", "D", "L", "R", "DF", "DB", "UF", "UB")) padRow.addView(padPill(tk, false) { insert(tk) })
        for (tk in listOf("A", "B", "C", "D", "AC", "BD", "ABC", "ABCD")) padRow.addView(padPill(tk, true) { insert(if (tk == "D") "D!" else tk) })
        body.addView(padSc)

        var ex = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        ex.addView(actionBtn("+", 0xFF7AD7FF.toInt()) { insert("+") })
        ex.addView(actionBtn("WAIT", 0xFF7AD7FF.toInt()) { insert("WAIT") })
        ex.addView(actionBtn("Undo", 0xFF90A4AE.toInt()) {
            var parts = mEdit.text.toString().trim().split(" ").filter { it.isNotEmpty() }
            mEdit.setText(parts.dropLast(1).joinToString(" ")); mEdit.setSelection(mEdit.text.length)
        })
        ex.addView(actionBtn("Clear", 0xFF90A4AE.toInt()) { mEdit.setText("") })
        body.addView(ex, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        var br = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        br.addView(actionBtn("Test", 0xFF00E676.toInt()) { var q = mEdit.text.toString(); if (q.isNotBlank()) macro.play(q, canvas.facingLeft) })
        br.addView(actionBtn("Save", 0xFF7AD7FF.toInt()) {
            prefs.edit().putString("cm_${gameId}_${fighter}_$customSlot", mEdit.text.toString().trim()).apply(); syncFighter()
            Toast.makeText(this, "Macro saved", Toast.LENGTH_SHORT).show()
        })
        br.addView(actionBtn("Done", 0xFFFFB300.toInt()) { closeMacroLayer(true) })
        body.addView(br, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4) })
        body.addView(TextView(this).apply { text = "Syntax: U D L R DF DB UF UB A B C D! AB BC CD AC BD ABC ABCD WAIT | L*30 = hold 30 steps | DF+AC = together in ONE report"; setTextColor(ink3()); textSize = 10f; setPadding(0, dp(6), 0, 0) })
        refCustom()

        bd.alpha = 0f; card.alpha = 0f; card.scaleX = .92f; card.scaleY = .92f
        bd.addView(card); root.addView(bd); macroLayer = bd
        bd.animate().alpha(1f).setDuration(150L).start()
        card.animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(220L).setInterpolator(OvershootInterpolator(1.1f)).start()
    }

    private fun closeMacroLayer(animate: Boolean) {
        var m = macroLayer ?: return
        macroLayer = null
        macro.release()
        if (!animate) { root.removeView(m); return }
        m.animate().alpha(0f).setDuration(140L).withEndAction { root.removeView(m) }.start()
    }

    // ---------------------------------------------------------------- Edit Layout: PUBG-style floating 3D glass HUD box

    private fun showEditBar() {
        hideEditBar()
        hudView?.visibility = View.GONE
        var acc = canvas.theme.acc

        var box = vcol().apply { background = frostedBg(); isClickable = true; setPadding(dp(10), 0, dp(10), dp(10)) }
        elevate(box, 24, 22)

        // Dedicated top drag handle ("===" grip): the ONLY part that moves the box, so dragging sliders never drags it.
        var grip = FrameLayout(this)
        grip.addView(GripView(this).apply { color = withAlpha(acc, 0xE0) }, FrameLayout.LayoutParams(dp(56), dp(16), Gravity.CENTER))
        box.addView(grip, LinearLayout.LayoutParams(-1, dp(28)))
        var dX = 0f; var dY = 0f; var sTx = 0f; var sTy = 0f
        grip.setOnTouchListener { v, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { dX = e.rawX; dY = e.rawY; sTx = box.translationX; sTy = box.translationY; v.parent?.requestDisallowInterceptTouchEvent(true) }
                MotionEvent.ACTION_MOVE -> {
                    var minX = -box.left.toFloat(); var maxX = (root.width - box.right).toFloat()
                    var minY = -box.top.toFloat(); var maxY = (root.height - box.bottom).toFloat()
                    box.translationX = (sTx + e.rawX - dX).coerceIn(minX, maxX); box.translationY = (sTy + e.rawY - dY).coerceIn(minY, maxY)
                }
            }
            true
        }

        // Row 1: Size / Opacity pills (no HorizontalScrollView anywhere, so a finger can slide straight across the bars).
        var size = stepperPill("Size", 50, 180, 100) { v -> canvas.updateSelectedScale(v / 100f) }
        var opacity = stepperPill("Opacity", 20, 100, 94) { v -> canvas.updateSelectedAlpha(v / 100f) }
        editSizeSet = size.second; editOpacitySet = opacity.second
        var r1 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        r1.addView(size.first, LinearLayout.LayoutParams(dp(158), -2).apply { rightMargin = dp(8) })
        r1.addView(opacity.first, LinearLayout.LayoutParams(dp(158), -2))
        box.addView(r1)

        // Row 2: grid, hide, + Keys, undo, reset, cancel, OK
        var r2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        var grid = IconView(this, IconView.GRID).apply { background = pillBg(false, acc, 14); tint = ink() }
        fun refGrid() { grid.tint = if (canvas.gridEnabled) acc else ink(); grid.invalidate() }
        refGrid(); grid.setOnClickListener { canvas.gridEnabled = !canvas.gridEnabled; refGrid() }
        fx(grid, 14)
        r2.addView(grid, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        var hBtn = textPill("Hide") { }
        hBtn.setOnClickListener { hBtn.text = if (canvas.toggleSelectedVisibility()) "Hide" else "Show" }
        editHideBtn = hBtn; r2.addView(hBtn, LinearLayout.LayoutParams(-2, dp(36)).apply { rightMargin = dp(6) })

        var keysBtn = textPill("+ Keys") { toggleKeysMenu() }
        r2.addView(keysBtn, LinearLayout.LayoutParams(-2, dp(36)).apply { rightMargin = dp(6) })

        var undo = IconView(this, IconView.UNDO).apply { background = pillBg(false, 0xFF7AD7FF.toInt(), 14); tint = if (lt()) 0xFF0B6CA8.toInt() else 0xFF7AD7FF.toInt() }
        undo.setOnClickListener { if (canvas.undoLastChange()) onHapticTap() }; fx(undo, 14)

        var reset = IconView(this, IconView.RESET).apply { background = pillBg(false, 0xFFFFB300.toInt(), 14); tint = if (lt()) 0xFFB77700.toInt() else 0xFFFFB300.toInt() }
        reset.setOnClickListener { canvas.resetCurrentLayoutDefaults() }; fx(reset, 14)
        r2.addView(reset, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })
        r2.addView(undo, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        var cancel = IconView(this, IconView.CLOSE).apply { background = pillBg(false, 0xFFFF3B30.toInt(), 14); tint = if (lt()) 0xFFC62828.toInt() else 0xFFFF6B60.toInt() }
        cancel.setOnClickListener { canvas.cancelEditChanges(); hideEditBar() }; fx(cancel, 14)
        r2.addView(cancel, LinearLayout.LayoutParams(dp(36), dp(36)).apply { rightMargin = dp(6) })

        var ok = IconView(this, IconView.CHECK).apply { background = pillBg(true, 0xFF00C853.toInt(), 14); tint = Color.WHITE }
        ok.setOnClickListener { canvas.saveEditChanges(); hideEditBar() }; fx(ok, 14)
        r2.addView(ok, LinearLayout.LayoutParams(dp(40), dp(36)))
        box.addView(r2, LinearLayout.LayoutParams(-2, -2).apply { topMargin = dp(8) })

        // Row 3 (hidden until "+ Keys" is tapped): AC, BD, ABC, ABCD toggles.
        var keys = vcol().apply { visibility = View.GONE; setPadding(dp(6), dp(6), dp(6), dp(6)); background = insetBg(14) }
        keys.addView(TextView(this).apply { text = "Extra keys"; setTextColor(ink2()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(2), 0, 0, dp(2)) })
        var ac = toggle({ if (canvas.showAc) "AC: ON" else "AC: OFF" }, { canvas.showAc }) { canvas.showAc = !canvas.showAc; prefs.edit().putBoolean("show_ac", canvas.showAc).apply() }
        var bd = toggle({ if (canvas.showBd) "BD: ON" else "BD: OFF" }, { canvas.showBd }) { canvas.showBd = !canvas.showBd; prefs.edit().putBoolean("show_bd", canvas.showBd).apply() }
        var abc = toggle({ if (canvas.showAbcButton) "ABC: ON" else "ABC: OFF" }, { canvas.showAbcButton }) {
            var now = !canvas.showAbcButton
            prefs.edit().putInt("abc_${gameId.ifEmpty { "none" }}", if (now) 1 else 0).apply(); canvas.showAbcButton = now
        }
        var abcd = toggle({ if (canvas.showAbcd) "ABCD: ON" else "ABCD: OFF" }, { canvas.showAbcd }) { canvas.showAbcd = !canvas.showAbcd; prefs.edit().putBoolean("show_abcd", canvas.showAbcd).apply() }
        keys.addView(rowOf(ac, bd)); keys.addView(rowOf(abc, abcd))
        box.addView(keys, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8) })
        keysMenu = keys

        box.alpha = 0f
        root.addView(box, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.CENTER })
        box.animate().alpha(1f).setDuration(180L).start()
        editBar = box
        canvas.getSelectedControl()?.let { onEditSelectionChanged(it) }
    }

    private fun hideEditBar() {
        editBar?.let { root.removeView(it) }; editBar = null; keysMenu = null
        editSizeSet = null; editOpacitySet = null; editHideBtn = null
        hudView?.visibility = View.VISIBLE
    }

    /** "+ Keys" expands / collapses the AC, BD, ABC, ABCD toggles inside the floating box. */
    private fun toggleKeysMenu() {
        var k = keysMenu ?: return
        k.visibility = if (k.visibility == View.VISIBLE) View.GONE else View.VISIBLE
    }

    /** "Size [ - 100% + ]" capsule: tap -/+ for 5% steps, or slide a finger straight across the progress bar (or drag the %). */
    private fun stepperPill(name: String, min: Int, max: Int, start: Int, onValue: (Int) -> Unit): Pair<View, (Int) -> Unit> {
        var tint = canvas.theme.acc
        var cur = start
        var box = vcol().apply { setPadding(dp(8), dp(5), dp(8), dp(4)); background = pillBg(false, tint, 14) }
        var row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        var lbl = TextView(this).apply { text = name; setTextColor(ink2()); textSize = 10.5f; typeface = Typeface.DEFAULT_BOLD }
        var minus = TextView(this).apply { text = "-"; setTextColor(ink()); textSize = 17f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; background = bg(wash(0x22), wash(0x33), 10f) }
        var value = TextView(this).apply { text = "$cur%"; setTextColor(ink()); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER }
        var plus = TextView(this).apply { text = "+"; setTextColor(ink()); textSize = 17f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; background = bg(wash(0x22), wash(0x33), 10f) }
        var neon = NeonBar(this).apply { color = tint; trackColor = wash(0x33) }
        fun frac() = (cur - min).toFloat() / (max - min).toFloat()
        fun setValue(v: Int, notify: Boolean) {
            var nv = v.coerceIn(min, max); cur = nv; value.text = "$nv%"; neon.progress = frac(); if (notify) onValue(nv)
        }
        neon.progress = frac()
        minus.setOnClickListener { canvas.pushUndo(); setValue(cur - 5, true); onHapticTap() }
        plus.setOnClickListener { canvas.pushUndo(); setValue(cur + 5, true); onHapticTap() }
        fx(minus, 10); fx(plus, 10)
        row.addView(lbl, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(5) })
        row.addView(minus, LinearLayout.LayoutParams(dp(24), dp(24)))
        row.addView(value, LinearLayout.LayoutParams(0, -2, 1f))
        row.addView(plus, LinearLayout.LayoutParams(dp(24), dp(24)))
        box.addView(row); box.addView(neon, LinearLayout.LayoutParams(-1, dp(22)).apply { topMargin = dp(2) })

        // Progress bar: the finger position IS the value (absolute), smooth and continuous.
        neon.setOnTouchListener { v, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { canvas.pushUndo(); v.parent?.requestDisallowInterceptTouchEvent(true); setValue(min + ((e.x / v.width.toFloat()).coerceIn(0f, 1f) * (max - min) + .5f).toInt(), true) }
                MotionEvent.ACTION_MOVE -> setValue(min + ((e.x / v.width.toFloat()).coerceIn(0f, 1f) * (max - min) + .5f).toInt(), true)
            }
            true
        }
        // Percentage label: relative drag.
        var downX = 0f; var startVal = 0
        value.setOnTouchListener { v, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { canvas.pushUndo(); downX = e.rawX; startVal = cur; v.parent?.requestDisallowInterceptTouchEvent(true) }
                MotionEvent.ACTION_MOVE -> setValue(startVal + ((e.rawX - downX) / dp(3).toFloat()).toInt(), true)
            }
            true
        }
        return Pair(box, { v: Int -> setValue(v, false) })
    }

    private fun textPill(t: String, oc: () -> Unit): TextView = TextView(this).apply {
        text = t; setTextColor(ink()); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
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
        closeMacroLayer(false)
        hid?.cancelDiscovery(); unregisterBtReceiver(); btModalNearbyCol = null; btModalPairedCol = null
        settingsRefresh = null; settingsCard = null
        resumeAfterSettings()
        var m = modal ?: return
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

    // ---- theme-aware palette (light PS5 themes get a frosted-white popup with dark ink, dark themes a deep glass popup)

    private fun lt() = canvas.theme.light
    private fun ink(): Int = if (lt()) 0xFF121826.toInt() else Color.WHITE
    private fun ink2(): Int = if (lt()) 0xFF3D4759.toInt() else 0xFFB0BEC5.toInt()
    private fun ink3(): Int = if (lt()) 0xFF566176.toInt() else 0xFF90A4AE.toInt()
    private fun inkChip(): Int = if (lt()) 0xFF1B2333.toInt() else 0xFFE0E6F0.toInt()
    private fun selTxt(): Int = if (lt()) 0xFF0D1220.toInt() else Color.WHITE
    private fun wash(a: Int): Int = if (lt()) Color.argb(a, 18, 26, 44) else Color.argb(a, 255, 255, 255)
    private fun mixc(a: Int, b: Int, t: Float): Int = Color.rgb(
        (Color.red(a) + (Color.red(b) - Color.red(a)) * t).toInt().coerceIn(0, 255),
        (Color.green(a) + (Color.green(b) - Color.green(a)) * t).toInt().coerceIn(0, 255),
        (Color.blue(a) + (Color.blue(b) - Color.blue(a)) * t).toInt().coerceIn(0, 255))

    private fun withAlpha(col: Int, a: Int) = Color.argb(a, Color.red(col), Color.green(col), Color.blue(col))
    private fun lighten(c: Int, f: Float) = Color.argb(Color.alpha(c), (Color.red(c) + (255 - Color.red(c)) * f).toInt(), (Color.green(c) + (255 - Color.green(c)) * f).toInt(), (Color.blue(c) + (255 - Color.blue(c)) * f).toInt())
    private fun darken(c: Int, f: Float) = Color.argb(Color.alpha(c), (Color.red(c) * (1f - f)).toInt(), (Color.green(c) * (1f - f)).toInt(), (Color.blue(c) * (1f - f)).toInt())

    /** Real elevation (shadow tinted by the theme accent) for the 3D popups and the floating Edit Layout box. */
    private fun elevate(v: View, elevDp: Int, rDp: Int) {
        v.elevation = dp(elevDp).toFloat()
        v.outlineProvider = object : ViewOutlineProvider() {
            override fun getOutline(view: View, outline: Outline) { outline.setRoundRect(0, 0, view.width, view.height, dp(rDp).toFloat()) }
        }
        if (Build.VERSION.SDK_INT >= 28) { v.outlineAmbientShadowColor = darken(canvas.theme.acc, .5f); v.outlineSpotShadowColor = darken(canvas.theme.acc, .35f) }
    }

    /**
     * Layered 3D glass popup: outer neon glow ring -> top-to-bottom theme gradient (accent-tinted) with a glowing neon border
     * -> bright top rim highlight -> thin inner bevel line. Adapts to all 7 themes.
     */
    private fun frostedBg(): Drawable {
        var th = canvas.theme; var acc = th.acc; var light = th.light
        var r = dp(22).toFloat()
        var topC = if (light) mixc(0xFFFFFFFF.toInt(), acc, .12f) else mixc(lighten(th.bg1, .10f), acc, .30f)
        var botC = if (light) mixc(th.bg2, acc, .16f) else mixc(darken(th.bg2, .15f), acc, .12f)
        var glow = GradientDrawable().apply { setColor(Color.TRANSPARENT); cornerRadius = r; setStroke(dp(3), withAlpha(acc, 0x44)) }
        var base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(withAlpha(topC, 0xF4), withAlpha(botC, 0xF4))).apply {
            cornerRadius = r - dp(2); setStroke(dp(2), withAlpha(acc, 0xCC))
        }
        var rim = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(if (light) 0xDDFFFFFF.toInt() else 0x66FFFFFF, 0x00FFFFFF)).apply {
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
        }
        var bevel = GradientDrawable().apply { setColor(Color.TRANSPARENT); cornerRadius = r - dp(5); setStroke(dp(1), if (light) 0x99FFFFFF.toInt() else 0x22FFFFFF) }
        return LayerDrawable(arrayOf<Drawable>(glow, base, rim, bevel)).apply {
            setLayerInset(0, 0, 0, 0, 0); setLayerInset(1, dp(2), dp(2), dp(2), dp(2)); setLayerInset(2, dp(5), dp(5), dp(5), 0); setLayerInset(3, dp(5), dp(5), dp(5), dp(5))
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerGravity(2, Gravity.TOP); setLayerHeight(2, dp(22)) }
        }
    }

    /** Recessed inset section card: darker (or frosted) well with a soft top inner shadow. */
    private fun insetBg(rDp: Int): Drawable {
        var r = dp(rDp).toFloat(); var light = lt()
        var base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(if (light) 0x1A101828 else 0x66000000, if (light) 0x0A101828 else 0x33000000)).apply {
            cornerRadius = r; setStroke(dp(1), if (light) 0x22101828 else 0x22FFFFFF)
        }
        var shade = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(if (light) 0x22000000 else 0x55000000, 0x00000000)).apply {
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
        }
        return LayerDrawable(arrayOf<Drawable>(base, shade)).apply {
            setLayerInset(1, dp(1), dp(1), dp(1), 0)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(10)) }
        }
    }

    /**
     * High-Contrast Recessed 3D Depth for every selected tab / mode / game chip / team slot / toggle:
     * accent tint (22-35%) over a deep dark (or frosted) base, a pressed-in top inner shadow, a bright 2dp neon rim and a bottom neon glow.
     */
    private fun selBg(rDp: Int): Drawable {
        var r = dp(rDp).toFloat(); var acc = canvas.theme.acc; var light = lt()
        var deep = if (light) 0xFFEFF3F8.toInt() else 0xFF0A0E16.toInt()
        var topC = mixc(deep, acc, .35f); var botC = mixc(deep, acc, .22f)
        var base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(topC, botC)).apply { cornerRadius = r; setStroke(dp(2), acc) }
        var inner = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(if (light) 0x40000000 else 0x88000000.toInt(), 0x00000000)).apply {
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
        }
        var glow = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x00000000, withAlpha(acc, 0x99))).apply {
            cornerRadii = floatArrayOf(0f, 0f, 0f, 0f, r, r, r, r)
        }
        return LayerDrawable(arrayOf<Drawable>(base, inner, glow)).apply {
            setLayerInset(1, dp(2), dp(2), dp(2), 0); setLayerInset(2, dp(4), 0, dp(4), dp(2))
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(9)); setLayerGravity(2, Gravity.BOTTOM); setLayerHeight(2, dp(7)) }
        }
    }

    private fun glassRed(): Drawable = LayerDrawable(arrayOf<Drawable>(
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x55FF5252, 0x22FF3B30)).apply { cornerRadius = dp(12).toFloat(); setStroke(dp(1), 0x99FF5252.toInt()) },
        GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(0x30FFFFFF, 0x00FFFFFF)).apply { cornerRadii = floatArrayOf(dp(12).toFloat(), dp(12).toFloat(), dp(12).toFloat(), dp(12).toFloat(), 0f, 0f, 0f, 0f) }
    )).apply { setLayerInset(1, dp(2), dp(2), dp(2), 0); if (Build.VERSION.SDK_INT >= 23) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(10)) } }

    /** Compact popup (never wider than 480dp, nor 94% of the screen) with deep 28dp elevation. */
    private fun glassCard(wDp: Int): FrameLayout {
        var mw = (resources.displayMetrics.widthPixels * .94f).toInt()
        var card = FrameLayout(this)
        card.background = frostedBg(); card.setPadding(dp(14), dp(12), dp(14), dp(14)); card.isClickable = true
        elevate(card, 28, 22)
        card.layoutParams = FrameLayout.LayoutParams(minOf(dp(minOf(wDp, 480)), mw), -2).apply { gravity = Gravity.CENTER; topMargin = dp(10); bottomMargin = dp(10) }
        return card
    }

    private fun vcol() = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
    private fun grabber() = View(this).apply { background = bg(wash(0x55), 0, 4f); layoutParams = LinearLayout.LayoutParams(dp(42), dp(4)).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(8) } }
    private fun title(t: String, sp: Float) = TextView(this).apply { text = t; setTextColor(ink()); textSize = sp; typeface = Typeface.DEFAULT_BOLD; setPadding(0, dp(8), 0, dp(4)) }
    private fun label(t: String) = TextView(this).apply { text = t; setTextColor(ink2()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(2), dp(8), 0, dp(3)) }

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
            var mask = GradientDrawable().apply { setColor(Color.WHITE); cornerRadius = dp(rDp).toFloat() }
            v.foreground = RippleDrawable(ColorStateList.valueOf(withAlpha(canvas.theme.acc, 0x77)), null, mask)
        }
        return v
    }

    private fun chip(l: String, oc: () -> Unit): TextView {
        var tv = TextView(this).apply {
            text = l; textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(12), dp(7), dp(12), dp(7)); setOnClickListener { oc() }
            layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) }
        }
        styleChip(tv, false)
        return fx(tv, 14) as TextView
    }

    private fun onAcc() = if (canvas.theme.light) 0xFFFFFFFF.toInt() else 0xFF0A0D14.toInt()

    private fun styleChip(v: TextView, sel: Boolean) {
        if (sel) { v.setTextColor(selTxt()); v.background = selBg(14) }
        else { v.setTextColor(inkChip()); v.background = pillBg(false, canvas.theme.acc, 14) }
    }

    private fun actionBtn(l: String, col: Int, oc: () -> Unit): TextView {
        var tv = TextView(this).apply {
            text = l; setTextColor(if (lt()) darken(col, .45f) else col); textSize = 12.5f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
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
        var tv = chip("") {}
        fun ref() { tv.text = labelFn(); styleChip(tv, isOn()) }
        tv.setOnClickListener { flip(); ref() }
        ref()
        return tv
    }

    // ---- glossy glass and neon drawables

    /** Glossy glass pill: vertical gradient, thin rim and a top highlight (white raised key on light themes). */
    private fun pillBg(sel: Boolean, tint: Int, rDp: Int): Drawable {
        var r = dp(rDp).toFloat(); var light = lt()
        var cols = if (sel) intArrayOf(lighten(tint, .3f), tint) else if (light) intArrayOf(0xF2FFFFFF.toInt(), 0xCCE6EBF4.toInt()) else intArrayOf(0x3AFFFFFF, 0x14FFFFFF)
        var stroke = if (sel) withAlpha(lighten(tint, .45f), 0xDD) else if (light) 0x55202A40 else 0x44FFFFFF
        var base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, cols).apply { cornerRadius = r; setStroke(dp(1), stroke) }
        var hi = if (sel) 0x55FFFFFF else if (light) 0xB0FFFFFF.toInt() else 0x30FFFFFF
        var gloss = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(hi, 0x00FFFFFF)).apply {
            cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f)
        }
        return LayerDrawable(arrayOf<Drawable>(base, gloss)).apply {
            setLayerInset(1, dp(2), dp(2), dp(2), 0)
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerGravity(1, Gravity.TOP); setLayerHeight(1, dp(12)) }
        }
    }

    /** Self-colored theme selector: its own background, neon border (with glow ring when selected) and text color. */
    private fun themeBtnBg(t: GamepadTheme, sel: Boolean): Drawable {
        var base = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(lighten(t.btnBg, .08f), t.btnBg)).apply {
            cornerRadius = dp(14).toFloat()
            setStroke(dp(if (sel) 2 else 1), if (sel) t.btnStroke else withAlpha(t.btnStroke, 0x99))
        }
        if (!sel) return base
        var glow = GradientDrawable().apply { setColor(Color.TRANSPARENT); cornerRadius = dp(16).toFloat(); setStroke(dp(4), withAlpha(t.btnStroke, 0x55)) }
        return LayerDrawable(arrayOf<Drawable>(glow, base)).apply { setLayerInset(1, dp(3), dp(3), dp(3), dp(3)) }
    }

    private fun sliderTrack(): Drawable {
        var acc = canvas.theme.acc; var h = dp(8); var gh = dp(14)
        var back = GradientDrawable().apply { setColor(wash(0x33)); cornerRadius = h / 2f; setStroke(dp(1), wash(0x44)) }
        var glow = GradientDrawable().apply { setColor(withAlpha(acc, 0x44)); cornerRadius = gh / 2f }
        var fill = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(darken(acc, .25f), acc, lighten(acc, .35f))).apply { cornerRadius = h / 2f }
        var fillStack = LayerDrawable(arrayOf<Drawable>(glow, fill)).apply {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { setLayerHeight(0, gh); setLayerHeight(1, h); setLayerGravity(0, Gravity.CENTER_VERTICAL); setLayerGravity(1, Gravity.CENTER_VERTICAL) }
        }
        var clip = ClipDrawable(fillStack, Gravity.START, ClipDrawable.HORIZONTAL)
        var ld = LayerDrawable(arrayOf<Drawable>(back, clip))
        ld.setId(0, android.R.id.background); ld.setId(1, android.R.id.progress)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) { ld.setLayerHeight(0, h); ld.setLayerGravity(0, Gravity.CENTER_VERTICAL); ld.setLayerHeight(1, gh); ld.setLayerGravity(1, Gravity.CENTER_VERTICAL) }
        return ld
    }

    private fun sliderThumb(): Drawable {
        var acc = canvas.theme.acc; var big = dp(26); var inner = dp(18)
        var halo = GradientDrawable().apply { shape = GradientDrawable.OVAL; setColor(withAlpha(acc, 0x55)); setSize(big, big) }
        var knob = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(Color.WHITE, lighten(acc, .55f))).apply { shape = GradientDrawable.OVAL; setStroke(dp(2), acc); setSize(inner, inner) }
        return LayerDrawable(arrayOf<Drawable>(halo, knob)).apply { setLayerInset(1, dp(4), dp(4), dp(4), dp(4)) }
    }

    /** PUBG / COD style slider: thick glossy track, glowing neon fill, glowing thumb and a live percentage badge. */
    private fun neonSlider(lbl: String, min: Int, max: Int, cur: Int, onChange: (Int, Boolean) -> Unit): LinearLayout {
        var acc = canvas.theme.acc
        var box = vcol().apply { setPadding(dp(2), dp(8), dp(2), 0) }
        var top = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        var tv = TextView(this).apply { text = lbl; setTextColor(inkChip()); textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD }
        var badge = TextView(this).apply {
            text = "$cur%"; setTextColor(onAcc()); textSize = 11f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            setPadding(dp(9), dp(2), dp(9), dp(2)); minWidth = dp(48); background = pillBg(true, acc, 10)
        }
        top.addView(tv, LinearLayout.LayoutParams(0, -2, 1f)); top.addView(badge, LinearLayout.LayoutParams(-2, -2))
        var sb = SeekBar(this).apply {
            this.max = max - min; progress = (cur - min).coerceIn(0, max - min)
            progressDrawable = sliderTrack(); thumb = sliderThumb(); splitTrack = false
            setPadding(dp(13), dp(6), dp(13), dp(6))
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, u: Boolean) { var v = p + min; badge.text = "$v%"; onChange(v, u) }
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

/** Dedicated drag handle ("===" grip) at the top of the floating Edit Layout box. */
class GripView(ctx: Context) : View(ctx) {
    var color = Color.WHITE
    private var p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND }
    override fun onDraw(c: Canvas) {
        var w = width.toFloat(); var h = height.toFloat(); var u = resources.displayMetrics.density
        p.color = color; p.strokeWidth = 2.6f * u
        for (i in -1..1) { var y = h / 2f + i * 4.2f * u; c.drawLine(2f * u, y, w - 2f * u, y, p) }
    }
}

/** Neon progress bar under the Edit Layout stepper capsules; a tall touch area with a thin glowing track and a knob. */
class NeonBar(ctx: Context) : View(ctx) {
    var color = Color.CYAN
    var trackColor = 0x33FFFFFF
    var progress = 0f
        set(v) { field = v.coerceIn(0f, 1f); invalidate() }
    private var p = Paint(Paint.ANTI_ALIAS_FLAG)
    private var rf = RectF()
    override fun onDraw(c: Canvas) {
        var u = resources.displayMetrics.density
        var w = width.toFloat(); var h = height.toFloat(); var th = minOf(h, 5f * u); var cy = h / 2f; var r = th / 2f
        p.color = trackColor; rf.set(0f, cy - r, w, cy + r); c.drawRoundRect(rf, r, r, p)
        var fw = (w * progress).coerceAtLeast(th)
        p.color = Color.argb(0x55, Color.red(color), Color.green(color), Color.blue(color)); rf.set(0f, cy - r * 1.7f, fw, cy + r * 1.7f); c.drawRoundRect(rf, r * 2f, r * 2f, p)
        p.color = color; rf.set(0f, cy - r, fw, cy + r); c.drawRoundRect(rf, r, r, p)
        p.color = Color.WHITE; c.drawCircle(fw.coerceIn(r * 2f, w - r * 2f), cy, r * 2.1f, p)
        p.color = color; c.drawCircle(fw.coerceIn(r * 2f, w - r * 2f), cy, r * 1.2f, p)
    }
}

/** Crisp vector toolbar icons (grid, reset, close, check, undo) drawn with paths. */
class IconView(ctx: Context, private val kind: Int) : View(ctx) {
    var tint = Color.WHITE
    private var p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
    private var path = Path()
    private var rf = RectF()
    override fun onDraw(c: Canvas) {
        var cx = width / 2f; var cy = height / 2f; var u = minOf(width, height) / 24f
        p.color = tint; p.strokeWidth = 2.1f * u
        path.reset()
        when (kind) {
            GRID -> {
                rf.set(cx - 6.5f * u, cy - 6.5f * u, cx + 6.5f * u, cy + 6.5f * u); c.drawRoundRect(rf, 2f * u, 2f * u, p)
                path.moveTo(cx, cy - 6.5f * u); path.lineTo(cx, cy + 6.5f * u); path.moveTo(cx - 6.5f * u, cy); path.lineTo(cx + 6.5f * u, cy); c.drawPath(path, p)
            }
            RESET -> {
                var r = 6.5f * u; rf.set(cx - r, cy - r, cx + r, cy + r)
                c.drawArc(rf, -40f, 290f, false, p)
                var th = Math.toRadians(250.0); var ex = cx + r * Math.cos(th).toFloat(); var ey = cy + r * Math.sin(th).toFloat()
                var tx = -Math.sin(th).toFloat(); var ty = Math.cos(th).toFloat(); var nx = Math.cos(th).toFloat(); var ny = Math.sin(th).toFloat()
                path.moveTo(ex - tx * 3.4f * u + nx * 3f * u, ey - ty * 3.4f * u + ny * 3f * u); path.lineTo(ex, ey); path.lineTo(ex - tx * 3.4f * u - nx * 3f * u, ey - ty * 3.4f * u - ny * 3f * u)
                c.drawPath(path, p)
            }
            CLOSE -> {
                path.moveTo(cx - 5.5f * u, cy - 5.5f * u); path.lineTo(cx + 5.5f * u, cy + 5.5f * u); path.moveTo(cx + 5.5f * u, cy - 5.5f * u); path.lineTo(cx - 5.5f * u, cy + 5.5f * u); c.drawPath(path, p)
            }
            UNDO -> {
                path.moveTo(cx - 6.5f * u, cy - 3f * u); path.cubicTo(cx - 1f * u, cy - 7.5f * u, cx + 7f * u, cy - 3.5f * u, cx + 5f * u, cy + 4.5f * u); c.drawPath(path, p)
                path.reset(); path.moveTo(cx - 2.2f * u, cy - 7f * u); path.lineTo(cx - 6.5f * u, cy - 3f * u); path.lineTo(cx - 2f * u, cy + .8f * u); c.drawPath(path, p)
            }
            else -> {
                p.strokeWidth = 2.6f * u
                path.moveTo(cx - 6f * u, cy + .5f * u); path.lineTo(cx - 1.8f * u, cy + 4.8f * u); path.lineTo(cx + 6.5f * u, cy - 5f * u); c.drawPath(path, p)
            }
        }
    }
    companion object { const val GRID = 0; const val RESET = 1; const val CLOSE = 2; const val CHECK = 3; const val UNDO = 4 }
}
'''

if __name__ == "__main__":
    clean_old()
    write("res/values/strings.xml", STRINGS)
    write("res/drawable/ic_launcher_foreground.xml", IC_FG)
    write("res/drawable/ic_bt_notif.xml", IC_NOTIF)
    write("res/mipmap-anydpi-v26/ic_launcher.xml", IC_ANY)
    write("res/mipmap-anydpi-v26/ic_launcher_round.xml", IC_ANY)
    write("java/com/neonpad/gamepad/BluetoothHidService.kt", BT_SERVICE_KT)
    write("java/com/neonpad/gamepad/MacroEngine.kt", MACRO_KT)
    write("java/com/neonpad/gamepad/GamepadCanvasView.kt", CANVAS_KT)
    write("java/com/neonpad/gamepad/MainActivity.kt", MAIN_KT)
    print("TV GAMEPAD update complete: 4 Kotlin files + icon resources written.")
