#!/usr/bin/env python3
from pathlib import Path

BASE = Path("app/src/main")
JAVA_DIR = BASE / "java/com/neonpad/gamepad"
RES_DIR = BASE / "res"

def write_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.lstrip("\n"), encoding="ascii")
    print("Wrote", path)

def clean_old():
    if JAVA_DIR.exists():
        for f in JAVA_DIR.glob("*.kt"): f.unlink()
    if RES_DIR.exists():
        for d in RES_DIR.iterdir():
            if d.is_dir() and (d.name.startswith("drawable") or d.name.startswith("mipmap")):
                for f in d.glob("ic_launcher*"): f.unlink()
        for vd in RES_DIR.glob("values*"):
            for fn in ("styles.xml", "themes.xml"):
                fp = vd / fn
                if fp.exists():
                    t = fp.read_text(encoding="utf-8", errors="ignore")
                    if "windowKeepScreenOn" in t:
                        fp.write_text(t.replace("windowKeepScreenOn", "android:keepScreenOn"), encoding="utf-8")

STRINGS_XML = r'''<?xml version="1.0" encoding="utf-8"?>
<resources><string name="app_name">TV GAMEPAD</string></resources>
'''

IC_FG_XML = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <group android:pivotX="54" android:pivotY="51" android:scaleX="1.16" android:scaleY="1.16">
        <!-- Rabbit-ear antennas -->
        <path android:strokeColor="#9FB0C9" android:strokeWidth="2.4" android:strokeLineCap="round" android:pathData="M51,31L37,20 M57,31L71,20"/>
        <path android:fillColor="#DCE4EE" android:pathData="M37,17.8A2.2,2.2 0 1,1 36.9,17.8Z M71,17.8A2.2,2.2 0 1,1 70.9,17.8Z"/>
        <path android:fillColor="#3A4760" android:pathData="M45,30Q54,26 63,30L63,33L45,33Z"/>
        <!-- Retro TV bottom stand -->
        <path android:fillColor="#263147" android:pathData="M48,66L60,66L62,72L46,72Z"/>
        <path android:fillColor="#364461" android:pathData="M34,71L74,71Q76,71 76,73Q76,75 74,75L34,75Q32,75 32,73Q32,71 34,71Z"/>
        <path android:fillColor="#596B8C" android:pathData="M36,71.4L72,71.4L72,72.4L36,72.4Z"/>
        <!-- Retro TV cabinet -->
        <path android:fillColor="#1A2233" android:strokeColor="#5A6C8F" android:strokeWidth="1.6" android:pathData="M28,31L80,31Q84,31 84,35L84,63Q84,67 80,67L28,67Q24,67 24,63L24,35Q24,31 28,31Z"/>
        <path android:fillColor="#101521" android:pathData="M29,34L79,34Q81,34 81,36L81,62Q81,64 79,64L29,64Q27,64 27,62L27,36Q27,34 29,34Z"/>
        <!-- Low-poly orange, gold, crimson, teal mosaic screen -->
        <path android:fillColor="#D32F2F" android:pathData="M28,35L46,35L38,47Z"/>
        <path android:fillColor="#FF6D00" android:pathData="M28,35L38,47L28,50Z"/>
        <path android:fillColor="#FFD166" android:pathData="M46,35L55,44L38,47Z"/>
        <path android:fillColor="#FF8F00" android:pathData="M46,35L64,35L55,44Z"/>
        <path android:fillColor="#00BFA5" android:pathData="M64,35L80,35L70,47Z"/>
        <path android:fillColor="#00897B" android:pathData="M64,35L70,47L55,44Z"/>
        <path android:fillColor="#B71C1C" android:pathData="M80,35L80,50L70,47Z"/>
        <path android:fillColor="#FFB300" android:pathData="M28,50L38,47L42,63L28,63Z"/>
        <path android:fillColor="#00BFA5" android:pathData="M38,47L55,44L48,63L42,63Z"/>
        <path android:fillColor="#E53935" android:pathData="M55,44L70,47L60,63L48,63Z"/>
        <path android:fillColor="#FF6D00" android:pathData="M70,47L80,50L80,63L60,63Z"/>
        <path android:fillColor="#FFD166" android:pathData="M55,44L61,53L48,63Z"/>
        <path android:fillColor="#26A69A" android:pathData="M70,47L61,53L60,63Z"/>
        <path android:strokeColor="#33FFFFFF" android:strokeWidth="0.6" android:pathData="M28,50L38,47L55,44L70,47L80,50 M46,35L38,47 M46,35L55,44 M64,35L55,44 M64,35L70,47 M38,47L42,63 M55,44L48,63 M70,47L60,63"/>
        <!-- White gamepad shadow and body -->
        <path android:fillColor="#55000000" android:pathData="M36,56L72,56Q81,56 84,67L85,78Q85,85 78,85Q72,85 68,75L40,75Q36,85 30,85Q23,85 23,78L24,67Q27,56 36,56Z"/>
        <path android:fillColor="#F5F8FC" android:strokeColor="#CFD9E6" android:strokeWidth="1.0" android:pathData="M36,54L72,54Q80,54 83,65L84,76Q84,83 77,83Q71,83 67,73L41,73Q37,83 31,83Q24,83 24,76L25,65Q28,54 36,54Z"/>
        <path android:fillColor="#E1E8F2" android:pathData="M25,73L41,73Q37,82 31,82Q25,82 25,76Z M67,73L83,73L83,76Q83,82 77,82Q71,82 67,73Z"/>
        <!-- D-Pad, Teal Play Button, Face Dots -->
        <path android:fillColor="#1C2536" android:pathData="M36,59L40,59L40,62L43,62L43,66L40,66L40,69L36,69L36,66L33,66L33,62L36,62Z"/>
        <path android:fillColor="#00BFA5" android:strokeColor="#00897B" android:strokeWidth="0.9" android:pathData="M54,58.5A5.5,5.5 0 1,1 53.9,58.5Z"/>
        <path android:fillColor="#FFFFFF" android:pathData="M52.3,61.3L57.5,64.0L52.3,66.7Z"/>
        <path android:fillColor="#1C2536" android:pathData="M70,58.2A1.8,1.8 0 1,1 69.9,58.2Z M74,62.2A1.8,1.8 0 1,1 73.9,62.2Z"/>
        <path android:fillColor="#00BFA5" android:pathData="M70,66.2A1.8,1.8 0 1,1 69.9,66.2Z"/>
        <path android:fillColor="#FF6D00" android:pathData="M66,62.2A1.8,1.8 0 1,1 65.9,62.2Z"/>
    </group>
</vector>
'''

IC_NOTIF_XML = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:fillColor="#FFFFFF" android:pathData="M17.71,7.71L12,2h-1v7.59L6.41,5L5,6.41L10.59,12L5,17.59L6.41,19L11,14.41V22h1l5.71,-5.71l-4.3,-4.29L17.71,7.71zM13,5.83l1.88,1.88L13,9.59V5.83zM14.88,16.29L13,18.17v-3.76L14.88,16.29z"/>
</vector>
'''

MIPMAP_XML = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/transparent"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
'''

BT_SERVICE_KT = r'''package com.neonpad.gamepad

import android.Manifest
import android.app.*
import android.bluetooth.*
import android.content.*
import android.content.pm.PackageManager
import android.os.*
import java.util.concurrent.Executors

class BluetoothHidService : Service() {
    companion object {
        const val PREFS = "tv_gamepad_prefs_v12"
        const val KEY_LAST_ADDR = "last_bt_addr"
        const val CHANNEL_ID = "tv_gamepad_hid_ch"
        const val NOTIF_ID = 4102
        const val STATE_DISCONNECTED = 0
        const val STATE_CONNECTING = 1
        const val STATE_CONNECTED = 2
        const val BTN_A = 0x0001
        const val BTN_B = 0x0002
        const val BTN_C = 0x0008
        const val BTN_D = 0x0010
        const val BTN_L1 = 0x0040
        const val BTN_R1 = 0x0080
        const val BTN_L2 = 0x0100
        const val BTN_R2 = 0x0200
        const val BTN_SELECT = 0x0400
        const val BTN_START = 0x0800
        const val BTN_BACK = 0x1000
        const val HAT_NEUTRAL = 8
        const val KEY_SPACE = 0x2C
        var instance: BluetoothHidService? = null

        val HID_DESC: ByteArray = byteArrayOf(
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x05.toByte(), 0xA1.toByte(), 0x01.toByte(), 0x85.toByte(), 0x01.toByte(),
            0x05.toByte(), 0x09.toByte(), 0x19.toByte(), 0x01.toByte(), 0x29.toByte(), 0x10.toByte(), 0x15.toByte(), 0x00.toByte(),
            0x25.toByte(), 0x01.toByte(), 0x75.toByte(), 0x01.toByte(), 0x95.toByte(), 0x10.toByte(), 0x81.toByte(), 0x02.toByte(),
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x39.toByte(), 0x15.toByte(), 0x00.toByte(), 0x25.toByte(), 0x07.toByte(),
            0x35.toByte(), 0x00.toByte(), 0x46.toByte(), 0x3B.toByte(), 0x01.toByte(), 0x65.toByte(), 0x14.toByte(), 0x75.toByte(),
            0x04.toByte(), 0x95.toByte(), 0x01.toByte(), 0x81.toByte(), 0x42.toByte(), 0x75.toByte(), 0x04.toByte(), 0x95.toByte(),
            0x01.toByte(), 0x81.toByte(), 0x01.toByte(), 0x09.toByte(), 0x30.toByte(), 0x09.toByte(), 0x31.toByte(), 0x09.toByte(),
            0x32.toByte(), 0x15.toByte(), 0x81.toByte(), 0x25.toByte(), 0x7F.toByte(), 0x75.toByte(), 0x08.toByte(), 0x95.toByte(),
            0x03.toByte(), 0x81.toByte(), 0x02.toByte(), 0xC0.toByte(),
            0x05.toByte(), 0x0C.toByte(), 0x09.toByte(), 0x01.toByte(), 0xA1.toByte(), 0x01.toByte(), 0x85.toByte(), 0x02.toByte(),
            0x19.toByte(), 0x00.toByte(), 0x2A.toByte(), 0xFF.toByte(), 0x03.toByte(), 0x15.toByte(), 0x00.toByte(), 0x26.toByte(),
            0xFF.toByte(), 0x03.toByte(), 0x75.toByte(), 0x10.toByte(), 0x95.toByte(), 0x01.toByte(), 0x81.toByte(), 0x00.toByte(), 0xC0.toByte(),
            0x05.toByte(), 0x01.toByte(), 0x09.toByte(), 0x06.toByte(), 0xA1.toByte(), 0x01.toByte(), 0x85.toByte(), 0x03.toByte(),
            0x05.toByte(), 0x07.toByte(), 0x19.toByte(), 0xE0.toByte(), 0x29.toByte(), 0xE7.toByte(), 0x15.toByte(), 0x00.toByte(),
            0x25.toByte(), 0x01.toByte(), 0x75.toByte(), 0x01.toByte(), 0x95.toByte(), 0x08.toByte(), 0x81.toByte(), 0x02.toByte(),
            0x75.toByte(), 0x08.toByte(), 0x95.toByte(), 0x01.toByte(), 0x81.toByte(), 0x01.toByte(), 0x19.toByte(), 0x00.toByte(),
            0x29.toByte(), 0x65.toByte(), 0x15.toByte(), 0x00.toByte(), 0x25.toByte(), 0x65.toByte(), 0x75.toByte(), 0x08.toByte(),
            0x95.toByte(), 0x06.toByte(), 0x81.toByte(), 0x00.toByte(), 0xC0.toByte()
        )
    }

    interface Listener { fun onHidStateChanged(state: Int, deviceName: String?) }
    inner class LocalBinder : Binder() { fun getService() = this@BluetoothHidService }

    private val binder = LocalBinder()
    private val mainHandler = Handler(Looper.getMainLooper())
    private val executor = Executors.newSingleThreadExecutor()
    private var btAdapter: BluetoothAdapter? = null
    private var hidDevice: BluetoothHidDevice? = null
    private var connectedDevice: BluetoothDevice? = null
    private var appRegistered = false
    private var autoReconnectTried = false
    var connState = STATE_DISCONNECTED; private set
    var listener: Listener? = null

    private val gpBuf = ByteArray(6)
    private val ccBuf = ByteArray(2)
    private val kbBuf = ByteArray(8)

    fun hasBtConnectPerm(): Boolean = if (Build.VERSION.SDK_INT >= 31) {
        checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED
    } else true

    private val profileListener = object : BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile: Int, proxy: BluetoothProfile) {
            if (profile == BluetoothProfile.HID_DEVICE && proxy is BluetoothHidDevice) {
                hidDevice = proxy
                registerHidApp()
            }
        }
        override fun onServiceDisconnected(profile: Int) {
            if (profile == BluetoothProfile.HID_DEVICE) {
                hidDevice = null; appRegistered = false; connectedDevice = null
                notifyState(STATE_DISCONNECTED, null)
            }
        }
    }

    private val hidCallback = object : BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            appRegistered = registered
            if (registered && hasBtConnectPerm()) {
                if (pluggedDevice != null) {
                    try { hidDevice?.connect(pluggedDevice) } catch (_: SecurityException) {}
                } else if (!autoReconnectTried) {
                    autoReconnectTried = true; reconnectLastDevice()
                }
            } else if (!registered) {
                connectedDevice = null; notifyState(STATE_DISCONNECTED, null)
            }
        }
        override fun onConnectionStateChanged(device: BluetoothDevice?, state: Int) {
            when (state) {
                BluetoothProfile.STATE_CONNECTED -> {
                    connectedDevice = device
                    device?.let { getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY_LAST_ADDR, it.address).apply() }
                    sendNeutralAll()
                    notifyState(STATE_CONNECTED, safeName(device))
                }
                BluetoothProfile.STATE_CONNECTING -> notifyState(STATE_CONNECTING, safeName(device))
                else -> if (device == null || device.address == connectedDevice?.address) {
                    connectedDevice = null; notifyState(STATE_DISCONNECTED, null)
                }
            }
        }
    }

    private fun safeName(d: BluetoothDevice?): String? = if (d == null || !hasBtConnectPerm()) null else try { d.name ?: d.address } catch (_: SecurityException) { null }
    private fun notifyState(s: Int, n: String?) { connState = s; mainHandler.post { listener?.onHidStateChanged(s, n) } }

    override fun onCreate() {
        super.onCreate(); instance = this
        btAdapter = (getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter
        startForegroundSafe(); initHidProfile()
    }
    override fun onStartCommand(i: Intent?, f: Int, sid: Int): Int { startForegroundSafe(); initHidProfile(); return START_STICKY }
    override fun onBind(i: Intent?): IBinder = binder
    override fun onDestroy() { instance = null; unregisterAndClose(); super.onDestroy() }

    private fun startForegroundSafe() {
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (Build.VERSION.SDK_INT >= 26) nm.createNotificationChannel(NotificationChannel(CHANNEL_ID, "TV GAMEPAD", NotificationManager.IMPORTANCE_LOW))
        val pi = PendingIntent.getActivity(this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
        @Suppress("DEPRECATION")
        val b = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL_ID) else Notification.Builder(this)
        val n = b.setContentTitle("TV GAMEPAD").setContentText("Bluetooth HID Ready").setSmallIcon(R.drawable.ic_bt_notif).setContentIntent(pi).setOngoing(true).build()
        try { startForeground(NOTIF_ID, n) } catch (_: Throwable) {}
    }

    fun initHidProfile() {
        val ad = btAdapter ?: return
        if (!hasBtConnectPerm()) return
        if (hidDevice == null) { try { ad.getProfileProxy(this, profileListener, BluetoothProfile.HID_DEVICE) } catch (_: SecurityException) {} }
        else if (!appRegistered) registerHidApp()
    }

    private fun registerHidApp() {
        val hid = hidDevice ?: return
        if (!hasBtConnectPerm()) return
        val sdp = BluetoothHidDeviceAppSdpSettings("TV GAMEPAD", "Bluetooth HID Pro Gamepad", "NeonPad", BluetoothHidDevice.SUBCLASS2_GAMEPAD, HID_DESC)
        try { hid.registerApp(sdp, null, null, executor, hidCallback) } catch (_: SecurityException) {}
    }

    fun getBondedDevices(): List<BluetoothDevice> = if (!hasBtConnectPerm()) emptyList() else try { btAdapter?.bondedDevices?.toList() ?: emptyList() } catch (_: SecurityException) { emptyList() }
    fun getLastDeviceAddress(): String? = getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY_LAST_ADDR, null)
    fun reconnectLastDevice(): Boolean {
        val a = getLastDeviceAddress() ?: return false
        val d = getBondedDevices().firstOrNull { it.address == a } ?: return false
        return connectDevice(d)
    }

    fun connectDevice(d: BluetoothDevice): Boolean {
        val hid = hidDevice ?: run { initHidProfile(); return false }
        if (!hasBtConnectPerm()) return false
        return try {
            getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY_LAST_ADDR, d.address).apply()
            notifyState(STATE_CONNECTING, safeName(d))
            hid.connect(d)
        } catch (_: SecurityException) { notifyState(STATE_DISCONNECTED, null); false }
    }

    fun sendGamepad(buttons: Int, hat: Int, x: Int, y: Int, z: Int = 0) {
        val hid = hidDevice ?: return; val dev = connectedDevice ?: return
        if (!hasBtConnectPerm()) return
        val h = if (hat in 0..7) hat else HAT_NEUTRAL
        gpBuf[0] = (buttons and 0xFF).toByte(); gpBuf[1] = ((buttons ushr 8) and 0xFF).toByte()
        gpBuf[2] = (h and 0x0F).toByte()
        gpBuf[3] = x.coerceIn(-127, 127).toByte(); gpBuf[4] = y.coerceIn(-127, 127).toByte(); gpBuf[5] = z.coerceIn(-127, 127).toByte()
        try { hid.sendReport(dev, 1, gpBuf) } catch (_: SecurityException) {}
    }

    fun sendConsumerBack(pressed: Boolean) {
        val hid = hidDevice ?: return; val dev = connectedDevice ?: return
        if (!hasBtConnectPerm()) return
        ccBuf[0] = if (pressed) 0x24.toByte() else 0x00.toByte()
        ccBuf[1] = if (pressed) 0x02.toByte() else 0x00.toByte()
        try { hid.sendReport(dev, 2, ccBuf) } catch (_: SecurityException) {}
    }

    fun sendKeyboardKey(hidKey: Int, pressed: Boolean) {
        val hid = hidDevice ?: return; val dev = connectedDevice ?: return
        if (!hasBtConnectPerm()) return
        for (i in 0 until 8) kbBuf[i] = 0x00.toByte()
        if (pressed) kbBuf[2] = hidKey.toByte()
        try { hid.sendReport(dev, 3, kbBuf) } catch (_: SecurityException) {}
    }

    fun sendNeutralAll() {
        sendGamepad(0, HAT_NEUTRAL, 0, 0, 0); sendConsumerBack(false); sendKeyboardKey(0, false)
    }

    private fun unregisterAndClose() {
        sendNeutralAll()
        if (hasBtConnectPerm()) {
            try {
                connectedDevice?.let { hidDevice?.disconnect(it) }
                if (appRegistered) hidDevice?.unregisterApp()
                hidDevice?.let { btAdapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE, it) }
            } catch (_: SecurityException) {}
        }
        connectedDevice = null; appRegistered = false; hidDevice = null; notifyState(STATE_DISCONNECTED, null)
    }

    fun shutdownCleanly() {
        unregisterAndClose()
        try { stopForeground(STOP_FOREGROUND_REMOVE) } catch (_: Throwable) {}
        stopSelf()
    }
}
'''

MACRO_ENGINE_KT = r'''package com.neonpad.gamepad

import android.os.Handler

object MacroEngine {
    data class Step(val hat: Int, val buttons: Int)
    data class FighterMoves(val sp1: String, val sp2: String, val sp3: String)
    data class GameSpec(val id: String, val label: String, val spLabels: List<String>, val hasAbc: Boolean, val fighters: List<String>)

    val GAMES = listOf(
        GameSpec("97", "'97", listOf("DM", "SDM"), false, listOf("KYO","BEN","DAI","TER","AND","JOE","RYO","ROB","YUR","ATH","KEN","CHI","LEO","RAL","CLK","MAI","KNG","CHR","SHR","YSH","KIM","CHA","CHO","YAM","MRY","BIL","IOR","SHN","O-IO","O-LE","O-CH","O-SH","O-YS","ORO")),
        GameSpec("98", "'98", listOf("DM", "SDM"), false, listOf("KYO","BEN","DAI","TER","AND","JOE","RYO","ROB","YUR","ATH","KEN","CHI","LEO","RAL","CLK","MAI","KNG","CHR","SHR","YSH","KIM","CHA","CHO","YAM","MRY","BIL","IOR","MAT","VIC","HEI","TAK","SAI","LUC","BRI","O-CH","O-SH","O-YS","RUG","O-RU")),
        GameSpec("99", "'99", listOf("DM", "SDM"), false, listOf("K-P","MAX","BEN","SHN","KYO","IOR","TER","AND","JOE","MAI","RYO","ROB","YUR","TAK","ATH","KEN","BAO","CHI","LEO","RAL","CLK","WHP","KNG","KAS","LI","KIM","CHA","CHO","JHN","KRI","KY1","KY2")),
        GameSpec("2001", "2001", listOf("DM", "SDM"), false, listOf("K-P","MAX","WHP","LIN","KYO","BEN","DAI","SHN","IOR","MAT","VIC","SET","TER","AND","JOE","MRY","RYO","ROB","YUR","TAK","ATH","KEN","BAO","CHI","LEO","RAL","CLK","HEI","MAI","KNG","HIN","LI","KIM","CHA","CHO","FXY","KUL","K-99","ANG","IGN","ZER")),
        GameSpec("2002", "2002", listOf("DM", "SDM", "HSDM"), true, listOf("KYO","IOR","K-99","KUL","ANG","MAI","TER","RYO","ROB","YUR","ATH","KEN","BAO","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","WHP","VAN","RAM","SET","CHR","SHR","YSH","O-CH","O-SH","O-YS","MRY","YAM","BIL","RUG","O-RU","GEE","KRA","MRB","MAX","TAK","HIN","JHN")),
        GameSpec("2002-3rd", "2002-3rd", listOf("DM", "SDM", "HSDM"), true, listOf("KYO","IOR","K-99","KUL","ANG","MAI","TER","RYO","ROB","YUR","ATH","KEN","BAO","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","WHP","VAN","RAM","SET","CHR","SHR","YSH","O-CH","O-SH","O-YS","MRY","YAM","BIL","RUG","O-RU","GEE","KRA","MRB","MAX","TAK","HIN","JHN","ORO","O-IO","O-LE","KUS","IGN","ZER","KRI")),
        GameSpec("2003", "2003", listOf("DM", "LDM"), false, listOf("ASH","DUO","SHN","KYO","IOR","TER","RYO","MAI","K-99","KUL","MUK","ADL","MKI","CHI")),
        GameSpec("2004", "2004", listOf("DM", "SDM", "HSDM"), true, listOf("KUS","KYO","IOR","K-99","O-RU","O-CH","O-SH","O-YS","GEE","KRA","MRB","O-IO","O-LE","ORO","KUL","TER","RYO","MAI","ATH","KIM","MAX","ANG")),
        GameSpec("2005", "2005 (10th)", listOf("DM", "SDM", "HSDM"), true, listOf("KUS","KYO","IOR","K-99","KUL","MAI","TER","RYO","ROB","ATH","KIM","BEN","LEO","RAL","CLK","RUG","O-RU","ORO","O-IO","O-LE","IGN","ZER","KRI","GEE")),
        GameSpec("XI", "XI", listOf("DM", "SDM", "LDM"), false, listOf("ASH","OSW","ELI","KYO","IOR","TER","RYO","K-99","KUL","GEE","MRB","MAG","SHI","TIZ","B-JN")),
        GameSpec("ROD", "ROD", listOf("DM", "SDM"), false, listOf("BIL","JIM","LYN","RAD","ANN","CAS","ONI","PEP","PUK","SON","ELZ","MRJ","ABO","JOH")),
        GameSpec("SF", "Street Fighter", listOf("SP1", "SP2", "SUPER"), false, listOf("RYU","KEN","AKU","CHU","GUI","SAG","MBI","CAM","ZAN","DHA","VEG","BLK")),
        GameSpec("TK", "Tekken", listOf("SP1", "SP2", "RAGE"), false, listOf("JIN","KAZ","HEI","PAU","LAW","KIN","HWO","NIN","YOS","BRY","XIA","EDD")),
        GameSpec("DD", "Double Dragon", listOf("SP1", "SP2", "HYPER"), false, listOf("BIL","JIM","ABO","BUR","MAR","SHU")),
        GameSpec("S3", "Sengoku 3", listOf("SP1", "SP2", "OUGI"), false, listOf("KAG","FAL","KON","RED","BYA","OKU"))
    )

    private const val QQ_A = "D,DR,R,D,DR,R+A"; private const val QQ_B = "D,DR,R,D,DR,R+B"; private const val QQ_C = "D,DR,R,D,DR,R+C"
    private const val QQ_AC = "D,DR,R,D,DR,R+AC"; private const val QQ_BD = "D,DR,R,D,DR,R+BD"
    private const val QH_A = "D,DR,R,DR,D,DL,L+A"; private const val QH_B = "D,DR,R,DR,D,DL,L+B"; private const val QH_C = "D,DR,R,DR,D,DL,L+C"
    private const val QH_AC = "D,DR,R,DR,D,DL,L+AC"; private const val QH_BD = "D,DR,R,DR,D,DL,L+BD"
    private const val HQ_A = "D,DL,L,DL,D,DR,R+A"; private const val HQ_B = "D,DL,L,DL,D,DR,R+B"; private const val HQ_C = "D,DL,L,DL,D,DR,R+C"
    private const val HQ_AC = "D,DL,L,DL,D,DR,R+AC"; private const val HQ_BD = "D,DL,L,DL,D,DR,R+BD"
    private const val Q2L_B = "D,DL,L,D,DL,L+B"; private const val Q2L_C = "D,DL,L,D,DL,L+C"; private const val Q2L_D = "D,DL,L,D,DL,L+D"
    private const val H2_A = "R,DR,D,DL,L,R,DR,D,DL,L+A"; private const val H2_C = "R,DR,D,DL,L,R,DR,D,DL,L+C"; private const val H2_AC = "R,DR,D,DL,L,R,DR,D,DL,L+AC"
    private const val PG_AC = "L,R,DR,D,DL,L,R+AC"

    private val KOF_BASE = mapOf(
        "KYO" to FighterMoves(QH_C, Q2L_C, HQ_AC), "IOR" to FighterMoves(QH_C, HQ_C, "D,DR,R,DR,D,DL,L,R,DR,D,DL,L+AC"),
        "K-99" to FighterMoves(QQ_C, Q2L_B, "L,R,DR,D,DL,L,R+ABCD"), "KUL" to FighterMoves(QQ_C, Q2L_D, "A,C,L,B,D,ABC"),
        "ANG" to FighterMoves("L,R,D,DR,R+B", "R,D,DR+AC", "L,R,D,DR+BD"), "MAI" to FighterMoves(HQ_B, QQ_B, "D,B,C,U,C"),
        "TER" to FighterMoves(HQ_A, QQ_B, QQ_AC), "RYO" to FighterMoves(QH_C, QQ_A, QH_AC),
        "ROB" to FighterMoves(QH_C, QQ_B, QH_BD), "YUR" to FighterMoves(QQ_A, QH_B, "L,R,D,DR+AC"),
        "ATH" to FighterMoves(HQ_A, QQ_B, "R,DR,D,DL,L,R+AC"), "KEN" to FighterMoves(QQ_A, Q2L_B, QH_AC),
        "BAO" to FighterMoves(QQ_A, Q2L_B, HQ_AC), "KIM" to FighterMoves(HQ_B, QQ_B, HQ_BD),
        "CHO" to FighterMoves(QQ_A, "R,DR,D,DL,L,R+A", QH_AC), "CHA" to FighterMoves(QQ_A, Q2L_B, "B,A,R,C,A"),
        "BEN" to FighterMoves(QQ_A, Q2L_B, "D,DL,L,D,DL,L+AC"), "DAI" to FighterMoves(H2_A, QQ_B, H2_AC),
        "GOR" to FighterMoves(H2_C, QQ_B, H2_AC), "LEO" to FighterMoves(QH_B, HQ_C, HQ_BD),
        "RAL" to FighterMoves(QH_C, HQ_A, "D,DL,L,DL,D,DR,R+AD"), "CLK" to FighterMoves(H2_C, H2_A, H2_AC),
        "WHP" to FighterMoves(HQ_A, QQ_C, "L,L,C,B,D"), "VAN" to FighterMoves(QQ_A, HQ_C, PG_AC),
        "RAM" to FighterMoves(H2_C, QQ_A, H2_AC), "SET" to FighterMoves(QQ_C, HQ_B, QH_AC),
        "CHR" to FighterMoves(QQ_A, HQ_B, QQ_BD), "SHR" to FighterMoves(H2_C, Q2L_B, HQ_BD),
        "YSH" to FighterMoves(QQ_A, HQ_C, QQ_AC), "O-CH" to FighterMoves(HQ_A, QQ_C, HQ_AC),
        "O-SH" to FighterMoves(H2_A, QQ_C, HQ_AC), "O-YS" to FighterMoves(QQ_A, QH_C, QH_AC),
        "MRY" to FighterMoves(QQ_B, QH_B, HQ_BD), "YAM" to FighterMoves(QQ_C, QH_A, QH_AC),
        "BIL" to FighterMoves(QQ_A, QH_C, HQ_BD), "RUG" to FighterMoves(QH_B, QQ_C, HQ_AC),
        "O-RU" to FighterMoves(QH_B, QQ_C, "R,D,DR,R,D,DR+BD"), "GEE" to FighterMoves(PG_AC, HQ_C, PG_AC),
        "KRA" to FighterMoves(QQ_C, Q2L_D, QH_AC), "MRB" to FighterMoves(QQ_A, HQ_B, QH_AC),
        "MAX" to FighterMoves(QQ_A, Q2L_C, QH_BD), "TAK" to FighterMoves(QQ_C, HQ_A, HQ_AC),
        "HIN" to FighterMoves(QQ_A, HQ_B, QQ_AC), "JHN" to FighterMoves(QQ_C, Q2L_B, HQ_AC),
        "ORO" to FighterMoves("D,DL,L,D,DR,R+A", QQ_C, "D,DL,L,D,DL,L+AC"), "O-IO" to FighterMoves(QH_C, HQ_C, QH_AC),
        "O-LE" to FighterMoves(QH_B, HQ_C, HQ_BD), "KUS" to FighterMoves(QH_C, Q2L_C, HQ_AC),
        "IGN" to FighterMoves(QQ_A, Q2L_C, QH_AC), "ZER" to FighterMoves(QQ_C, HQ_A, HQ_AC),
        "KRI" to FighterMoves(QQ_A, Q2L_C, QH_AC), "K-P" to FighterMoves(QQ_A, QH_C, QH_AC),
        "AND" to FighterMoves(HQ_A, QQ_B, QQ_BD), "JOE" to FighterMoves(QQ_A, QH_C, QQ_AC),
        "KNG" to FighterMoves(QH_B, HQ_B, QH_BD), "CHI" to FighterMoves(HQ_C, QQ_A, HQ_AC),
        "SHN" to FighterMoves(QQ_A, QH_B, QH_AC), "MAT" to FighterMoves(QH_A, HQ_C, QH_AC),
        "VIC" to FighterMoves(QQ_C, HQ_A, QH_BD), "HEI" to FighterMoves(QQ_C, HQ_A, QH_AC),
        "SAI" to FighterMoves(QQ_A, QH_B, QH_AC), "LUC" to FighterMoves(QQ_A, Q2L_B, QH_BD),
        "BRI" to FighterMoves(QQ_C, HQ_B, QH_AC), "KAS" to FighterMoves(QQ_A, HQ_C, QH_AC),
        "LI" to FighterMoves(QQ_A, Q2L_B, QH_BD), "KY1" to FighterMoves(QH_C, Q2L_C, HQ_AC),
        "KY2" to FighterMoves(QH_C, "D,DL,L,D,DL,L+A", HQ_AC), "LIN" to FighterMoves(QQ_A, HQ_C, QH_AC),
        "FXY" to FighterMoves(QQ_A, QH_C, QH_AC), "ASH" to FighterMoves(QQ_A, QQ_B, "A,B,C,D"),
        "DUO" to FighterMoves(QQ_A, HQ_C, QH_BD), "MUK" to FighterMoves(QQ_A, HQ_C, QH_AC),
        "ADL" to FighterMoves(QH_B, QQ_C, HQ_AC), "MKI" to FighterMoves(QQ_A, QH_C, QH_AC),
        "OSW" to FighterMoves(QQ_A, QH_C, HQ_AC), "ELI" to FighterMoves(QQ_A, Q2L_C, HQ_AC),
        "MAG" to FighterMoves(QQ_A, Q2L_C, QH_AC), "SHI" to FighterMoves(QQ_A, QQ_C, HQ_AC),
        "TIZ" to FighterMoves(H2_C, QQ_A, H2_AC), "B-JN" to FighterMoves(QQ_B, HQ_B, QH_BD)
    )

    private val NON_KOF = mapOf(
        "ROD:BIL" to FighterMoves(QQ_A, QQ_B, ""), "ROD:JIM" to FighterMoves(QQ_C, Q2L_D, ""),
        "ROD:LYN" to FighterMoves(QQ_A, HQ_C, ""), "ROD:RAD" to FighterMoves(QQ_B, QH_C, ""),
        "ROD:ANN" to FighterMoves(QQ_A, Q2L_B, ""), "ROD:CAS" to FighterMoves(QQ_C, QH_B, ""),
        "ROD:ONI" to FighterMoves(QQ_A, HQ_C, ""), "ROD:PEP" to FighterMoves(QQ_B, Q2L_D, ""),
        "ROD:PUK" to FighterMoves(QQ_A, QQ_C, ""), "ROD:SON" to FighterMoves(QQ_B, HQ_B, ""),
        "ROD:ELZ" to FighterMoves(QQ_A, Q2L_C, ""), "ROD:MRJ" to FighterMoves(QQ_C, HQ_B, ""),
        "ROD:ABO" to FighterMoves(H2_C, QQ_A, ""), "ROD:JOH" to FighterMoves(QQ_A, QH_C, ""),
        "SF:RYU" to FighterMoves("D,DR,R+C", "R,D,DR+C", QQ_C), "SF:KEN" to FighterMoves("D,DR,R+C", "R,D,DR+C", QQ_B),
        "SF:AKU" to FighterMoves("D,DR,R+C", "R,D,DR+C", "A,A,R,B,C"), "SF:CHU" to FighterMoves("D,DR,R+A", "D,DL,L+B", QQ_B),
        "SF:GUI" to FighterMoves("L,R+C", "D,U+D", "L,R,L,R+B"), "SF:SAG" to FighterMoves("D,DR,R+C", "R,D,DR+D", QQ_C),
        "SF:MBI" to FighterMoves("L,R+C", "L,R+D", "L,R,L,R+C"), "SF:CAM" to FighterMoves("D,DR,R+B", "R,D,DR+D", QQ_B),
        "SF:ZAN" to FighterMoves("R,DR,D,DL,L+C", "D,DR,R+C", H2_C), "SF:DHA" to FighterMoves("D,DR,R+A", "D,DL,L+C", QQ_C),
        "SF:VEG" to FighterMoves("D,DL,L+C", "D,U+B", "L,R,L,R+D"), "SF:BLK" to FighterMoves("L,R+C", "D,U+D", "L,R,L,R+C"),
        "TK:JIN" to FighterMoves("R,N,D,DR+C", "R,DL,L+AB", "D,DR,R+AC"), "TK:KAZ" to FighterMoves("R,N,D,DR+A", "R,N,D,DR+C", "D,DR,R+AC"),
        "TK:HEI" to FighterMoves("R,N,D,DR+C", "L,R+AC", "D,DR,R+AC"), "TK:PAU" to FighterMoves("D,DR,R+C", "D,DL,L+A", "D,DR,R+AC"),
        "TK:LAW" to FighterMoves("D,DR,R+B", "R,R+D", "D,DR,R+BD"), "TK:KIN" to FighterMoves("R,D,DR+AB", "D,DR,R+AC", "D,DR,R+AC"),
        "TK:HWO" to FighterMoves("R,N,D,DR+D", "L,R+B", "D,DR,R+BD"), "TK:NIN" to FighterMoves("D,DR,R+A", "D,DL,L+C", "D,DR,R+AC"),
        "TK:YOS" to FighterMoves("L,L+C", "D,DR,R+A", "D,DR,R+AC"), "TK:BRY" to FighterMoves("R,L+C", "D,DR,R+B", "D,DR,R+AC"),
        "TK:XIA" to FighterMoves("D,DR,R+A", "D,DL,L+B", "D,DR,R+BD"), "TK:EDD" to FighterMoves("D,DR,R+B", "L,R+D", "D,DR,R+BD"),
        "DD:BIL" to FighterMoves("D,DR,R+B", "D,DL,L+D", QQ_C), "DD:JIM" to FighterMoves("D,DR,R+A", "D,DL,L+B", QQ_C),
        "DD:ABO" to FighterMoves("D,DR,R+C", "L,R+C", QQ_A), "DD:BUR" to FighterMoves("D,DR,R+B", "D,DL,L+C", QQ_B),
        "DD:MAR" to FighterMoves("D,DR,R+A", "D,DL,L+D", QQ_B), "DD:SHU" to FighterMoves("D,DR,R+C", "D,DL,L+A", QQ_C),
        "S3:KAG" to FighterMoves("D,DR,R+A", "D,DL,L+B", QQ_AC), "S3:FAL" to FighterMoves("D,DR,R+A", "D,DL,L+B", QQ_AC),
        "S3:KON" to FighterMoves("D,DR,R+C", "D,DL,L+B", QQ_AC), "S3:RED" to FighterMoves("D,DR,R+A", "D,DL,L+D", QQ_BD),
        "S3:BYA" to FighterMoves("D,DR,R+C", "D,DL,L+A", QQ_AC), "S3:OKU" to FighterMoves("D,DR,R+B", "D,DL,L+C", QQ_BD)
    )

    fun getGame(id: String): GameSpec = GAMES.firstOrNull { it.id == id } ?: GAMES[4]

    fun getMoves(gameId: String, fighter: String): FighterMoves {
        NON_KOF["$gameId:$fighter"]?.let { return it }
        val base = KOF_BASE[fighter] ?: FighterMoves(QQ_C, QH_A, QH_AC)
        return if (getGame(gameId).spLabels.size == 2) FighterMoves(base.sp1, base.sp2, "") else base
    }

    fun getDefaultTeam(gameId: String): List<String> {
        val f = getGame(gameId).fighters
        return listOf(f.getOrElse(0) { "KYO" }, f.getOrElse(1) { "IOR" }, f.getOrElse(2) { "TER" })
    }

    fun hatToXy(hat: Int): Pair<Int, Int> = when (hat) {
        0 -> 0 to -127; 1 -> 127 to -127; 2 -> 127 to 0; 3 -> 127 to 127
        4 -> 0 to 127; 5 -> -127 to 127; 6 -> -127 to 0; 7 -> -127 to -127
        else -> 0 to 0
    }

    private fun dirToHat(tok: String, left: Boolean): Int {
        val t = if (left) tok.replace('L', '#').replace('R', 'L').replace('#', 'R') else tok
        return when (t) { "U"->0;"UR"->1;"R"->2;"DR"->3;"D"->4;"DL"->5;"L"->6;"UL"->7; else->BluetoothHidService.HAT_NEUTRAL }
    }

    private fun parseBtns(tok: String): Int {
        var m = 0
        if ('A' in tok) m = m or BluetoothHidService.BTN_A
        if ('B' in tok) m = m or BluetoothHidService.BTN_B
        if ('C' in tok) m = m or BluetoothHidService.BTN_C
        if ('D' in tok) m = m or BluetoothHidService.BTN_D
        return m
    }

    fun parseSequence(raw: String, left: Boolean): List<Step> {
        val out = ArrayList<Step>()
        for (p in raw.uppercase().split(',', ' ', ';')) {
            val s = p.trim(); if (s.isEmpty()) continue
            val plus = s.indexOf('+')
            if (plus >= 0) out.add(Step(dirToHat(s.substring(0, plus), left), parseBtns(s.substring(plus + 1))))
            else if (s in setOf("U","UR","R","DR","D","DL","L","UL","N")) out.add(Step(dirToHat(s, left), 0))
            else parseBtns(s).let { if (it != 0) out.add(Step(BluetoothHidService.HAT_NEUTRAL, it)) }
        }
        return out
    }

    var isMacroRunning = false; private set
    private var holdToken = 0

    fun playHold(handler: Handler, rawSeq: String, facingLeft: Boolean, safe: Boolean) {
        val steps = parseSequence(rawSeq, facingLeft)
        if (steps.isEmpty()) return
        val tok = ++holdToken; isMacroRunning = true
        val ms = if (safe) 32L else 22L
        for (i in steps.indices) {
            val st = steps[i]
            handler.postDelayed({
                if (holdToken == tok) {
                    val (x, y) = hatToXy(st.hat)
                    BluetoothHidService.instance?.sendGamepad(st.buttons, st.hat, x, y, 0)
                }
            }, i * ms)
        }
    }

    fun releaseHold(handler: Handler) {
        holdToken++; handler.removeCallbacksAndMessages(null); isMacroRunning = false
        BluetoothHidService.instance?.sendGamepad(0, BluetoothHidService.HAT_NEUTRAL, 0, 0, 0)
    }

    fun playTestOnce(handler: Handler, rawSeq: String, facingLeft: Boolean, safe: Boolean) {
        val steps = parseSequence(rawSeq, facingLeft); if (steps.isEmpty()) return
        val ms = if (safe) 32L else 22L
        playHold(handler, rawSeq, facingLeft, safe)
        handler.postDelayed({ releaseHold(handler) }, steps.size * ms + 90L)
    }

    fun filterFighters(gameId: String, q: String): List<String> {
        val all = getGame(gameId).fighters
        val s = q.trim().uppercase()
        return if (s.isEmpty()) all else all.filter { it.contains(s) || it.replace("-", "").contains(s.replace("-", "")) }
    }
}
'''

GAMEPAD_CANVAS_KT = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.*
import android.media.AudioManager
import android.os.*
import android.view.*
import kotlin.math.*

class GamepadCanvasView(context: Context) : View(context) {
    data class ThemeSpec(val name: String, val isLight: Boolean, val bgTop: Int, val bgBot: Int, val btnFill: Int, val btnFill2: Int, val accent: Int, val accent2: Int, val onBtnText: Int, val onBgText: Int)
    data class CtrlState(val id: String, var label: String, var cx: Float, var cy: Float, var scale: Float, var alpha: Float, var visible: Boolean, val kind: Int)

    companion object {
        const val MODE_ARCADE = 0; const val MODE_STANDARD = 1
        val THEMES = listOf(
            ThemeSpec("PS5 DualSense White", true, 0xFFDCE4EE.toInt(), 0xFFC8D4E3.toInt(), 0xFF1C222D.toInt(), 0xFF11161E.toInt(), 0xFF0072CE.toInt(), 0xFF4DA6FF.toInt(), 0xFFFFFFFF.toInt(), 0xFF141B26.toInt()),
            ThemeSpec("PS5 Chroma Pearl", true, 0xFFF5EFEA.toInt(), 0xFFE6DCD3.toInt(), 0xFF1C1E24.toInt(), 0xFF121318.toInt(), 0xFFD97757.toInt(), 0xFFF0A286.toInt(), 0xFFFFFFFF.toInt(), 0xFF1C1E24.toInt()),
            ThemeSpec("PS5 Galactic Lavender", true, 0xFFEAE6F5.toInt(), 0xFFD5CEEB.toInt(), 0xFF1B172B.toInt(), 0xFF120F1E.toInt(), 0xFF7B2CBF.toInt(), 0xFFB388FF.toInt(), 0xFFFFFFFF.toInt(), 0xFF1B172B.toInt()),
            ThemeSpec("PS5 Mint Frost", true, 0xFFE3F2EE.toInt(), 0xFFCBE4DD.toInt(), 0xFF132421.toInt(), 0xFF0C1816.toInt(), 0xFF009688.toInt(), 0xFF4DB6AC.toInt(), 0xFFFFFFFF.toInt(), 0xFF132421.toInt()),
            ThemeSpec("Neon TV Prism", false, 0xFF161224.toInt(), 0xFF1D1118.toInt(), 0xFF231C38.toInt(), 0xFF151024.toInt(), 0xFFFF6D00.toInt(), 0xFF00E5FF.toInt(), 0xFFFFFFFF.toInt(), 0xFFF4F7FF.toInt()),
            ThemeSpec("KOF Orochi Crimson", false, 0xFF1E090E.toInt(), 0xFF120508.toInt(), 0xFF340E17.toInt(), 0xFF1F070D.toInt(), 0xFFFF1E38.toInt(), 0xFFFFD166.toInt(), 0xFFFFFFFF.toInt(), 0xFFFFF4F6.toInt()),
            ThemeSpec("Emerald Matrix", false, 0xFF081E17.toInt(), 0xFF04110D.toInt(), 0xFF0E2F24.toInt(), 0xFF081D16.toInt(), 0xFF00E676.toInt(), 0xFF69F0AE.toInt(), 0xFFFFFFFF.toInt(), 0xFFE9FFF4.toInt())
        )
    }

    interface HostCallbacks {
        fun onPodBluetoothClick()
        fun onPodSettingsClick()
        fun onEditSelectionChanged(ctrl: CtrlState?)
    }

    var callbacks: HostCallbacks? = null
    private val macroHandler = Handler(Looper.getMainLooper())
    private val prefs = context.getSharedPreferences(BluetoothHidService.PREFS, Context.MODE_PRIVATE)
    private val vibrator = context.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
    private val audioMgr = context.getSystemService(Context.AUDIO_SERVICE) as? AudioManager

    var controllerMode = prefs.getInt("ctrl_mode", MODE_ARCADE)
    var stdUseDpad = prefs.getBoolean("std_dpad", false)
    var themeIdx = prefs.getInt("theme_idx", 0).coerceIn(0, THEMES.lastIndex)
    var oledDimMode = prefs.getBoolean("oled_dim", false)
    var deadzonePct = prefs.getInt("deadzone", 15).coerceIn(5, 35)
    var sensitivityPct = prefs.getInt("sensitivity", 100).coerceIn(50, 150)
    var vibStrengthPct = prefs.getInt("vib_pct", 70).coerceIn(0, 100)
    var clickSoundPct = prefs.getInt("click_pct", 45).coerceIn(0, 100)
    var safeMacroTiming = prefs.getBoolean("safe_timing", false)
    var showTurboBtn = prefs.getBoolean("show_turbo", true)
    var showFfBtn = prefs.getBoolean("show_ff", true)
    var selectedGameId = prefs.getString("sel_game", "2002") ?: "2002"
    var activeSlot = prefs.getInt("active_slot", 0).coerceIn(0, 2)
    var facingLeft = prefs.getBoolean("facing_left", false)

    var editMode = false; var gridSnap = true; var selectedCtrlId: String? = null
    var btState = BluetoothHidService.STATE_DISCONNECTED; private var btPulsePhase = 0f
    var safeInsetTop = 0f; var safeInsetLeft = 0f; var safeInsetRight = 0f

    private val controls = LinkedHashMap<String, CtrlState>()
    private val pointerToCtrl = HashMap<Int, String>()
    private val ctrlDownSet = HashSet<String>()
    private var stickDx = 0f; private var stickDy = 0f; private var stickLastOct = -1
    private var dpadHat = BluetoothHidService.HAT_NEUTRAL; private var lastDpadTime = 0L
    private var turboActive = false; private var turboPhase = false
    private var editDragId: String? = null; private var editLastX = 0f; private var editLastY = 0f
    private var editBackup: Map<String, CtrlState>? = null

    private val bgPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val gridPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { strokeWidth = 2f }
    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val txtPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; typeface = Typeface.DEFAULT_BOLD }
    private val vecPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val tmpPath = Path(); private val tmpRect = RectF()

    private val pulseTick = object : Runnable {
        override fun run() {
            if (btState == BluetoothHidService.STATE_CONNECTING) {
                btPulsePhase = (btPulsePhase + 0.14f) % 6.283f; invalidate(); macroHandler.postDelayed(this, 40L)
            }
        }
    }
    private val turboTick = object : Runnable {
        override fun run() {
            if (turboActive) { turboPhase = !turboPhase; pushCurrentReport(); macroHandler.postDelayed(this, 28L) }
        }
    }

    init { loadLayout(); rebuildThemePaints() }
    fun dp(v: Float) = v * resources.displayMetrics.density
    fun currentTheme() = THEMES[themeIdx.coerceIn(0, THEMES.lastIndex)]
    private fun withAlpha(c: Int, a: Int) = (a.coerceIn(0, 255) shl 24) or (c and 0x00FFFFFF)

    fun getTeam(): MutableList<String> {
        val raw = prefs.getString("team_$selectedGameId", null)
        val def = MacroEngine.getDefaultTeam(selectedGameId)
        if (raw.isNullOrBlank()) return def.toMutableList()
        val p = raw.split("|")
        return mutableListOf(p.getOrElse(0) { def[0] }, p.getOrElse(1) { def[1] }, p.getOrElse(2) { def[2] })
    }
    fun saveTeam(t: List<String>) { prefs.edit().putString("team_$selectedGameId", t.joinToString("|")).apply() }
    fun activeFighter() = getTeam().getOrElse(activeSlot) { "KYO" }
    fun getCustomMacro(slotKey: String) = prefs.getString("cm_${selectedGameId}_${activeFighter()}_$slotKey", "") ?: ""
    fun saveCustomMacro(slotKey: String, seq: String) { prefs.edit().putString("cm_${selectedGameId}_${activeFighter()}_$slotKey", seq.trim()).apply() }

    fun setBtConnState(s: Int) {
        btState = s
        if (s == BluetoothHidService.STATE_CONNECTING) { macroHandler.removeCallbacks(pulseTick); macroHandler.post(pulseTick) }
        invalidate()
    }

    fun saveGeneralPrefs() {
        prefs.edit().putInt("ctrl_mode", controllerMode).putBoolean("std_dpad", stdUseDpad).putInt("theme_idx", themeIdx)
            .putBoolean("oled_dim", oledDimMode).putInt("deadzone", deadzonePct).putInt("sensitivity", sensitivityPct)
            .putInt("vib_pct", vibStrengthPct).putInt("click_pct", clickSoundPct).putBoolean("safe_timing", safeMacroTiming)
            .putBoolean("show_turbo", showTurboBtn).putBoolean("show_ff", showFfBtn).putString("sel_game", selectedGameId)
            .putInt("active_slot", activeSlot).putBoolean("facing_left", facingLeft).apply()
    }

    private fun layoutPrefix() = if (controllerMode == MODE_ARCADE) "lay_arc_" else "lay_std_"

    private fun buildDefaultControls(): LinkedHashMap<String, CtrlState> {
        val m = LinkedHashMap<String, CtrlState>()
        fun add(id: String, lbl: String, cx: Float, cy: Float, sc: Float = 1f, vis: Boolean = true, kind: Int = 0) {
            m[id] = CtrlState(id, lbl, cx, cy, sc, 0.94f, vis, kind)
        }
        add("POD_BT", "BT", 0.055f, 0.09f, 0.95f, true, 3)
        add("FLIP", "1P", 0.135f, 0.09f, 0.95f, controllerMode == MODE_ARCADE, 3)
        add("POD_TEAM", activeFighter(), 0.245f, 0.09f, 0.95f, controllerMode == MODE_ARCADE, 3)
        add("POD_SET", "SET", 0.945f, 0.09f, 0.95f, true, 3)
        add("BACK", "BACK", 0.40f, 0.11f, 0.90f, true, 4)
        add("SELECT", "SELECT", 0.50f, 0.11f, 0.96f, true, 4)
        add("START", "START", 0.60f, 0.11f, 0.90f, true, 4)
        if (controllerMode == MODE_ARCADE) {
            add("STICK", "STICK", 0.17f, 0.62f, 1.05f, true, 1)
            add("A", "A", 0.68f, 0.78f); add("B", "B", 0.79f, 0.78f)
            add("C", "C", 0.68f, 0.57f); add("D", "D", 0.79f, 0.57f)
            add("AB", "AB", 0.90f, 0.78f, 0.90f); add("BC", "BC", 0.90f, 0.57f, 0.90f); add("CD", "CD", 0.90f, 0.37f, 0.90f)
            add("ABC", "ABC", 0.79f, 0.37f, 0.88f, MacroEngine.getGame(selectedGameId).hasAbc)
            add("AC", "AC", 0.57f, 0.67f, 0.85f, false); add("BD", "BD", 0.57f, 0.83f, 0.85f, false)
            add("SP1", "DM", 0.57f, 0.37f, 0.94f); add("SP2", "SDM", 0.68f, 0.37f, 0.94f); add("SP3", "HSDM", 0.46f, 0.37f, 0.94f)
            add("TURBO", "TURBO", 0.38f, 0.83f, 0.82f, showTurboBtn); add("FF", ">>", 0.47f, 0.83f, 0.82f, showFfBtn)
        } else {
            add("STICK", "STICK", 0.18f, 0.63f, 1.05f, !stdUseDpad, 1)
            add("DPAD", "DPAD", 0.18f, 0.63f, 1.05f, stdUseDpad, 2)
            add("A", "A", 0.78f, 0.78f); add("B", "B", 0.88f, 0.63f); add("X", "X", 0.68f, 0.63f); add("Y", "Y", 0.78f, 0.48f)
            add("L1", "L1", 0.12f, 0.27f, 0.92f); add("L2", "L2", 0.24f, 0.27f, 0.92f)
            add("R1", "R1", 0.88f, 0.27f, 0.92f); add("R2", "R2", 0.76f, 0.27f, 0.92f)
            add("TURBO", "TURBO", 0.43f, 0.83f, 0.82f, showTurboBtn); add("FF", ">>", 0.54f, 0.83f, 0.82f, showFfBtn)
        }
        return m
    }

    fun loadLayout() {
        controls.clear()
        val p = layoutPrefix()
        for ((id, d) in buildDefaultControls()) {
            controls[id] = CtrlState(id, d.label,
                prefs.getFloat("${p}${id}_cx", d.cx).coerceIn(0.04f, 0.96f),
                prefs.getFloat("${p}${id}_cy", d.cy).coerceIn(0.06f, 0.94f),
                prefs.getFloat("${p}${id}_sc", d.scale).coerceIn(0.55f, 1.75f),
                prefs.getFloat("${p}${id}_al", d.alpha).coerceIn(0.25f, 1.0f),
                prefs.getBoolean("${p}${id}_vis", d.visible), d.kind)
        }
        syncDynamicLabels()
    }

    fun saveLayout() {
        val e = prefs.edit(); val p = layoutPrefix()
        for ((id, c) in controls) {
            e.putFloat("${p}${id}_cx", c.cx).putFloat("${p}${id}_cy", c.cy)
                .putFloat("${p}${id}_sc", c.scale).putFloat("${p}${id}_al", c.alpha).putBoolean("${p}${id}_vis", c.visible)
        }
        e.apply()
    }

    fun resetCurrentLayout() {
        val e = prefs.edit(); val p = layoutPrefix()
        for (id in buildDefaultControls().keys) {
            e.remove("${p}${id}_cx").remove("${p}${id}_cy").remove("${p}${id}_sc").remove("${p}${id}_al").remove("${p}${id}_vis")
        }
        e.apply(); loadLayout(); callbacks?.onEditSelectionChanged(controls[selectedCtrlId])
    }

    fun syncDynamicLabels() {
        controls["FLIP"]?.apply { label = if (facingLeft) "2P" else "1P"; visible = controllerMode == MODE_ARCADE }
        controls["POD_TEAM"]?.apply { label = activeFighter(); visible = controllerMode == MODE_ARCADE }
        if (controllerMode == MODE_ARCADE) {
            val g = MacroEngine.getGame(selectedGameId); val mv = MacroEngine.getMoves(selectedGameId, activeFighter())
            val l0 = g.spLabels.getOrElse(0) { "SP1" }; val l1 = g.spLabels.getOrElse(1) { "SP2" }; val l2 = g.spLabels.getOrElse(2) { "" }
            controls["SP1"]?.apply { label = l0; visible = mv.sp1.isNotEmpty() || getCustomMacro("SP1").isNotEmpty() }
            controls["SP2"]?.apply { label = l1; visible = mv.sp2.isNotEmpty() || getCustomMacro("SP2").isNotEmpty() }
            controls["SP3"]?.apply { label = l2; visible = l2.isNotEmpty() && (mv.sp3.isNotEmpty() || getCustomMacro("SP3").isNotEmpty()) }
            if (!prefs.contains("${layoutPrefix()}ABC_vis")) controls["ABC"]?.visible = g.hasAbc
        } else {
            controls["STICK"]?.visible = !stdUseDpad; controls["DPAD"]?.visible = stdUseDpad
        }
        controls["TURBO"]?.visible = showTurboBtn; controls["FF"]?.visible = showFfBtn
        invalidate()
    }

    fun enterEditMode() {
        editBackup = controls.mapValues { it.value.copy() }; editMode = true
        selectedCtrlId = controls.values.firstOrNull { it.visible }?.id ?: "A"
        callbacks?.onEditSelectionChanged(controls[selectedCtrlId]); invalidate()
    }

    fun exitEditMode(save: Boolean) {
        if (save) saveLayout() else editBackup?.let { b -> controls.clear(); for ((k, v) in b) controls[k] = v.copy() }
        editBackup = null; editMode = false; selectedCtrlId = null; callbacks?.onEditSelectionChanged(null); invalidate()
    }

    fun getSelectedCtrl() = selectedCtrlId?.let { controls[it] }
    fun toggleCtrlVisible(id: String) {
        val c = controls[id] ?: return; c.visible = !c.visible
        if (id == "ABC" || id == "AC" || id == "BD") prefs.edit().putBoolean("${layoutPrefix()}${id}_vis", c.visible).apply()
        callbacks?.onEditSelectionChanged(c); invalidate()
    }

    fun rebuildThemePaints() {
        val th = currentTheme()
        val t = if (oledDimMode) Color.BLACK else th.bgTop; val b = if (oledDimMode) Color.BLACK else th.bgBot
        bgPaint.shader = LinearGradient(0f, 0f, width.toFloat().coerceAtLeast(1f), height.toFloat().coerceAtLeast(1f), t, b, Shader.TileMode.CLAMP)
        gridPaint.color = withAlpha(th.accent, if (oledDimMode) 42 else 70); invalidate()
    }

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh); rebuildThemePaints()
        if (Build.VERSION.SDK_INT >= 29 && w > 0 && h > 0) {
            val e = dp(44f).toInt()
            systemGestureExclusionRects = listOf(Rect(0, 0, e, h), Rect(w - e, 0, w, h))
        }
    }

    private fun ctrlCenter(c: CtrlState): Pair<Float, Float> {
        val uL = safeInsetLeft + dp(12f); val uR = width - safeInsetRight - dp(12f)
        val uT = safeInsetTop + dp(8f); val uB = height - dp(8f)
        return (uL + (uR - uL).coerceAtLeast(1f) * c.cx) to (uT + (uB - uT).coerceAtLeast(1f) * c.cy)
    }

    private fun ctrlRadius(c: CtrlState): Float {
        val base = min(width, height)
        val r = when (c.kind) { 1, 2 -> base * 0.175f; 3 -> if (c.id == "POD_TEAM") dp(23f) else dp(21f); 4 -> if (c.id == "SELECT") dp(25f) else dp(21f); else -> base * 0.072f }
        return r * c.scale
    }

    override fun onDraw(canvas: Canvas) {
        val th = currentTheme()
        canvas.drawRect(0f, 0f, width.toFloat(), height.toFloat(), bgPaint)
        if (editMode && gridSnap) {
            val s = dp(24f); var x = s; while (x < width) { canvas.drawLine(x, 0f, x, height.toFloat(), gridPaint); x += s }
            var y = s; while (y < height) { canvas.drawLine(0f, y, width.toFloat(), y, gridPaint); y += s }
        }
        val gm = if (oledDimMode) 0.6f else 1f
        for (c in controls.values) {
            if (!c.visible && !editMode) continue
            val (cx, cy) = ctrlCenter(c); val r = ctrlRadius(c)
            val a = ((if (!c.visible) 0.28f else c.alpha) * 255f).toInt().coerceIn(20, 255)
            val pr = ctrlDownSet.contains(c.id)
            canvas.save()
            if (pr && c.kind != 1 && c.kind != 2) canvas.scale(0.92f, 0.92f, cx, cy)
            when (c.kind) {
                1 -> drawStick(canvas, c, cx, cy, r, a, th, gm, pr)
                2 -> drawDpad(canvas, cx, cy, r, a, th, gm)
                3 -> drawTopPod(canvas, c, cx, cy, r, a, th, gm)
                4 -> drawSystemBtn(canvas, c, cx, cy, r, a, th, gm, pr)
                else -> drawActionBtn(canvas, c, cx, cy, r, a, th, gm, pr)
            }
            canvas.restore()
            if (editMode && selectedCtrlId == c.id) {
                val rx = if (c.id == "POD_TEAM") r * 2.25f else r + dp(6f); val ry = r + dp(6f)
                tmpRect.set(cx - rx, cy - ry, cx + rx, cy + ry)
                glowPaint.strokeWidth = dp(2.4f); glowPaint.color = th.accent2
                canvas.drawRoundRect(tmpRect, dp(10f), dp(10f), glowPaint)
                vecPaint.style = Paint.Style.FILL; vecPaint.color = th.accent2; val d = dp(6f)
                canvas.drawCircle(cx, cy - ry - d, dp(3f), vecPaint); canvas.drawCircle(cx, cy + ry + d, dp(3f), vecPaint)
                canvas.drawCircle(cx - rx - d, cy, dp(3f), vecPaint); canvas.drawCircle(cx + rx + d, cy, dp(3f), vecPaint)
            }
        }
    }

    private fun drawStick(canvas: Canvas, c: CtrlState, cx: Float, cy: Float, r: Float, a: Int, th: ThemeSpec, gm: Float, pr: Boolean) {
        fillPaint.shader = null; fillPaint.color = withAlpha(th.btnFill2, (a * 0.72f).toInt()); canvas.drawCircle(cx, cy, r, fillPaint)
        glowPaint.strokeWidth = dp(2.2f); glowPaint.color = withAlpha(th.accent, ((if (pr) 230 else 130) * gm).toInt()); canvas.drawCircle(cx, cy, r - dp(2f), glowPaint)
        strokePaint.strokeWidth = dp(1.2f); strokePaint.color = withAlpha(th.accent2, (95 * gm).toInt()); canvas.drawCircle(cx, cy, r * 0.58f, strokePaint)
        val kx = cx + stickDx * r * 0.56f; val ky = cy + stickDy * r * 0.56f; val kr = r * 0.42f
        fillPaint.shader = LinearGradient(kx, ky - kr, kx, ky + kr, withAlpha(th.btnFill, a), withAlpha(th.btnFill2, a), Shader.TileMode.CLAMP)
        canvas.drawCircle(kx, ky, kr, fillPaint); fillPaint.shader = null
        glowPaint.strokeWidth = dp(2.5f); glowPaint.color = withAlpha(th.accent2, ((if (pr) 250 else 170) * gm).toInt()); canvas.drawCircle(kx, ky, kr - dp(1f), glowPaint)
    }

    private fun drawDpad(canvas: Canvas, cx: Float, cy: Float, r: Float, a: Int, th: ThemeSpec, gm: Float) {
        fillPaint.shader = null; fillPaint.color = withAlpha(th.btnFill2, (a * 0.42f).toInt()); canvas.drawCircle(cx, cy, r * 1.02f, fillPaint)
        val aw = r * 0.36f; val al = r * 0.94f
        tmpPath.apply {
            reset(); moveTo(cx - aw, cy - al); lineTo(cx + aw, cy - al); lineTo(cx + aw, cy - aw); lineTo(cx + al, cy - aw)
            lineTo(cx + al, cy + aw); lineTo(cx + aw, cy + aw); lineTo(cx + aw, cy + al); lineTo(cx - aw, cy + al)
            lineTo(cx - aw, cy + aw); lineTo(cx - al, cy + aw); lineTo(cx - al, cy - aw); lineTo(cx - aw, cy - aw); close()
        }
        fillPaint.color = withAlpha(th.btnFill, a); canvas.drawPath(tmpPath, fillPaint)
        glowPaint.strokeWidth = dp(2f); glowPaint.color = withAlpha(th.accent, ((if (dpadHat != BluetoothHidService.HAT_NEUTRAL) 235 else 145) * gm).toInt())
        canvas.drawPath(tmpPath, glowPaint)
        vecPaint.style = Paint.Style.FILL; val d = r * 0.64f
        for ((dir, p) in listOf(0 to (cx to cy - d), 2 to (cx + d to cy), 4 to (cx to cy + d), 6 to (cx - d to cy))) {
            val lit = dpadHat == dir || (dir == 0 && (dpadHat == 1 || dpadHat == 7)) || (dir == 2 && (dpadHat == 1 || dpadHat == 3)) ||
                (dir == 4 && (dpadHat == 3 || dpadHat == 5)) || (dir == 6 && (dpadHat == 5 || dpadHat == 7))
            vecPaint.color = withAlpha(if (lit) th.accent2 else th.onBtnText, if (lit) 255 else 110)
            canvas.drawCircle(p.first, p.second, dp(if (lit) 4.5f else 3f), vecPaint)
        }
    }

    private fun drawTopPod(canvas: Canvas, c: CtrlState, cx: Float, cy: Float, r: Float, a: Int, th: ThemeSpec, gm: Float) {
        val wide = c.id == "POD_TEAM" || c.id == "FLIP"
        val rx = if (c.id == "POD_TEAM") r * 2.15f else if (c.id == "FLIP") r * 1.45f else r; val ry = r * 0.92f
        tmpRect.set(cx - rx, cy - ry, cx + rx, cy + ry)
        fillPaint.shader = LinearGradient(cx, cy - ry, cx, cy + ry, withAlpha(th.btnFill, a), withAlpha(th.btnFill2, a), Shader.TileMode.CLAMP)
        if (wide) canvas.drawRoundRect(tmpRect, ry, ry, fillPaint) else canvas.drawCircle(cx, cy, r, fillPaint)
        fillPaint.shader = null
        val ring = when (c.id) {
            "POD_BT" -> when (btState) { BluetoothHidService.STATE_CONNECTED -> 0xFF00E676.toInt(); BluetoothHidService.STATE_CONNECTING -> 0xFFFFB300.toInt(); else -> 0xFFFF3B30.toInt() }
            else -> th.accent
        }
        if (c.id == "POD_BT" && btState == BluetoothHidService.STATE_CONNECTING) {
            glowPaint.strokeWidth = dp(2.2f); glowPaint.color = withAlpha(0xFFFFB300.toInt(), ((140 + 90 * sin(btPulsePhase)) * gm).toInt())
            canvas.drawCircle(cx, cy, r + dp(4f) * (0.5f + 0.5f * sin(btPulsePhase)), glowPaint)
        }
        glowPaint.strokeWidth = dp(1.8f); glowPaint.color = withAlpha(ring, (185 * gm).toInt())
        if (wide) canvas.drawRoundRect(tmpRect, ry, ry, glowPaint) else canvas.drawCircle(cx, cy, r, glowPaint)
        when (c.id) {
            "POD_BT" -> {
                val s = r * 0.52f
                vecPaint.style = Paint.Style.STROKE; vecPaint.strokeWidth = dp(2f); vecPaint.strokeCap = Paint.Cap.ROUND; vecPaint.color = ring
                tmpPath.apply { reset(); moveTo(cx, cy - s); lineTo(cx, cy + s); moveTo(cx - s * 0.55f, cy - s * 0.42f); lineTo(cx + s * 0.55f, cy + s * 0.42f); lineTo(cx, cy + s); moveTo(cx, cy - s); lineTo(cx + s * 0.55f, cy - s * 0.42f); lineTo(cx - s * 0.55f, cy + s * 0.42f) }
                canvas.drawPath(tmpPath, vecPaint)
                if (btState == BluetoothHidService.STATE_DISCONNECTED) { vecPaint.strokeWidth = dp(2.3f); canvas.drawLine(cx - s * 0.85f, cy + s * 0.75f, cx + s * 0.85f, cy - s * 0.75f, vecPaint) }
            }
            "POD_SET" -> {
                val s = r * 0.50f; vecPaint.style = Paint.Style.STROKE; vecPaint.strokeWidth = dp(2f); vecPaint.color = th.onBtnText
                canvas.drawCircle(cx, cy, s * 0.42f, vecPaint)
                for (i in 0 until 8) { val ang = i * 0.785398f; canvas.drawLine(cx + cos(ang) * s * 0.62f, cy + sin(ang) * s * 0.62f, cx + cos(ang) * s * 0.98f, cy + sin(ang) * s * 0.98f, vecPaint) }
            }
            "FLIP" -> {
                txtPaint.color = th.onBtnText; txtPaint.textSize = r * 0.62f
                canvas.drawText(c.label, cx - r * 0.34f, cy + txtPaint.textSize * 0.35f, txtPaint)
                val s = r * 0.34f; val ax = cx + r * 0.52f; vecPaint.style = Paint.Style.STROKE; vecPaint.strokeWidth = dp(1.8f); vecPaint.color = th.accent2
                tmpPath.apply { reset(); moveTo(ax - s, cy - s * 0.35f); lineTo(ax + s, cy - s * 0.35f); lineTo(ax + s * 0.45f, cy - s * 0.85f); moveTo(ax + s, cy + s * 0.35f); lineTo(ax - s, cy + s * 0.35f); lineTo(ax - s * 0.45f, cy + s * 0.85f) }
                canvas.drawPath(tmpPath, vecPaint)
            }
            "POD_TEAM" -> {
                txtPaint.color = th.onBtnText; txtPaint.textSize = r * 0.56f
                canvas.drawText(c.label, cx - r * 0.36f, cy + txtPaint.textSize * 0.35f, txtPaint)
                val s = r * 0.34f; val ax = cx + r * 1.32f; vecPaint.style = Paint.Style.STROKE; vecPaint.strokeWidth = dp(2f); vecPaint.color = th.accent2
                tmpPath.apply { reset(); moveTo(ax - s * 0.35f, cy - s * 0.65f); lineTo(ax + s * 0.45f, cy); lineTo(ax - s * 0.35f, cy + s * 0.65f) }
                canvas.drawPath(tmpPath, vecPaint)
            }
        }
    }

    private fun drawSystemBtn(canvas: Canvas, c: CtrlState, cx: Float, cy: Float, r: Float, a: Int, th: ThemeSpec, gm: Float, pr: Boolean) {
        fillPaint.shader = LinearGradient(cx, cy - r, cx, cy + r, withAlpha(th.btnFill, a), withAlpha(th.btnFill2, a), Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, r, fillPaint); fillPaint.shader = null
        glowPaint.strokeWidth = dp(if (pr) 2.6f else 1.6f); glowPaint.color = withAlpha(if (pr) th.accent2 else th.accent, ((if (pr) 245 else 155) * gm).toInt()); canvas.drawCircle(cx, cy, r, glowPaint)
        when (c.id) {
            "SELECT" -> {
                strokePaint.strokeWidth = dp(1.2f); strokePaint.color = withAlpha(0xFFFFD166.toInt(), (180 * gm).toInt()); canvas.drawCircle(cx, cy, r * 0.78f, strokePaint)
                txtPaint.color = th.onBtnText; txtPaint.textSize = r * 0.38f; canvas.drawText("SELECT", cx, cy + txtPaint.textSize * 0.36f, txtPaint)
            }
            "START" -> {
                vecPaint.style = Paint.Style.FILL; vecPaint.color = th.onBtnText; val s = r * 0.46f
                tmpPath.apply { reset(); moveTo(cx - s * 0.65f, cy - s); lineTo(cx + s, cy); lineTo(cx - s * 0.65f, cy + s); close() }; canvas.drawPath(tmpPath, vecPaint)
            }
            "BACK" -> {
                vecPaint.style = Paint.Style.STROKE; vecPaint.strokeWidth = dp(2.2f); vecPaint.strokeCap = Paint.Cap.ROUND; vecPaint.color = th.onBtnText; val s = r * 0.44f
                tmpPath.apply { reset(); moveTo(cx + s, cy); lineTo(cx - s, cy); moveTo(cx - s * 0.2f, cy - s * 0.7f); lineTo(cx - s, cy); lineTo(cx - s * 0.2f, cy + s * 0.7f) }; canvas.drawPath(tmpPath, vecPaint)
            }
        }
    }

    private fun drawActionBtn(canvas: Canvas, c: CtrlState, cx: Float, cy: Float, r: Float, a: Int, th: ThemeSpec, gm: Float, pr: Boolean) {
        val sp = c.id.startsWith("SP"); val tb = c.id == "TURBO" && turboActive
        fillPaint.shader = LinearGradient(cx, cy - r, cx, cy + r, withAlpha(th.btnFill, a), withAlpha(th.btnFill2, a), Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, r, fillPaint); fillPaint.shader = null
        glowPaint.strokeWidth = dp(if (pr || tb) 3f else 1.7f); glowPaint.color = withAlpha(if (sp || tb) th.accent2 else th.accent, ((if (pr || tb) 245 else 155) * gm).toInt()); canvas.drawCircle(cx, cy, r, glowPaint)
        txtPaint.color = if (tb) th.accent2 else th.onBtnText
        txtPaint.textSize = when { c.label.length >= 5 -> r * 0.44f; c.label.length >= 3 -> r * 0.52f; else -> r * 0.72f }
        canvas.drawText(c.label, cx, cy + txtPaint.textSize * 0.35f, txtPaint)
    }

    private fun hitTest(x: Float, y: Float, incHidden: Boolean): CtrlState? {
        for (c in controls.values.toList().asReversed()) {
            if (!c.visible && !incHidden) continue
            val (cx, cy) = ctrlCenter(c); val r = ctrlRadius(c)
            val rx = if (c.id == "POD_TEAM") r * 2.2f else if (c.id == "FLIP") r * 1.5f else r * 1.18f
            val dx = (x - cx) / rx; val dy = (y - cy) / (r * 1.18f)
            if (dx * dx + dy * dy <= 1f) return c
        }
        return null
    }

    private fun triggerFb(strong: Boolean = false) {
        if (vibStrengthPct > 0) try { vibrator?.vibrate(VibrationEffect.createOneShot(if (strong) 18L else 11L, ((vibStrengthPct / 100f) * (if (strong) 220 else 135)).toInt().coerceIn(1, 255))) } catch (_: Throwable) {}
        if (clickSoundPct > 0) try { audioMgr?.playSoundEffect(AudioManager.FX_KEY_CLICK, clickSoundPct / 100f) } catch (_: Throwable) {}
    }

    override fun onTouchEvent(event: MotionEvent): Boolean {
        val act = event.actionMasked; val idx = event.actionIndex; val pid = event.getPointerId(idx)
        if (editMode) return handleEdit(event, act)
        when (act) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val x = event.getX(idx); val y = event.getY(idx)
                val hit = hitTest(x, y, false) ?: return true
                pointerToCtrl[pid] = hit.id; ctrlDownSet.add(hit.id); triggerFb(hit.id.startsWith("SP"))
                when (hit.id) {
                    "POD_BT" -> callbacks?.onPodBluetoothClick()
                    "POD_SET" -> callbacks?.onPodSettingsClick()
                    "FLIP" -> { facingLeft = !facingLeft; saveGeneralPrefs(); syncDynamicLabels() }
                    "POD_TEAM" -> { activeSlot = (activeSlot + 1) % 3; saveGeneralPrefs(); syncDynamicLabels() }
                    "STICK" -> updateStick(x, y, hit); "DPAD" -> updateDpad(x, y, hit)
                    "BACK" -> BluetoothHidService.instance?.sendConsumerBack(true)
                    "FF" -> BluetoothHidService.instance?.sendKeyboardKey(BluetoothHidService.KEY_SPACE, true)
                    "TURBO" -> {
                        turboActive = !turboActive; macroHandler.removeCallbacks(turboTick)
                        if (turboActive) { turboPhase = true; macroHandler.post(turboTick) } else { turboPhase = false; pushCurrentReport() }
                    }
                    "SP1", "SP2", "SP3" -> {
                        val mv = MacroEngine.getMoves(selectedGameId, activeFighter())
                        val seq = getCustomMacro(hit.id).ifEmpty { when (hit.id) { "SP1" -> mv.sp1; "SP2" -> mv.sp2; else -> mv.sp3 } }
                        if (seq.isNotEmpty()) MacroEngine.playHold(macroHandler, seq, facingLeft, safeMacroTiming)
                    }
                    else -> pushCurrentReport()
                }
                invalidate()
            }
            MotionEvent.ACTION_MOVE -> for (i in 0 until event.pointerCount) {
                val cid = pointerToCtrl[event.getPointerId(i)] ?: continue; val c = controls[cid] ?: continue
                if (cid == "STICK") updateStick(event.getX(i), event.getY(i), c) else if (cid == "DPAD") updateDpad(event.getX(i), event.getY(i), c)
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> {
                val cid = pointerToCtrl.remove(pid)
                if (cid != null && !pointerToCtrl.values.contains(cid)) {
                    ctrlDownSet.remove(cid)
                    when (cid) {
                        "STICK" -> { stickDx = 0f; stickDy = 0f; stickLastOct = -1; if (!MacroEngine.isMacroRunning) pushCurrentReport() }
                        "DPAD" -> { dpadHat = BluetoothHidService.HAT_NEUTRAL; if (!MacroEngine.isMacroRunning) pushCurrentReport() }
                        "BACK" -> BluetoothHidService.instance?.sendConsumerBack(false)
                        "FF" -> BluetoothHidService.instance?.sendKeyboardKey(BluetoothHidService.KEY_SPACE, false)
                        "SP1", "SP2", "SP3" -> MacroEngine.releaseHold(macroHandler)
                        else -> if (!MacroEngine.isMacroRunning) pushCurrentReport()
                    }
                }
                invalidate()
            }
            MotionEvent.ACTION_CANCEL -> releaseAllInputs()
        }
        return true
    }

    private fun handleEdit(ev: MotionEvent, act: Int): Boolean {
        when (act) {
            MotionEvent.ACTION_DOWN -> hitTest(ev.x, ev.y, true)?.let {
                selectedCtrlId = it.id; editDragId = it.id; editLastX = ev.x; editLastY = ev.y
                callbacks?.onEditSelectionChanged(it); invalidate()
            }
            MotionEvent.ACTION_MOVE -> {
                val c = controls[editDragId ?: return true] ?: return true
                val uw = (width - safeInsetLeft - safeInsetRight - dp(24f)).coerceAtLeast(1f)
                val uh = (height - safeInsetTop - dp(16f)).coerceAtLeast(1f)
                var nx = (c.cx + (ev.x - editLastX) / uw).coerceIn(0.04f, 0.96f)
                var ny = (c.cy + (ev.y - editLastY) / uh).coerceIn(0.06f, 0.94f)
                if (gridSnap) {
                    val gx = dp(24f) / uw; val gy = dp(24f) / uh
                    nx = (Math.round(nx / gx) * gx).coerceIn(0.04f, 0.96f); ny = (Math.round(ny / gy) * gy).coerceIn(0.06f, 0.94f)
                }
                c.cx = nx; c.cy = ny; editLastX = ev.x; editLastY = ev.y; invalidate()
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> editDragId = null
        }
        return true
    }

    private fun updateStick(x: Float, y: Float, c: CtrlState) {
        val (cx, cy) = ctrlCenter(c); val r = ctrlRadius(c) * 0.72f
        var dx = (x - cx) / r; var dy = (y - cy) / r; val d = hypot(dx.toDouble(), dy.toDouble()).toFloat()
        if (d > 1f) { dx /= d; dy /= d }
        val dz = deadzonePct / 100f; val sens = sensitivityPct / 100f
        if (d < dz) { stickDx = 0f; stickDy = 0f; stickLastOct = -1 } else {
            val sc = (((d - dz) / (1f - dz)) * sens).coerceIn(0f, 1f); val ang = atan2(dy.toDouble(), dx.toDouble())
            stickDx = (cos(ang) * sc).toFloat(); stickDy = (sin(ang) * sc).toFloat()
            val oct = ((Math.toDegrees(ang) + 382.5) % 360.0 / 45.0).toInt()
            if (oct != stickLastOct) { stickLastOct = oct; if (vibStrengthPct > 0) triggerFb(false) }
        }
        if (!MacroEngine.isMacroRunning) pushCurrentReport(); invalidate()
    }

    private fun updateDpad(x: Float, y: Float, c: CtrlState) {
        val (cx, cy) = ctrlCenter(c); val r = ctrlRadius(c); val dx = x - cx; val dy = y - cy
        val nh = if (hypot(dx.toDouble(), dy.toDouble()) < r * 0.16) BluetoothHidService.HAT_NEUTRAL
        else (((Math.toDegrees(atan2(dy.toDouble(), dx.toDouble())) + 450.0) % 360.0 + 22.5) / 45.0).toInt() % 8
        val now = System.currentTimeMillis()
        if (nh != dpadHat && (now - lastDpadTime >= 18L || nh == BluetoothHidService.HAT_NEUTRAL)) {
            dpadHat = nh; lastDpadTime = now; if (nh != BluetoothHidService.HAT_NEUTRAL) triggerFb(false)
            if (!MacroEngine.isMacroRunning) pushCurrentReport(); invalidate()
        }
    }

    private fun pushCurrentReport() {
        var btns = 0
        for (id in ctrlDownSet) btns = btns or when (id) {
            "A" -> BluetoothHidService.BTN_A; "B" -> BluetoothHidService.BTN_B
            "C", "X" -> BluetoothHidService.BTN_C; "D", "Y" -> BluetoothHidService.BTN_D
            "L1" -> BluetoothHidService.BTN_L1; "L2" -> BluetoothHidService.BTN_L2
            "R1" -> BluetoothHidService.BTN_R1; "R2" -> BluetoothHidService.BTN_R2
            "SELECT" -> BluetoothHidService.BTN_SELECT; "START" -> BluetoothHidService.BTN_START; "BACK" -> BluetoothHidService.BTN_BACK
            "AB" -> BluetoothHidService.BTN_A or BluetoothHidService.BTN_B; "BC" -> BluetoothHidService.BTN_B or BluetoothHidService.BTN_C
            "CD" -> BluetoothHidService.BTN_C or BluetoothHidService.BTN_D; "AC" -> BluetoothHidService.BTN_A or BluetoothHidService.BTN_C
            "BD" -> BluetoothHidService.BTN_B or BluetoothHidService.BTN_D; "ABC" -> BluetoothHidService.BTN_A or BluetoothHidService.BTN_B or BluetoothHidService.BTN_C
            else -> 0
        }
        if (turboActive && turboPhase) btns = btns or BluetoothHidService.BTN_A
        val hat: Int; val ax: Int; val ay: Int
        if (controllerMode == MODE_STANDARD && stdUseDpad) { hat = dpadHat; val xy = MacroEngine.hatToXy(dpadHat); ax = xy.first; ay = xy.second }
        else { hat = BluetoothHidService.HAT_NEUTRAL; ax = (stickDx * 127f).toInt().coerceIn(-127, 127); ay = (stickDy * 127f).toInt().coerceIn(-127, 127) }
        BluetoothHidService.instance?.sendGamepad(btns, hat, ax, ay, 0)
    }

    fun releaseAllInputs() {
        pointerToCtrl.clear(); ctrlDownSet.clear(); stickDx = 0f; stickDy = 0f; stickLastOct = -1
        dpadHat = BluetoothHidService.HAT_NEUTRAL; turboActive = false; turboPhase = false
        macroHandler.removeCallbacks(turboTick); MacroEngine.releaseHold(macroHandler)
        BluetoothHidService.instance?.sendNeutralAll(); invalidate()
    }
}
'''

MAIN_ACTIVITY_KT = r'''package com.neonpad.gamepad

import android.Manifest
import android.animation.AnimatorSet
import android.animation.ObjectAnimator
import android.app.Activity
import android.app.Dialog
import android.bluetooth.*
import android.content.*
import android.content.pm.*
import android.graphics.*
import android.graphics.drawable.*
import android.media.AudioManager
import android.os.*
import android.provider.Settings
import android.text.*
import android.view.*
import android.widget.*

class MainActivity : Activity(), GamepadCanvasView.HostCallbacks, BluetoothHidService.Listener {
    private lateinit var rootFrame: FrameLayout
    private lateinit var canvas: GamepadCanvasView
    private var editBar: LinearLayout? = null
    private var editSizeText: TextView? = null; private var editAlphaText: TextView? = null
    private var editHideBtn: TextView? = null; private var editGridBtn: View? = null
    private var hidService: BluetoothHidService? = null; private var serviceBound = false
    private var activeSettingsDialog: Dialog? = null; private var dialogRefreshFn: (() -> Unit)? = null
    private var activeBtDialog: Dialog? = null; private var btListContainer: LinearLayout? = null
    private val discoveredDevices = LinkedHashMap<String, BluetoothDevice>()

    private val btReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            when (intent?.action) {
                BluetoothDevice.ACTION_FOUND -> {
                    @Suppress("DEPRECATION")
                    intent.getParcelableExtra<BluetoothDevice>(BluetoothDevice.EXTRA_DEVICE)?.let { discoveredDevices[it.address] = it; refreshBtList() }
                }
                BluetoothDevice.ACTION_BOND_STATE_CHANGED, BluetoothHidDevice.ACTION_CONNECTION_STATE_CHANGED -> refreshBtList()
            }
        }
    }

    private val svcConn = object : ServiceConnection {
        override fun onServiceConnected(n: ComponentName?, b: IBinder?) {
            val s = (b as? BluetoothHidService.LocalBinder)?.getService()
            hidService = s; serviceBound = s != null; s?.listener = this@MainActivity; s?.initHidProfile()
            canvas.setBtConnState(s?.connState ?: BluetoothHidService.STATE_DISCONNECTED)
        }
        override fun onServiceDisconnected(n: ComponentName?) { hidService = null; serviceBound = false; canvas.setBtConnState(BluetoothHidService.STATE_DISCONNECTED) }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= 28) window.attributes.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        rootFrame = FrameLayout(this); canvas = GamepadCanvasView(this).apply { callbacks = this@MainActivity }
        rootFrame.addView(canvas, FrameLayout.LayoutParams(-1, -1)); setContentView(rootFrame)
        rootFrame.setOnApplyWindowInsetsListener { _, ins ->
            if (Build.VERSION.SDK_INT >= 28) ins.displayCutout?.let {
                canvas.safeInsetTop = it.safeInsetTop.toFloat(); canvas.safeInsetLeft = it.safeInsetLeft.toFloat(); canvas.safeInsetRight = it.safeInsetRight.toFloat()
            }
            canvas.invalidate(); ins
        }
        applyImmersive(); requestBtPermissions(); bindAndStartHid()
        val f = IntentFilter().apply { addAction(BluetoothDevice.ACTION_FOUND); addAction(BluetoothDevice.ACTION_BOND_STATE_CHANGED); addAction(BluetoothHidDevice.ACTION_CONNECTION_STATE_CHANGED) }
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(btReceiver, f, Context.RECEIVER_EXPORTED) else registerReceiver(btReceiver, f)
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) { super.onWindowFocusChanged(hasFocus); if (hasFocus) applyImmersive() }
    private fun applyImmersive() {
        if (Build.VERSION.SDK_INT >= 30) {
            window.setDecorFitsSystemWindows(false)
            window.insetsController?.let { it.hide(WindowInsets.Type.statusBars() or WindowInsets.Type.navigationBars()); it.systemBarsBehavior = WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE }
        } else {
            @Suppress("DEPRECATION")
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or View.SYSTEM_UI_FLAG_FULLSCREEN or View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_LAYOUT_STABLE
        }
    }

    private fun requestBtPermissions() {
        val req = ArrayList<String>()
        if (Build.VERSION.SDK_INT >= 31) listOf(Manifest.permission.BLUETOOTH_CONNECT, Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_ADVERTISE).forEach { if (checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED) req.add(it) }
        if (checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION) != PackageManager.PERMISSION_GRANTED) req.add(Manifest.permission.ACCESS_FINE_LOCATION)
        if (req.isNotEmpty()) requestPermissions(req.toTypedArray(), 901)
    }
    override fun onRequestPermissionsResult(rc: Int, p: Array<out String>, g: IntArray) { super.onRequestPermissionsResult(rc, p, g); hidService?.initHidProfile() }

    private fun bindAndStartHid() {
        val i = Intent(this, BluetoothHidService::class.java)
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i) else startService(i)
        bindService(i, svcConn, Context.BIND_AUTO_CREATE)
    }

    override fun onDestroy() {
        try { unregisterReceiver(btReceiver) } catch (_: Throwable) {}
        if (serviceBound) { unbindService(svcConn); serviceBound = false }
        super.onDestroy()
    }
    override fun onHidStateChanged(state: Int, deviceName: String?) { canvas.setBtConnState(state); refreshBtList() }
    override fun onPodBluetoothClick() = showBluetoothDialog()
    override fun onPodSettingsClick() = showSettingsDialog()
    override fun onEditSelectionChanged(ctrl: GamepadCanvasView.CtrlState?) {
        editSizeText?.text = if (ctrl != null) "${(ctrl.scale * 100).toInt()}%" else "100%"
        editAlphaText?.text = if (ctrl != null) "${(ctrl.alpha * 100).toInt()}%" else "94%"
        editHideBtn?.text = if (ctrl == null || ctrl.visible) "Hide" else "Show"
        editGridBtn?.invalidate()
    }

    private fun dp(v: Float) = (v * resources.displayMetrics.density).toInt()
    private fun dpf(v: Float) = v * resources.displayMetrics.density
    private fun withAlpha(c: Int, a: Int) = (a.coerceIn(0, 255) shl 24) or (c and 0x00FFFFFF)
    private fun roundBox(f1: Int, s: Int, r: Float, f2: Int = f1) = GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM, intArrayOf(f1, f2)).apply { cornerRadius = dpf(r); setStroke(dp(1f), s) }
    private fun pressAnim(v: View) {
        v.setOnTouchListener { vw, ev ->
            when (ev.actionMasked) { MotionEvent.ACTION_DOWN -> vw.animate().scaleX(0.94f).scaleY(0.94f).setDuration(70L).start(); MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> vw.animate().scaleX(1f).scaleY(1f).setDuration(100L).start() }
            false
        }
    }
    private fun animIn(v: View) {
        v.alpha = 0f; v.scaleX = 0.92f; v.scaleY = 0.92f
        AnimatorSet().apply { playTogether(ObjectAnimator.ofFloat(v, "alpha", 0f, 1f), ObjectAnimator.ofFloat(v, "scaleX", 0.92f, 1f), ObjectAnimator.ofFloat(v, "scaleY", 0.92f, 1f)); duration = 180L; start() }
    }

    private fun showEditBar() {
        removeEditBar(); val th = canvas.currentTheme()
        val bar = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
            background = roundBox(withAlpha(th.btnFill, 235), withAlpha(th.accent, 180), 20f, withAlpha(th.btnFill2, 240))
            setPadding(dp(10f), dp(6f), dp(10f), dp(6f)); elevation = dpf(16f)
        }
        val gridBtn = object : View(this) {
            val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = dpf(1.8f); strokeCap = Paint.Cap.ROUND }
            override fun onDraw(c: Canvas) {
                p.color = if (canvas.gridSnap) canvas.currentTheme().accent2 else withAlpha(canvas.currentTheme().onBtnText, 120)
                val w = width.toFloat(); val h = height.toFloat(); val m = dpf(6f)
                c.drawLine(w * 0.37f, m, w * 0.37f, h - m, p); c.drawLine(w * 0.63f, m, w * 0.63f, h - m, p)
                c.drawLine(m, h * 0.37f, w - m, h * 0.37f, p); c.drawLine(m, h * 0.63f, w - m, h * 0.63f, p)
            }
        }.apply {
            layoutParams = LinearLayout.LayoutParams(dp(32f), dp(32f)).apply { rightMargin = dp(6f) }
            setOnClickListener { canvas.gridSnap = !canvas.gridSnap; invalidate(); canvas.invalidate() }; pressAnim(this)
        }
        editGridBtn = gridBtn; bar.addView(gridBtn)

        val sz = makeStepper("Size", th, { canvas.getSelectedCtrl()?.let { it.scale = (it.scale - 0.08f).coerceIn(0.55f, 1.75f); onEditSelectionChanged(it); canvas.invalidate() } },
            { canvas.getSelectedCtrl()?.let { it.scale = (it.scale + 0.08f).coerceIn(0.55f, 1.75f); onEditSelectionChanged(it); canvas.invalidate() } })
        editSizeText = sz.second; bar.addView(sz.first)
        val op = makeStepper("Op", th, { canvas.getSelectedCtrl()?.let { it.alpha = (it.alpha - 0.06f).coerceIn(0.25f, 1f); onEditSelectionChanged(it); canvas.invalidate() } },
            { canvas.getSelectedCtrl()?.let { it.alpha = (it.alpha + 0.06f).coerceIn(0.25f, 1f); onEditSelectionChanged(it); canvas.invalidate() } })
        editAlphaText = op.second; bar.addView(op.first)

        val hideBtn = TextView(this).apply {
            text = "Hide"; setTextColor(th.onBtnText); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
            background = roundBox(withAlpha(th.btnFill2, 230), withAlpha(th.accent, 130), 12f); setPadding(dp(10f), dp(6f), dp(10f), dp(6f))
            layoutParams = LinearLayout.LayoutParams(-2, dp(32f)).apply { rightMargin = dp(6f) }
            setOnClickListener { canvas.selectedCtrlId?.let { canvas.toggleCtrlVisible(it) } }; pressAnim(this)
        }
        editHideBtn = hideBtn; bar.addView(hideBtn)

        if (canvas.controllerMode == GamepadCanvasView.MODE_ARCADE) {
            bar.addView(TextView(this).apply {
                text = "+ Keys"; setTextColor(th.accent2); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
                background = roundBox(withAlpha(th.btnFill2, 230), withAlpha(th.accent2, 160), 12f); setPadding(dp(10f), dp(6f), dp(10f), dp(6f))
                layoutParams = LinearLayout.LayoutParams(-2, dp(32f)).apply { rightMargin = dp(6f) }
                setOnClickListener { v ->
                    PopupMenu(this@MainActivity, v).apply {
                        menu.add(0, 1, 0, "Toggle AC"); menu.add(0, 2, 1, "Toggle BD"); menu.add(0, 3, 2, "Toggle ABC")
                        setOnMenuItemClickListener { m -> when (m.itemId) { 1 -> canvas.toggleCtrlVisible("AC"); 2 -> canvas.toggleCtrlVisible("BD"); else -> canvas.toggleCtrlVisible("ABC") }; true }
                        show()
                    }
                }; pressAnim(this)
            })
        }
        bar.addView(vecIconBtn(0, th.onBtnText, withAlpha(th.btnFill2, 230)) { canvas.resetCurrentLayout() })
        bar.addView(vecIconBtn(1, 0xFFFF5252.toInt(), withAlpha(th.btnFill2, 230)) { canvas.exitEditMode(false); removeEditBar() })
        bar.addView(vecIconBtn(2, 0xFF00E676.toInt(), withAlpha(th.btnFill2, 230)) { canvas.exitEditMode(true); removeEditBar() })
        editBar = bar
        rootFrame.addView(bar, FrameLayout.LayoutParams(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply { topMargin = dp(8f) + canvas.safeInsetTop.toInt() })
        onEditSelectionChanged(canvas.getSelectedCtrl())
    }
    private fun removeEditBar() { editBar?.let { rootFrame.removeView(it) }; editBar = null }

    private fun makeStepper(lbl: String, th: GamepadCanvasView.ThemeSpec, m: () -> Unit, p: () -> Unit): Pair<LinearLayout, TextView> {
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
            background = roundBox(withAlpha(th.btnFill2, 230), withAlpha(th.accent, 130), 12f); setPadding(dp(6f), dp(2f), dp(6f), dp(2f))
            layoutParams = LinearLayout.LayoutParams(-2, dp(32f)).apply { rightMargin = dp(6f) }
        }
        val valTv = TextView(this).apply { text = "100%"; setTextColor(th.onBtnText); textSize = 11.5f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(3f), 0, dp(3f), 0) }
        box.addView(TextView(this).apply { text = "$lbl "; setTextColor(withAlpha(th.onBtnText, 180)); textSize = 11f })
        box.addView(TextView(this).apply { text = " - "; setTextColor(th.accent2); textSize = 15f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(4f), 0, dp(4f), 0); setOnClickListener { m() }; pressAnim(this) })
        box.addView(valTv)
        box.addView(TextView(this).apply { text = " + "; setTextColor(th.accent2); textSize = 15f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(4f), 0, dp(4f), 0); setOnClickListener { p() }; pressAnim(this) })
        return box to valTv
    }

    private fun vecIconBtn(kind: Int, col: Int, bg: Int, onClick: () -> Unit) = object : View(this) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = dpf(2f); strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND; color = col }
        val path = Path()
        override fun onDraw(c: Canvas) {
            val cx = width / 2f; val cy = height / 2f; val s = dpf(6.5f); path.reset()
            when (kind) {
                0 -> { path.addArc(cx - s, cy - s, cx + s, cy + s, 45f, 270f); path.moveTo(cx + s * 0.45f, cy - s * 1.05f); path.lineTo(cx + s * 0.95f, cy - s * 0.65f); path.lineTo(cx + s * 0.35f, cy - s * 0.45f) }
                1 -> { path.moveTo(cx - s * 0.75f, cy - s * 0.75f); path.lineTo(cx + s * 0.75f, cy + s * 0.75f); path.moveTo(cx + s * 0.75f, cy - s * 0.75f); path.lineTo(cx - s * 0.75f, cy + s * 0.75f) }
                else -> { path.moveTo(cx - s * 0.85f, cy + s * 0.05f); path.lineTo(cx - s * 0.2f, cy + s * 0.75f); path.lineTo(cx + s * 0.9f, cy - s * 0.7f) }
            }
            c.drawPath(path, p)
        }
    }.apply { background = roundBox(bg, withAlpha(col, 150), 12f); layoutParams = LinearLayout.LayoutParams(dp(34f), dp(32f)).apply { rightMargin = if (kind < 2) dp(5f) else 0 }; setOnClickListener { onClick() }; pressAnim(this) }

    private fun showBluetoothDialog() {
        activeBtDialog?.dismiss()
        val dlg = Dialog(this).apply { requestWindowFeature(Window.FEATURE_NO_TITLE); window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT)); setCanceledOnTouchOutside(true) }
        val th = canvas.currentTheme()
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; background = roundBox(withAlpha(th.btnFill, 244), withAlpha(th.accent, 190), 20f, withAlpha(th.btnFill2, 248))
            setPadding(dp(18f), dp(14f), dp(18f), dp(14f)); elevation = dpf(24f)
        }
        val hdr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        hdr.addView(TextView(this).apply { text = "Bluetooth TV & Devices"; setTextColor(th.onBtnText); textSize = 16f; typeface = Typeface.DEFAULT_BOLD; layoutParams = LinearLayout.LayoutParams(0, -2, 1f) })
        hdr.addView(TextView(this).apply { text = "X"; setTextColor(th.onBtnText); textSize = 14f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; background = roundBox(withAlpha(th.btnFill2, 220), withAlpha(th.accent, 150), 14f); layoutParams = LinearLayout.LayoutParams(dp(30f), dp(30f)); setOnClickListener { dlg.dismiss() }; pressAnim(this) })
        card.addView(hdr)
        val lc = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(10f), 0, dp(10f)) }
        btListContainer = lc; card.addView(ScrollView(this).apply { layoutParams = LinearLayout.LayoutParams(-1, dp(190f)); addView(lc) })
        val foot = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        foot.addView(actChip("Scan", th.accent2, th.btnFill2) {
            requestBtPermissions()
            val ad = (getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager)?.adapter
            if (hidService?.hasBtConnectPerm() == true) try { ad?.cancelDiscovery(); ad?.startDiscovery() } catch (_: SecurityException) {}
        })
        foot.addView(actChip("Reconnect Last TV", th.accent, th.btnFill2) { hidService?.reconnectLastDevice(); dlg.dismiss() })
        foot.addView(actChip("BT Settings", th.onBtnText, th.btnFill2) { try { startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS)) } catch (_: Throwable) {} })
        card.addView(foot)
        dlg.setContentView(FrameLayout(this).apply { addView(card, FrameLayout.LayoutParams(dp(440f), -2, Gravity.CENTER)) })
        dlg.window?.setLayout(-1, -2); activeBtDialog = dlg; refreshBtList(); dlg.show(); animIn(card)
    }

    private fun refreshBtList() {
        val box = btListContainer ?: return; box.removeAllViews(); val th = canvas.currentTheme()
        val merged = LinkedHashMap<String, BluetoothDevice>()
        (hidService?.getBondedDevices() ?: emptyList()).forEach { merged[it.address] = it }
        discoveredDevices.forEach { (k, v) -> merged.putIfAbsent(k, v) }
        if (merged.isEmpty()) {
            box.addView(TextView(this).apply { text = "No devices found. Tap Scan or BT Settings."; setTextColor(withAlpha(th.onBtnText, 180)); textSize = 13f; setPadding(dp(6f), dp(14f), dp(6f), dp(14f)) })
            return
        }
        val last = hidService?.getLastDeviceAddress()
        for (d in merged.values) {
            val nm = try { if (hidService?.hasBtConnectPerm() == true) d.name ?: d.address else d.address } catch (_: SecurityException) { d.address }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
                background = roundBox(withAlpha(th.btnFill2, 215), withAlpha(if (d.address == last) th.accent2 else th.accent, 130), 12f)
                setPadding(dp(12f), dp(9f), dp(12f), dp(9f)); layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6f) }
            }
            row.addView(TextView(this).apply { text = if (d.address == last) "$nm (Last TV)" else nm; setTextColor(th.onBtnText); textSize = 13.5f; typeface = Typeface.DEFAULT_BOLD; layoutParams = LinearLayout.LayoutParams(0, -2, 1f) })
            row.addView(TextView(this).apply { text = "Connect"; setTextColor(th.accent2); textSize = 12.5f; typeface = Typeface.DEFAULT_BOLD })
            row.setOnClickListener { hidService?.connectDevice(d); activeBtDialog?.dismiss() }; pressAnim(row); box.addView(row)
        }
    }

    private fun showSettingsDialog() {
        activeSettingsDialog?.dismiss()
        val dlg = Dialog(this).apply { requestWindowFeature(Window.FEATURE_NO_TITLE); window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT)); setCanceledOnTouchOutside(false) }
        var curTab = 0; var macroOpen = false; var macroSlot = "SP1"
        val maxW = minOf(dp(540f), (resources.displayMetrics.widthPixels * 0.90f).toInt())
        val maxH = (resources.displayMetrics.heightPixels * 0.88f).toInt()
        val card = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; elevation = dpf(24f); setPadding(dp(16f), dp(12f), dp(16f), dp(12f)) }
        val hdr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        val titleTv = TextView(this).apply { text = "TV GAMEPAD Settings"; textSize = 16f; typeface = Typeface.DEFAULT_BOLD; layoutParams = LinearLayout.LayoutParams(0, -2, 1f) }
        val closeBtn = TextView(this).apply { text = "X"; textSize = 14f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; layoutParams = LinearLayout.LayoutParams(dp(32f), dp(32f)); setOnClickListener { dlg.dismiss() }; pressAnim(this) }
        hdr.addView(titleTv); hdr.addView(closeBtn); card.addView(hdr)

        val tabBar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8f); bottomMargin = dp(8f) } }
        val tabBtns = ArrayList<TextView>(); val body = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val exitBtn = Button(this).apply {
            text = "Exit App"; textSize = 13f; typeface = Typeface.DEFAULT_BOLD; isAllCaps = false; setTextColor(0xFFFFD6D6.toInt())
            background = roundBox(0xFF7A111E.toInt(), 0xFFFF4D64.toInt(), 14f, 0xFF4F0912.toInt())
            layoutParams = LinearLayout.LayoutParams(-1, dp(40f)).apply { topMargin = dp(8f) }
            setOnClickListener { dlg.dismiss(); canvas.releaseAllInputs(); hidService?.shutdownCleanly(); finishAffinity() }; pressAnim(this)
        }

        fun render() {
            val th = canvas.currentTheme()
            card.background = roundBox(withAlpha(th.btnFill, 242), withAlpha(th.accent, 200), 22f, withAlpha(th.btnFill2, 248))
            titleTv.setTextColor(th.onBtnText); closeBtn.setTextColor(th.onBtnText); closeBtn.background = roundBox(withAlpha(th.btnFill2, 230), withAlpha(th.accent, 150), 16f)
            for (i in tabBtns.indices) {
                val act = i == curTab
                tabBtns[i].setTextColor(if (act) th.accent2 else withAlpha(th.onBtnText, 185))
                tabBtns[i].background = if (act) roundBox(withAlpha(th.btnFill2, 250), th.accent2, 12f, withAlpha(th.btnFill, 210)) else roundBox(withAlpha(th.btnFill, 140), withAlpha(th.accent, 70), 12f)
            }
            body.removeAllViews()
            when (curTab) {
                0 -> buildGameTab(body, th, macroOpen, macroSlot, { macroOpen = !macroOpen; render() }, { macroSlot = it; render() }, { render() })
                1 -> buildControlsTab(body, th, dlg) { render() }
                2 -> buildFeelTab(body, th) { render() }
                3 -> buildThemesTab(body, th) { render() }
            }
        }

        val names = listOf("Game & Team", "Controls", "Feel & Sliders", "Themes")
        for (i in names.indices) {
            val tb = TextView(this).apply {
                text = names[i]; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(4f), dp(8f), dp(4f), dp(8f))
                layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { if (i < 3) rightMargin = dp(5f) }
                setOnClickListener { curTab = i; render() }; pressAnim(this)
            }
            tabBtns.add(tb); tabBar.addView(tb)
        }
        card.addView(tabBar); card.addView(ScrollView(this).apply { layoutParams = LinearLayout.LayoutParams(-1, 0, 1f); addView(body) }); card.addView(exitBtn)
        dlg.setContentView(FrameLayout(this).apply { addView(card, FrameLayout.LayoutParams(maxW, maxH, Gravity.CENTER)) })
        dlg.window?.setLayout(-1, -1); activeSettingsDialog = dlg; dialogRefreshFn = { render() }; render(); dlg.show(); animIn(card)
    }

    private fun buildGameTab(box: LinearLayout, th: GamepadCanvasView.ThemeSpec, mOpen: Boolean, mSlot: String, onTM: () -> Unit, onMS: (String) -> Unit, onRef: () -> Unit) {
        box.addView(secLbl("Controller Mode", th))
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            addView(choiceChip("Arcade Fighting", canvas.controllerMode == GamepadCanvasView.MODE_ARCADE, th) { canvas.controllerMode = 0; canvas.saveGeneralPrefs(); canvas.loadLayout(); onRef() })
            addView(choiceChip("Standard Gamepad", canvas.controllerMode == GamepadCanvasView.MODE_STANDARD, th) { canvas.controllerMode = 1; canvas.saveGeneralPrefs(); canvas.loadLayout(); onRef() })
        })
        if (canvas.controllerMode == GamepadCanvasView.MODE_STANDARD) {
            box.addView(secLbl("Left Control (Standard Mode)", th))
            box.addView(LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL
                addView(choiceChip("Analog Stick", !canvas.stdUseDpad, th) { canvas.stdUseDpad = false; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() })
                addView(choiceChip("8-Way D-Pad", canvas.stdUseDpad, th) { canvas.stdUseDpad = true; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() })
            })
            return
        }
        box.addView(secLbl("Game / Edition (Auto-Saved)", th))
        box.addView(wrapChips(MacroEngine.GAMES.map { g -> Triple(g.label, g.id == canvas.selectedGameId) { canvas.selectedGameId = g.id; canvas.activeSlot = 0; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() } }, th))
        val team = canvas.getTeam()
        box.addView(secLbl("3-Player Team (Auto-Clear & Advance)", th))
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            for (s in 0..2) addView(choiceChip("P${s + 1}: ${team[s]}", canvas.activeSlot == s, th) { canvas.activeSlot = s; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() })
        })
        val searchEt = EditText(this).apply {
            hint = "Search fighter (KYO, IOR, K-99)..."; setHintTextColor(withAlpha(th.onBtnText, 120)); setTextColor(th.onBtnText); textSize = 13f; isSingleLine = true
            background = roundBox(withAlpha(th.btnFill2, 235), withAlpha(th.accent, 140), 12f); setPadding(dp(12f), dp(8f), dp(12f), dp(8f))
            layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(8f); bottomMargin = dp(6f) }
        }
        box.addView(searchEt)
        val resRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        box.addView(HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; addView(resRow) })
        fun fillRes(q: String) {
            resRow.removeAllViews()
            for (code in MacroEngine.filterFighters(canvas.selectedGameId, q)) {
                resRow.addView(TextView(this).apply {
                    text = code; textSize = 12.5f; typeface = Typeface.DEFAULT_BOLD; setTextColor(th.onBtnText)
                    background = roundBox(withAlpha(th.btnFill2, 225), withAlpha(th.accent2, 150), 10f); setPadding(dp(12f), dp(7f), dp(12f), dp(7f))
                    layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6f) }
                    setOnClickListener {
                        val t = canvas.getTeam(); t[canvas.activeSlot] = code; canvas.saveTeam(t)
                        canvas.activeSlot = (canvas.activeSlot + 1) % 3; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); searchEt.setText(""); onRef()
                    }; pressAnim(this)
                })
            }
        }
        fillRes("")
        searchEt.addTextChangedListener(object : TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) { fillRes(s?.toString() ?: "") }
            override fun afterTextChanged(s: Editable?) {}
        })
        box.addView(TextView(this).apply {
            text = if (mOpen) "- Hide Custom Macro Editor" else "+ Create / Edit Custom Macro (${canvas.activeFighter()})"
            setTextColor(th.accent2); textSize = 13f; typeface = Typeface.DEFAULT_BOLD
            background = roundBox(withAlpha(th.btnFill2, 210), withAlpha(th.accent, 140), 12f); setPadding(dp(12f), dp(9f), dp(12f), dp(9f))
            layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10f) }
            setOnClickListener { onTM() }; pressAnim(this)
        })
        if (mOpen) {
            val g = MacroEngine.getGame(canvas.selectedGameId)
            box.addView(LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6f) }
                listOf("SP1" to g.spLabels.getOrElse(0) { "SP1" }, "SP2" to g.spLabels.getOrElse(1) { "SP2" }, "SP3" to g.spLabels.getOrElse(2) { "SP3" }).forEach { (k, l) -> addView(choiceChip(l, mSlot == k, th) { onMS(k) }) }
            })
            val mv = MacroEngine.getMoves(canvas.selectedGameId, canvas.activeFighter())
            val ex = canvas.getCustomMacro(mSlot).ifEmpty { when (mSlot) { "SP1" -> mv.sp1; "SP2" -> mv.sp2; else -> mv.sp3 } }
            val met = EditText(this).apply {
                setText(ex); hint = "Syntax: D,DR,R,D,DR,R+AC"; setHintTextColor(withAlpha(th.onBtnText, 120)); setTextColor(th.onBtnText); textSize = 12.5f
                background = roundBox(withAlpha(th.btnFill2, 235), withAlpha(th.accent, 140), 10f); setPadding(dp(10f), dp(8f), dp(10f), dp(8f))
                layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6f) }
            }
            box.addView(met)
            box.addView(wrapChips(listOf("D","DR","R","DL","L","U","A","B","C","D","AC","BD","AB","BC","CD","+").map { tok ->
                Triple(tok, false) {
                    val cur = met.text.toString(); val sep = if (cur.isEmpty() || cur.endsWith(",") || cur.endsWith("+") || tok == "+") "" else ","
                    met.setText("$cur$sep$tok"); met.setSelection(met.text.length)
                }
            }, th))
            box.addView(LinearLayout(this).apply {
                orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6f) }
                addView(actChip("Clear", 0xFFFF7070.toInt(), th.btnFill2) { met.setText("") })
                addView(actChip("Save", 0xFF00E676.toInt(), th.btnFill2) { canvas.saveCustomMacro(mSlot, met.text.toString()); canvas.syncDynamicLabels() })
                addView(actChip("Test", th.accent2, th.btnFill2) { MacroEngine.playTestOnce(Handler(Looper.getMainLooper()), met.text.toString(), canvas.facingLeft, canvas.safeMacroTiming) })
            })
        }
    }

    private fun buildControlsTab(box: LinearLayout, th: GamepadCanvasView.ThemeSpec, dlg: Dialog, onRef: () -> Unit) {
        box.addView(secLbl("Layout Customization", th))
        box.addView(Button(this).apply {
            text = "Edit Layout (Drag, Resize, Grid)"; textSize = 13.5f; typeface = Typeface.DEFAULT_BOLD; isAllCaps = false; setTextColor(th.onBtnText)
            background = roundBox(withAlpha(th.accent, 210), th.accent2, 14f, withAlpha(th.btnFill2, 230))
            layoutParams = LinearLayout.LayoutParams(-1, dp(42f)).apply { bottomMargin = dp(10f) }
            setOnClickListener { dlg.dismiss(); canvas.enterEditMode(); showEditBar() }; pressAnim(this)
        })
        box.addView(secLbl("Macro Timing & Extras", th))
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            addView(choiceChip("Normal (22ms)", !canvas.safeMacroTiming, th) { canvas.safeMacroTiming = false; canvas.saveGeneralPrefs(); onRef() })
            addView(choiceChip("Safe (32ms)", canvas.safeMacroTiming, th) { canvas.safeMacroTiming = true; canvas.saveGeneralPrefs(); onRef() })
        })
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6f) }
            addView(choiceChip("Show Turbo (A)", canvas.showTurboBtn, th) { canvas.showTurboBtn = !canvas.showTurboBtn; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() })
            addView(choiceChip("Show Fast Fwd (>>)", canvas.showFfBtn, th) { canvas.showFfBtn = !canvas.showFfBtn; canvas.saveGeneralPrefs(); canvas.syncDynamicLabels(); onRef() })
        })
        box.addView(secLbl("HID Safety", th))
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(4f) }
            addView(Button(this@MainActivity).apply {
                text = "Panic Reset"; textSize = 13f; typeface = Typeface.DEFAULT_BOLD; isAllCaps = false; setTextColor(0xFFFFFFFF.toInt())
                background = roundBox(0xFF8A1C28.toInt(), 0xFFFF5252.toInt(), 12f, 0xFF5A1019.toInt())
                layoutParams = LinearLayout.LayoutParams(-1, dp(40f))
                setOnClickListener { canvas.releaseAllInputs() }; pressAnim(this)
            })
        })
    }

    private fun buildFeelTab(box: LinearLayout, th: GamepadCanvasView.ThemeSpec, onRef: () -> Unit) {
        box.addView(glossySlider("Joystick Deadzone", canvas.deadzonePct, 5, 35, "%", th) { v, _ -> canvas.deadzonePct = v; canvas.saveGeneralPrefs() })
        box.addView(glossySlider("Stick Sensitivity", canvas.sensitivityPct, 50, 150, "%", th) { v, _ -> canvas.sensitivityPct = v; canvas.saveGeneralPrefs() })
        box.addView(glossySlider("Haptic Vibration", canvas.vibStrengthPct, 0, 100, "%", th) { v, stop ->
            canvas.vibStrengthPct = v; canvas.saveGeneralPrefs()
            if (stop && v > 0) try { (getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator)?.vibrate(VibrationEffect.createOneShot(18L, ((v / 100f) * 230).toInt().coerceIn(1, 255))) } catch (_: Throwable) {}
        })
        box.addView(glossySlider("Button Click Sound", canvas.clickSoundPct, 0, 100, "%", th) { v, stop ->
            canvas.clickSoundPct = v; canvas.saveGeneralPrefs()
            if (stop && v > 0) try { (getSystemService(Context.AUDIO_SERVICE) as? AudioManager)?.playSoundEffect(AudioManager.FX_KEY_CLICK, v / 100f) } catch (_: Throwable) {}
        })
        box.addView(secLbl("Display Mode", th))
        box.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            addView(choiceChip("OLED Dim Mode (${if (canvas.oledDimMode) "ON" else "OFF"})", canvas.oledDimMode, th) {
                canvas.oledDimMode = !canvas.oledDimMode; canvas.saveGeneralPrefs(); canvas.rebuildThemePaints(); onRef()
            })
        })
    }

    private fun glossySlider(title: String, cur: Int, minV: Int, maxV: Int, unit: String, th: GamepadCanvasView.ThemeSpec, onCh: (Int, Boolean) -> Unit): LinearLayout {
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; background = roundBox(withAlpha(th.btnFill2, 200), withAlpha(th.accent, 100), 14f)
            setPadding(dp(12f), dp(8f), dp(12f), dp(10f)); layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8f) }
        }
        val badge = TextView(this).apply { text = "$cur$unit"; setTextColor(th.accent2); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; background = roundBox(withAlpha(th.btnFill, 230), withAlpha(th.accent2, 160), 8f); setPadding(dp(8f), dp(2f), dp(8f), dp(2f)) }
        card.addView(LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
            addView(TextView(this@MainActivity).apply { text = title; setTextColor(th.onBtnText); textSize = 12.5f; typeface = Typeface.DEFAULT_BOLD; layoutParams = LinearLayout.LayoutParams(0, -2, 1f) })
            addView(badge)
        })
        val bgD = GradientDrawable().apply { cornerRadius = dpf(8f); setColor(withAlpha(th.btnFill, 235)); setStroke(dp(1f), withAlpha(th.accent, 90)) }
        val prD = GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(th.accent, th.accent2)).apply { cornerRadius = dpf(8f) }
        val ld = LayerDrawable(arrayOf(bgD as Drawable, ClipDrawable(prD, Gravity.START, ClipDrawable.HORIZONTAL))).apply { setId(0, android.R.id.background); setId(1, android.R.id.progress) }
        val thumb = GradientDrawable().apply { shape = GradientDrawable.OVAL; setSize(dp(22f), dp(22f)); setColor(0xFFFFFFFF.toInt()); setStroke(dp(2.5f), th.accent2) }
        card.addView(SeekBar(this).apply {
            max = maxV - minV; progress = cur - minV; progressDrawable = ld; setThumb(thumb); splitTrack = false
            layoutParams = LinearLayout.LayoutParams(-1, dp(28f)).apply { topMargin = dp(6f) }
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, u: Boolean) { val v = minV + p; badge.text = "$v$unit"; if (u) onCh(v, false) }
                override fun onStartTrackingTouch(s: SeekBar?) {}
                override fun onStopTrackingTouch(s: SeekBar?) { onCh(minV + (s?.progress ?: 0), true) }
            })
        })
        return card
    }

    private fun buildThemesTab(box: LinearLayout, th: GamepadCanvasView.ThemeSpec, onRef: () -> Unit) {
        box.addView(secLbl("7 Exclusive Pro Themes (Instant Live Switch)", th))
        var i = 0
        while (i < GamepadCanvasView.THEMES.size) {
            val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8f) } }
            for (c in 0..1) {
                val idx = i + c
                if (idx < GamepadCanvasView.THEMES.size) {
                    val it = GamepadCanvasView.THEMES[idx]; val act = canvas.themeIdx == idx
                    val card = LinearLayout(this).apply {
                        orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
                        background = if (act) roundBox(withAlpha(th.btnFill2, 250), it.accent2, 14f, withAlpha(th.btnFill, 220)) else roundBox(withAlpha(th.btnFill, 175), withAlpha(it.accent, 110), 14f)
                        setPadding(dp(10f), dp(10f), dp(10f), dp(10f)); layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { if (c == 0) rightMargin = dp(8f) }
                        setOnClickListener { canvas.themeIdx = idx; canvas.saveGeneralPrefs(); canvas.rebuildThemePaints(); canvas.invalidate(); dialogRefreshFn?.invoke() ?: onRef() }; pressAnim(this)
                    }
                    card.addView(View(this).apply { background = roundBox(it.bgTop, it.accent, 10f, it.accent); layoutParams = LinearLayout.LayoutParams(dp(22f), dp(22f)).apply { rightMargin = dp(8f) } })
                    card.addView(TextView(this).apply { text = if (act) "${it.name} [ON]" else it.name; setTextColor(if (act) th.accent2 else th.onBtnText); textSize = 12f; typeface = Typeface.DEFAULT_BOLD })
                    row.addView(card)
                } else row.addView(View(this).apply { layoutParams = LinearLayout.LayoutParams(0, 1, 1f) })
            }
            box.addView(row); i += 2
        }
    }

    private fun secLbl(t: String, th: GamepadCanvasView.ThemeSpec) = TextView(this).apply { text = t; setTextColor(withAlpha(th.onBtnText, 195)); textSize = 12f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(2f), dp(8f), dp(2f), dp(5f)) }

    private fun choiceChip(t: String, sel: Boolean, th: GamepadCanvasView.ThemeSpec, onClick: () -> Unit) = TextView(this).apply {
        text = t; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER
        setTextColor(if (sel) th.accent2 else withAlpha(th.onBtnText, 210))
        background = if (sel) roundBox(withAlpha(th.btnFill2, 250), th.accent2, 12f, withAlpha(th.btnFill, 200)) else roundBox(withAlpha(th.btnFill, 150), withAlpha(th.accent, 80), 12f)
        setPadding(dp(10f), dp(8f), dp(10f), dp(8f)); layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = dp(6f) }
        setOnClickListener { onClick() }; pressAnim(this)
    }

    private fun actChip(t: String, col: Int, bg: Int, onClick: () -> Unit) = TextView(this).apply {
        text = t; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setTextColor(col)
        background = roundBox(withAlpha(bg, 235), withAlpha(col, 150), 11f); setPadding(dp(10f), dp(8f), dp(10f), dp(8f))
        layoutParams = LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = dp(6f) }; setOnClickListener { onClick() }; pressAnim(this)
    }

    private fun wrapChips(items: List<Triple<String, Boolean, () -> Unit>>, th: GamepadCanvasView.ThemeSpec): LinearLayout {
        val outer = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        var row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(5f) } }
        var count = 0
        for ((lbl, sel, fn) in items) {
            if (count == 4) { outer.addView(row); row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(5f) } }; count = 0 }
            row.addView(choiceChip(lbl, sel, th, fn)); count++
        }
        if (count > 0) outer.addView(row)
        return outer
    }
}
'''

def main():
    if not BASE.exists():
        print("Error: ./app/src/main/ not found.")
        return
    clean_old()
    write_file(RES_DIR / "values/strings.xml", STRINGS_XML)
    write_file(RES_DIR / "drawable/ic_launcher_foreground.xml", IC_FG_XML)
    write_file(RES_DIR / "drawable/ic_bt_notif.xml", IC_NOTIF_XML)
    write_file(RES_DIR / "mipmap-anydpi-v26/ic_launcher.xml", MIPMAP_XML)
    write_file(RES_DIR / "mipmap-anydpi-v26/ic_launcher_round.xml", MIPMAP_XML)
    write_file(JAVA_DIR / "BluetoothHidService.kt", BT_SERVICE_KT)
    write_file(JAVA_DIR / "MacroEngine.kt", MACRO_ENGINE_KT)
    write_file(JAVA_DIR / "GamepadCanvasView.kt", GAMEPAD_CANVAS_KT)
    write_file(JAVA_DIR / "MainActivity.kt", MAIN_ACTIVITY_KT)
    print("Done updating TV GAMEPAD.")

if __name__ == "__main__":
    main()