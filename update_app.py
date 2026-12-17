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
                        t = open(sp, "r", encoding="utf-8").read()
                        if "windowKeepScreenOn" in t:
                            open(sp, "w", encoding="utf-8").write(t.replace("windowKeepScreenOn", "android:keepScreenOn"))

def write(rel, txt):
    p = os.path.join(BASE, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(txt.lstrip("\n"))

STRINGS = r'''<?xml version="1.0" encoding="utf-8"?>
<resources><string name="app_name">TV GAMEPAD</string></resources>
'''

IC_BG = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:startX="0" android:startY="0" android:endX="108" android:endY="108" android:type="linear">
                <item android:offset="0" android:color="#080A0F"/><item android:offset="1" android:color="#0C1018"/>
            </gradient>
        </aapt:attr>
    </path>
    <path android:pathData="M54,54m-46,0a46,46 0,1 1,92 0a46,46 0,1 1,-92 0">
        <aapt:attr name="android:fillColor">
            <gradient android:centerX="54" android:centerY="62" android:gradientRadius="46" android:type="radial">
                <item android:offset="0" android:color="#33FF6D00"/><item android:offset="1" android:color="#00080A0F"/>
            </gradient>
        </aapt:attr>
    </path>
    <path android:fillColor="#2AFF6D00" android:pathData="M24,24m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M38,24m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M54,24m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M70,24m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M84,24m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M24,84m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M42,84m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M66,84m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0M84,84m-1,0a1,1 0,1 1,2 0a1,1 0,1 1,-2 0"/>
    <path android:fillColor="#00000000" android:strokeWidth="1.6" android:pathData="M22,12h64c5.5,0 10,4.5 10,10v64c0,5.5 -4.5,10 -10,10h-64c-5.5,0 -10,-4.5 -10,-10v-64c0,-5.5 4.5,-10 10,-10z">
        <aapt:attr name="android:strokeColor">
            <gradient android:startX="12" android:startY="12" android:endX="96" android:endY="96" android:type="linear">
                <item android:offset="0" android:color="#AA00D4FF"/><item android:offset="1" android:color="#AAFF6D00"/>
            </gradient>
        </aapt:attr>
    </path>
</vector>
'''

IC_FG = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android" xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#0B1628" android:strokeColor="#00D4FF" android:strokeWidth="2.1"
        android:pathData="M29,25h50c2.2,0 4,1.8 4,4v26c0,2.2 -1.8,4 -4,4h-50c-2.2,0 -4,-1.8 -4,-4v-26c0,-2.2 1.8,-4 4,-4z"/>
    <path android:pathData="M31.5,27.5h45v29h-45z">
        <aapt:attr name="android:fillColor">
            <gradient android:startX="31.5" android:startY="27.5" android:endX="76.5" android:endY="56.5" android:type="linear">
                <item android:offset="0" android:color="#1A3A6E"/><item android:offset="1" android:color="#081224"/>
            </gradient>
        </aapt:attr>
    </path>
    <path android:fillColor="#00000000" android:strokeColor="#40E0FF" android:strokeWidth="1.9" android:strokeLineCap="round" android:strokeLineJoin="round"
        android:pathData="M54,31v16l5,-4.5l-9,-7.5M54,47l5,-4.5l-9,3.5M54,31l5,4.5l-9,7.5"/>
    <path android:strokeColor="#D5DCE8" android:strokeWidth="1.0"
        android:pathData="M36,51h36c6.5,0 11.5,5.5 11.5,12.5c0,6.8 -3.2,14.5 -8,14.5c-3.5,0 -5.5,-3 -8.5,-5.5h-26c-3,2.5 -5,5.5 -8.5,5.5c-4.8,0 -8,-7.7 -8,-14.5c0,-7 5,-12.5 11.5,-12.5z">
        <aapt:attr name="android:fillColor">
            <gradient android:startX="26" android:startY="51" android:endX="82" android:endY="79" android:type="linear">
                <item android:offset="0" android:color="#FFFFFF"/><item android:offset="1" android:color="#B0BEC5"/>
            </gradient>
        </aapt:attr>
    </path>
    <path android:fillColor="#181C26" android:pathData="M35,56h3v3h3v3h-3v3h-3v-3h-3v-3h3z"/>
    <path android:fillColor="#181C26" android:pathData="M71.5,56m-2.1,0a2.1,2.1 0,1 1,4.2 0a2.1,2.1 0,1 1,-4.2 0M71.5,64.5m-2.1,0a2.1,2.1 0,1 1,4.2 0a2.1,2.1 0,1 1,-4.2 0M67.2,60.2m-2.1,0a2.1,2.1 0,1 1,4.2 0a2.1,2.1 0,1 1,-4.2 0M75.8,60.2m-2.1,0a2.1,2.1 0,1 1,4.2 0a2.1,2.1 0,1 1,-4.2 0"/>
    <path android:fillColor="#1B212E" android:strokeColor="#FF6D00" android:strokeWidth="1.5" android:pathData="M45.5,68m-4,0a4,4 0,1 1,8 0a4,4 0,1 1,-8 0"/>
    <path android:fillColor="#1B212E" android:strokeColor="#00E5FF" android:strokeWidth="1.5" android:pathData="M62.5,68m-4,0a4,4 0,1 1,8 0a4,4 0,1 1,-8 0"/>
</vector>
'''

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
            (hat and 0x0F).toByte(),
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
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin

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
    const val KEY_F2 = 0x3B
    const val KEY_F4 = 0x3D

    private val k2k2 = listOf("KYO","IOR","K-99","KUL","ANG","MAI","TER","RYO","ROB","YUR","ATH","KEN","BAO","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","WHP","VAN","RAM","SET","CHR","SHR","YSH","O-CH","O-SH","O-YS","MRY","YAM","BIL","RUG","O-RU","GEE","KRA","MRB","MAX","TAK","HIN","JHN")
    val games = listOf(
        GameSpec("97","'97",listOf("DM","SDM",null),false,listOf("KYO","IOR","TER","RYO","ROB","YUR","ATH","KEN","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","MRY","YAM","BIL","CHR","SHR","YSH","O-CH","O-SH","O-YS","O-IO","O-LE","MAI","CHI","SHN","RUG")),
        GameSpec("98","'98",listOf("DM","SDM",null),false,listOf("KYO","IOR","TER","RYO","ROB","YUR","ATH","KEN","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","MRY","YAM","BIL","CHR","SHR","YSH","O-CH","O-SH","O-YS","MAI","CHI","SHN","TAK","SAI","HEI","LUC","BRI","RUG","O-RU","O-IO","O-LE")),
        GameSpec("99","'99",listOf("DM","SDM",null),false,listOf("K'","MAX","BEN","SHN","KYO","IOR","TER","RYO","ROB","YUR","TAK","ATH","KEN","BAO","KIM","CHO","CHA","JHN","LEO","RAL","CLK","WHP","MAI","MRY","KAS","XIQ","KRZ","KY1","KY2")),
        GameSpec("2001","2001",listOf("DM","SDM",null),false,listOf("K'","MAX","WHP","LIN","KYO","IOR","BEN","DAI","TER","RYO","ROB","YUR","TAK","ATH","KEN","BAO","KIM","CHO","CHA","MAY","LEO","RAL","CLK","MAI","MRY","HIN","XIQ","K-99","KUL","ANG","FOX","IGN","ZER","HEI","VAN","RAM","SET")),
        GameSpec("2002","2002",listOf("DM","SDM","HSDM"),true,k2k2),
        GameSpec("2002-3rd","2002-3rd",listOf("DM","SDM","HSDM"),true,k2k2+listOf("ORO","O-IO","O-LE","KUS","IGN","ZER","KRI")),
        GameSpec("2003","2003",listOf("DM","LDM",null),false,listOf("ASH","DUO","SHN","KYO","IOR","TER","RYO","MAI","K-99","KUL","MUK","ADL","MKI","CHI")),
        GameSpec("2004","2004",listOf("DM","SDM","HSDM"),true,(listOf("KUS","KYO","IOR","K-99","O-RU","O-CH","O-SH","O-YS","GEE","KRA","MRB","O-IO","O-LE")+k2k2).distinct()),
        GameSpec("2005","2005 (10th)",listOf("DM","SDM","HSDM"),true,(listOf("KYO","IOR","K-99","KUL","KUS","O-IO","O-LE","O-RU","ORO","IGN","ZER","KRI")+k2k2).distinct()),
        GameSpec("XI","XI",listOf("DM","SDM","LDM"),false,listOf("ASH","OSW","ELI","KYO","IOR","TER","RYO","K-99","KUL","GEE","MRB","MAG","SHI","TIZ","B-JN")),
        GameSpec("ROD","ROD",listOf("DM","SDM",null),false,listOf("BIL","JIM","LYN","RAD","ANN","CAS","ONI","PEP","PUK","SON","ELZ","MRJ","ABO","JOH")),
        GameSpec("SF","Street Fighter",listOf("SP1","SP2","SUPER"),false,listOf("RYU","KEN","AKU","CHU","GUI","SAG","MBI","CAM","ZAN","DHA","VEG","BLK")),
        GameSpec("DD","Double Dragon",listOf("SP1","SP2","HYPER"),false,listOf("BIL","JIM","ABO","BUR","MAR","SHU")),
        GameSpec("S3","Sengoku 3",listOf("SP1","SP2","OUGI"),false,listOf("KAG","FAL","KON","RED","BYA","OKU"))
    )

    private const val QQ = "D DF R D DF R"
    private const val QH = "D DB L D DF R"
    private const val HQ = "D DF R DF D DB L"
    private const val GR = "R DF D DB L R DF D DB L"
    private const val PG = "D DB L DB R"
    private const val KW = "L R DF D DB L"
    private fun t(a: String, b: String, c: String) = Triple(a, b, c)

    private val kofMoves = mapOf(
        "KYO" to t("$QH A","$QH AC","$QQ BD"), "IOR" to t("$HQ A","$HQ AC","$QH L R L R AC"),
        "K-99" to t("$QQ A","$QQ AC","$KW R BD"), "K'" to t("$QQ A","$HQ AC","$QQ BD"),
        "KUL" to t("$QQ A","$QQ AC","$QQ BD"), "ANG" to t("$KW B","$KW BD","$HQ AC"),
        "MAI" to t("$QH B","$QH BD","D B C R B"), "TER" to t("$PG A","$PG AC","$QQ BD"),
        "RYO" to t("$HQ A","$HQ AC","$QQ BD"), "ROB" to t("$HQ B","$HQ BD","$QH AC"),
        "YUR" to t("$QQ A","$QQ AC","$QH BD"), "ATH" to t("$QH A","$QH AC","$HQ BD"),
        "KEN" to t("$QQ A","$QQ AC","$HQ BD"), "BAO" to t("$QQ A","$QQ AC","D DB L D DB L BD"),
        "KIM" to t("$PG B","$PG BD","$QQ BD"), "CHO" to t("$HQ A","$HQ AC","$QQ AC"),
        "CHA" to t("$QQ A","$QQ AC","$QH BD"), "BEN" to t("$QQ A","$QQ AC","$QH BD"),
        "DAI" to t("$GR A","$GR AC","$QH BD"), "GOR" to t("$GR A","$GR AC","D DB L D DB L BD"),
        "LEO" to t("$QH B","$QH BD","$HQ BD"), "RAL" to t("$HQ A","$HQ AC","$QH BD"),
        "CLK" to t("$GR A","$GR AC","$QH BD"), "WHP" to t("$QH A","$QH AC","$KW BD"),
        "VAN" to t("$QQ A","$QQ AC","$QH BD"), "RAM" to t("$GR B","$GR BD","$QH AC"),
        "SET" to t("$QQ A","$QQ AC","$HQ BD"), "CHR" to t("$QQ A","$QQ AC","$QH BD"),
        "SHR" to t("$QQ B","$QQ BD","$QH AC"), "YSH" to t("$QH A","$QH AC","$QQ BD"),
        "O-CH" to t("$QQ A","$QQ AC","$QH BD"), "O-SH" to t("$QQ B","$QQ BD","$QH AC"),
        "O-YS" to t("$QQ A","$QQ AC","$QH BD"), "MRY" to t("$QQ B","$QQ BD","$QH AC"),
        "YAM" to t("$QQ A","$QQ AC","$HQ BD"), "BIL" to t("$QQ A","$QQ AC","$QH BD"),
        "RUG" to t("$HQ B","$HQ BD","$KW R AC"), "O-RU" to t("$HQ B","$HQ BD","$KW R AC"),
        "GEE" to t("DB R DF D DB L DF B","DB R DF D DB L DF BD","$QH AC"),
        "KRA" to t("$KW A","$KW AC","$QQ BD"), "MRB" to t("$QH A","$QH AC","$QQ BD"),
        "MAX" to t("$QQ A","$QQ AC","$QH BD"), "TAK" to t("$QQ A","$QQ AC","R L DB D DF R BD"),
        "HIN" to t("$QQ B","$QQ BD","$QH AC"), "JHN" to t("$QQ B","$QQ BD","$QH AC"),
        "ORO" to t("$QQ A","$QQ AC","$QH BD"), "O-IO" to t("$HQ A","$HQ AC","$QH BD"),
        "O-LE" to t("$QH B","$QH BD","$HQ AC"), "KUS" to t("$QH A","$QH AC","$QQ BD"),
        "IGN" to t("$QQ A","$QQ AC","$QH BD"), "ZER" to t("$QQ A","$QQ AC","$QH BD"),
        "KRI" to t("$QQ A","$QQ AC","$QH BD"), "ASH" to t("$QQ A","$QQ AC","A B R C D"),
        "DUO" to t("$QQ A","$QQ AC","$QH BD"), "SHN" to t("$QQ A","$QQ AC","$HQ BD"),
        "MUK" to t("$QQ A","$QQ AC","$QH BD"), "ADL" to t("$QQ B","$QQ BD","$HQ AC"),
        "MKI" to t("$QQ A","$QQ AC","$QH BD"), "CHI" to t("$QH A","$QH AC","$QQ BD"),
        "OSW" to t("$QQ A","$QQ AC","$QH BD"), "ELI" to t("$QQ A","$QQ AC","$QQ BD"),
        "MAG" to t("$QQ A","$QQ AC","$QH BD"), "SHI" to t("$QQ A","$QQ AC","$QH BD"),
        "TIZ" to t("$GR A","$GR AC","$QH BD"), "B-JN" to t("$QQ B","$QQ BD","$QH AC")
    )

    private val sfMoves = mapOf(
        "RYU" to t("D DF R C","R D DF C","$QQ C"), "KEN" to t("D DF R C","R D DF C","$QQ C"),
        "AKU" to t("D DF R C","R D DF C","A A R B C"), "CHU" to t("L R C","D U B","L R L R B"),
        "GUI" to t("L R C","D U D","L R L R B"), "SAG" to t("D DF R C","R D DF B","$QQ C"),
        "MBI" to t("L R C","L R D","L R L R B"), "CAM" to t("D DF R B","R D DF B","$QQ B"),
        "ZAN" to t("R DF D DB L UB U UF C","A B","R DF D DB L UB U UF R DF D DB L A"),
        "DHA" to t("D DF R C","R DF D DB L A","$QQ C"), "VEG" to t("L R C","D U D","L R L R B"),
        "BLK" to t("L R C","D U D","L R L R C")
    )

    fun getGame(id: String): GameSpec? = games.firstOrNull { it.id == id }

    fun getDefaultMoves(gameId: String, fighter: String): List<String> {
        val spec = getGame(gameId) ?: return listOf("", "", "")
        val mv = when (gameId) {
            "SF" -> sfMoves[fighter] ?: t("D DF R C","R D DF C","$QQ C")
            "DD" -> t("D DF R B","D DB L B","$QQ C")
            "S3" -> t("D DF R A","D DB L B","$QQ C")
            "ROD" -> kofMoves[fighter] ?: t("$QQ A","$QQ AC","")
            else -> kofMoves[fighter] ?: t("$QQ A","$QQ AC","$QH BD")
        }
        return listOf(
            if (spec.supers[0] != null) mv.first else "",
            if (spec.supers[1] != null) mv.second else "",
            if (spec.supers[2] != null) (mv.third.ifEmpty { mv.second }) else ""
        )
    }

    fun hatToXy(hat: Int): Pair<Int, Int> {
        if (hat !in 0..7) return 0 to 0
        val rad = (hat - 2) * (Math.PI / 4.0)
        return (cos(rad) * 127.0).roundToInt().coerceIn(-127, 127) to (sin(rad) * 127.0).roundToInt().coerceIn(-127, 127)
    }
}

class MacroEngine(private val onFrame: (Int, Int, Int, Int) -> Unit, private val onState: (Boolean) -> Unit) {
    private val macroHandler = Handler(Looper.getMainLooper())
    private val tasks = mutableListOf<Runnable>()
    var isRunning = false; private set

    fun play(seq: String, flip: Boolean) {
        stop()
        val steps = compile(seq, flip)
        if (steps.isEmpty()) return
        isRunning = true; onState(true)
        var t = 0L
        for (s in steps) {
            val (ax, ay) = MoveCatalog.hatToXy(s.second)
            val r = Runnable { onFrame(s.first, s.second, ax, ay) }
            tasks.add(r); macroHandler.postDelayed(r, t); t += s.third
        }
        val end = Runnable { onFrame(0, 8, 0, 0); isRunning = false; tasks.clear(); onState(false) }
        tasks.add(end); macroHandler.postDelayed(end, t)
    }

    fun stop() {
        tasks.forEach { macroHandler.removeCallbacks(it) }; tasks.clear()
        if (isRunning) { isRunning = false; onFrame(0, 8, 0, 0); onState(false) }
    }

    private fun compile(seq: String, flip: Boolean): List<Triple<Int, Int, Long>> {
        val raw = seq.trim().uppercase().replace(",", " ").split(Regex("\\s+")).filter { it.isNotEmpty() }
        val out = mutableListOf<Triple<Int, Int, Long>>()
        var lastHat = 8
        for (i in raw.indices) {
            val tk = raw[i]
            if (tk == "WAIT" || tk == "N") { lastHat = 8; out.add(Triple(0, 8, 55L)); continue }
            var hat = -1; var btn = 0
            for (p in tk.split("+")) {
                val h = parseHat(p, flip)
                if (h != -1) hat = h else btn = btn or parseBtns(p)
            }
            if (hat != -1) lastHat = hat
            val activeHat = if (hat != -1) hat else if (i == raw.lastIndex) lastHat else 8
            if (btn != 0 && hat == -1 && lastHat != 8 && i == raw.lastIndex) {
                out.add(Triple(0, lastHat, 25L))
            }
            out.add(Triple(btn, activeHat, if (btn != 0) 75L else 42L))
            if (btn != 0 && i < raw.lastIndex) out.add(Triple(0, 8, 35L))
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
import android.util.AttributeSet
import android.view.MotionEvent
import android.view.View
import kotlin.math.*

enum class ControllerMode { ARCADE, STANDARD }
enum class StandardLeftType { DPAD, ANALOG }

enum class GamepadTheme(val title: String, val bg1: Int, val bg2: Int, val acc: Int, val accSoft: Int, val fill: Int, val stroke: Int, val txt: Int) {
    DUALSENSE("DualSense Midnight", 0xFF0A0F1A.toInt(), 0xFF05070C.toInt(), 0xFF7AD7FF.toInt(), 0x447AD7FF, 0xCC161E2E.toInt(), 0x66D9ECFF, 0xFFF2F7FF.toInt()),
    BACKBONE("Backbone Glass", 0xFF181A22.toInt(), 0xFF0F1016.toInt(), 0xFFE5EAF2.toInt(), 0x44FFFFFF, 0xCC22252F.toInt(), 0x66FFFFFF, 0xFFFFFFFF.toInt()),
    RAZER("Razer Chroma Carbon", 0xFF0D1410.toInt(), 0xFF050706.toInt(), 0xFF00E676.toInt(), 0x4400E676, 0xCC111914.toInt(), 0x6600E676, 0xFFE8FFF2.toInt()),
    NEOGEO("Neo-Geo Arcade Cabinet", 0xFF1A1618.toInt(), 0xFF0B0A0C.toInt(), 0xFFFFB300.toInt(), 0x44FF3D47, 0xCC1E1A1C.toInt(), 0x77FFB300, 0xFFFFF4DC.toInt()),
    AMOLED("Pure AMOLED Stealth", 0xFF04060A.toInt(), 0xFF000000.toInt(), 0xFF90CAF9.toInt(), 0x3390CAF9, 0xBB0A0E16.toInt(), 0x44B3E5FC, 0xFFE6F2FF.toInt())
}

data class ControlConfig(val id: String, var cx: Float, var cy: Float, var scale: Float = 1f, var alpha: Float = 0.92f, var visible: Boolean = true, val rDp: Float = 30f, val isStick: Boolean = false, val isPill: Boolean = false)

class GamepadCanvasView @JvmOverloads constructor(context: Context, attrs: AttributeSet? = null) : View(context, attrs) {
    interface Listener {
        fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int)
        fun onBackButtonChanged(pressed: Boolean)
        fun onFastForwardToggled(active: Boolean)
        fun onTriggerMacro(slotIndex: Int)
        fun onOpenBluetoothModal()
        fun onOpenSettingsModal()
        fun onTeamCycleTapped()
        fun onFlipDirectionTapped()
        fun onEditSelectionChanged(ctrl: ControlConfig)
        fun onHapticTap()
    }

    var listener: Listener? = null
    val macroHandler = Handler(Looper.getMainLooper())
    var mode = ControllerMode.ARCADE
        set(v) { field = v; btnPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; loadLayout(); updatePods(); invalidate() }
    var standardLeftType = StandardLeftType.DPAD
        set(v) { field = v; stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; invalidate() }
    var theme = GamepadTheme.DUALSENSE
        set(v) { field = v; invalidate() }
    var btState = BluetoothHidService.ConnState.DISCONNECTED
        set(v) { field = v; invalidate() }
    var facingLeft = false
        set(v) { field = v; invalidate() }
    var selectedEdition = ""
        set(v) { field = v; updatePods(); invalidate() }
    var activeFighterCode = ""
        set(v) { field = v; invalidate() }
    var superLabels: List<String?> = listOf(null, null, null)
        set(v) { field = v; invalidate() }
    var showAbcButton = false
        set(v) { field = v; invalidate() }
    var showFastForward = false
        set(v) { field = v; invalidate() }
    var fastForwardOn = false
        set(v) { field = v; invalidate() }
    var showL3R3 = true
        set(v) { field = v; invalidate() }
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
    private val ticker = object : Runnable {
        override fun run() {
            if (btState != BluetoothHidService.ConnState.DISCONNECTED) { pulse = (pulse + 0.05f) % 1f; invalidate() }
            macroHandler.postDelayed(this, 45L)
        }
    }

    private val podBt = RectF(); private val podFlip = RectF(); private val podTeam = RectF(); private val podSet = RectF()
    private val podPtrs = mutableMapOf<Int, String>()
    private val pFill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val pStrk = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val pTxt = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; typeface = Typeface.DEFAULT_BOLD }
    private val pDash = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; pathEffect = DashPathEffect(floatArrayOf(12f, 10f), 0f) }
    private val path = Path(); private val rf = RectF()

    init { isFocusable = true; keepScreenOn = true; loadLayout(); macroHandler.post(ticker) }
    override fun onDetachedFromWindow() { macroHandler.removeCallbacks(ticker); super.onDetachedFromWindow() }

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
        "SP1" to ControlConfig("SP1", .58f, .30f, 1f, .94f, true, 24f, false, true),
        "SP2" to ControlConfig("SP2", .72f, .27f, 1f, .94f, true, 24f, false, true),
        "SP3" to ControlConfig("SP3", .86f, .24f, 1f, .94f, true, 24f, false, true)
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
        super.onSizeChanged(w, h, ow, oh); updatePods()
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
        if (mode == ControllerMode.ARCADE) {
            val g = dp(10f); var rightEdge = podSet.left - g
            if (selectedEdition.isNotEmpty() && activeFighterCode.isNotEmpty()) {
                val pw = dp(86f); podTeam.set(rightEdge - pw, cy - r, rightEdge, cy + r); rightEdge = podTeam.left - g
            } else podTeam.setEmpty()
            podFlip.set(rightEdge - dp(54f), cy - r, rightEdge, cy + r)
        } else { podTeam.setEmpty(); podFlip.setEmpty() }
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat(); val h = height.toFloat(); if (w <= 0f || h <= 0f) return
        drawBg(canvas, w, h)
        if (editMode && gridEnabled) drawGrid(canvas, w, h)
        for (c in controls.values) {
            if (!isActiveCtrl(c) || (!c.visible && !editMode)) continue
            drawCtrl(canvas, c, w, h)
        }
        if (!editMode) drawPods(canvas)
    }

    private fun isActiveCtrl(c: ControlConfig): Boolean {
        if (c.id == "FF") return showFastForward
        if (mode == ControllerMode.STANDARD && (c.id == "L3" || c.id == "R3")) return showL3R3
        if (mode != ControllerMode.ARCADE) return true
        return when (c.id) {
            "ABC" -> selectedEdition.isNotEmpty() && showAbcButton
            "SP1" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(0) != null
            "SP2" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(1) != null
            "SP3" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(2) != null
            else -> true
        }
    }

    private fun drawBg(c: Canvas, w: Float, h: Float) {
        pFill.shader = RadialGradient(w * .5f, h * .45f, max(w, h) * .72f, theme.bg1, theme.bg2, Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, pFill); pFill.shader = null
        pFill.color = alp(theme.acc, 24); val step = dp(24f); var y = step * .5f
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
        val a = (255 * (if (!cfg.visible) .25f else cfg.alpha)).roundToInt()
        c.save(); c.translate(cx, cy); if (pr && cfg.id != "FF") c.scale(.92f, .92f)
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
        if (lit) { pFill.color = theme.accSoft; c.drawCircle(cx, cy, sz * 1.35f, pFill) }
        pFill.color = alp(if (lit) theme.acc else 0x55FFFFFF, a)
        path.reset()
        if (dy != 0f) { path.moveTo(cx, cy + dy * sz * .7f); path.lineTo(cx - sz * .65f, cy - dy * sz * .35f); path.lineTo(cx + sz * .65f, cy - dy * sz * .35f) }
        else { path.moveTo(cx + dx * sz * .7f, cy); path.lineTo(cx - dx * sz * .35f, cy - sz * .65f); path.lineTo(cx - dx * sz * .35f, cy + sz * .65f) }
        path.close(); c.drawPath(path, pFill)
    }

    private fun drawSystemMetal(c: Canvas, r: Float, a: Int, pr: Boolean, kind: Int) {
        if (pr) { pFill.color = theme.accSoft; c.drawCircle(0f, 0f, r + dp(5f), pFill) }
        pFill.color = alp(0xAA030508.toInt(), a); c.drawCircle(0f, dp(2.5f), r + dp(2.5f), pFill)
        pFill.shader = LinearGradient(-r, -r, r, r, alp(0xFF4B5568.toInt(), a), alp(0xFF161B26.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pFill.shader = RadialGradient(0f, r * .2f, r * .85f, alp(0xFF10141D.toInt(), a), alp(0xFF283040.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r * .82f, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else 0xFFD0D8E8.toInt(), a); pStrk.strokeWidth = dp(if (pr) 2.4f else 1.7f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x77FFFFFF.toInt(), a); pStrk.strokeWidth = dp(1.1f); c.drawCircle(0f, 0f, r * .78f, pStrk)
        val fg = alp(if (pr) theme.acc else theme.txt, a)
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
        if (pr) { pFill.color = theme.accSoft; c.drawCircle(0f, 0f, r + dp(6f), pFill) }
        pFill.color = alp(0xAA030509.toInt(), a); c.drawCircle(0f, dp(2.5f), r + dp(2.5f), pFill)
        pFill.shader = RadialGradient(0f, r * .18f, r, alp(0xFF0C1018.toInt(), a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.8f else 1.8f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x35FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, r * .82f, pStrk)
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (cfg.id.length >= 3) r * .48f else r * .6f
        c.drawText(cfg.id, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawRecessedPill(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        val hw = r * 1.45f; val hh = r * .72f
        if (pr) { rf.set(-hw - dp(5f), -hh - dp(5f), hw + dp(5f), hh + dp(5f)); pFill.color = theme.accSoft; c.drawRoundRect(rf, hh + dp(5f), hh + dp(5f), pFill) }
        rf.set(-hw - dp(2f), -hh + dp(2f), hw + dp(2f), hh + dp(3f)); pFill.color = alp(0xAA030509.toInt(), a); c.drawRoundRect(rf, hh, hh, pFill)
        rf.set(-hw, -hh, hw, hh)
        pFill.shader = LinearGradient(0f, -hh, 0f, hh, alp(0xFF0D121C.toInt(), a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawRoundRect(rf, hh, hh, pFill); pFill.shader = null
        pStrk.color = alp(if (pr || cfg.id.startsWith("SP")) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.7f); c.drawRoundRect(rf, hh, hh, pStrk)
        rf.set(-hw + dp(3f), -hh + dp(3f), hw - dp(3f), hh - dp(3f)); pStrk.color = alp(0x33FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawRoundRect(rf, hh - dp(3f), hh - dp(3f), pStrk)
        val lbl = when (cfg.id) { "SP1" -> superLabels.getOrNull(0) ?: "SP1"; "SP2" -> superLabels.getOrNull(1) ?: "SP2"; "SP3" -> superLabels.getOrNull(2) ?: "SP3"; else -> cfg.id }
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (lbl.length >= 4) hh * .60f else hh * .70f
        c.drawText(lbl, 0f, pTxt.textSize * .36f, pTxt)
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
        val col = if (conn) 0xFF00E676.toInt() else if (ing) 0xFFFFB300.toInt() else 0xFFFF3B30.toInt()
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

        if (mode == ControllerMode.ARCADE) {
            drawPodBg(c, podFlip, alp(theme.acc, 180))
            val fx = podFlip.centerX(); val fy = podFlip.centerY(); val off = dp(11f); val aw = dp(6.5f)
            drawDirArrow(c, fx - off, fy, -aw, facingLeft); drawDirArrow(c, fx + off, fy, aw, !facingLeft)
            if (!podTeam.isEmpty) {
                drawPodBg(c, podTeam, alp(theme.acc, 180))
                pTxt.color = Color.WHITE; pTxt.textSize = dp(13f); c.drawText("$activeFighterCode ↻", podTeam.centerX(), podTeam.centerY() + pTxt.textSize * .35f, pTxt)
            }
        }
        drawPodBg(c, podSet, 0x55FFFFFF)
        val gx = podSet.centerX(); val gy = podSet.centerY(); val go = podSet.width() * .27f
        pStrk.color = Color.WHITE; pStrk.strokeWidth = dp(1.8f); c.drawCircle(gx, gy, go * .35f, pStrk); c.drawCircle(gx, gy, go * .68f, pStrk)
        for (i in 0 until 8) { val ang = i * (Math.PI / 4.0); c.drawLine(gx + (cos(ang) * go * .72f).toFloat(), gy + (sin(ang) * go * .72f).toFloat(), gx + (cos(ang) * go * 1.12f).toFloat(), gy + (sin(ang) * go * 1.12f).toFloat(), pStrk) }
    }

    private fun drawDirArrow(c: Canvas, cx: Float, cy: Float, dx: Float, lit: Boolean) {
        if (lit) { pFill.color = theme.accSoft; c.drawCircle(cx, cy, dp(10f), pFill) }
        pStrk.color = if (lit) theme.acc else 0x55FFFFFF; pStrk.strokeWidth = dp(if (lit) 2.4f else 1.5f)
        pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(cx - dx, cy); path.lineTo(cx + dx, cy)
        path.moveTo(cx + dx * .2f, cy - abs(dx) * .65f); path.lineTo(cx + dx, cy); path.lineTo(cx + dx * .2f, cy + abs(dx) * .65f)
        c.drawPath(path, pStrk)
    }

    private fun drawPodBg(c: Canvas, r: RectF, strk: Int) {
        val rad = r.height() * .5f; pFill.color = 0xC8121722.toInt(); c.drawRoundRect(r, rad, rad, pFill)
        pStrk.color = strk; pStrk.strokeWidth = dp(1.4f); c.drawRoundRect(r, rad, rad, pStrk)
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        val act = e.actionMasked; val idx = e.actionIndex; val pid = e.getPointerId(idx); val x = e.getX(idx); val y = e.getY(idx)
        if (editMode) {
            val w = width.toFloat().coerceAtLeast(1f); val h = height.toFloat().coerceAtLeast(1f)
            when (act) {
                MotionEvent.ACTION_DOWN -> hitCtrl(x, y, true)?.let { selId = it.id; dragPid = pid; dragOx = it.cx * w - x; dragOy = it.cy * h - y; listener?.onEditSelectionChanged(it); invalidate() }
                MotionEvent.ACTION_MOVE -> if (pid == dragPid) selId?.let { controls[it]?.let { c ->
                    var nx = ((x + dragOx) / w).coerceIn(.05f, .95f); var ny = ((y + dragOy) / h).coerceIn(.10f, .92f)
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
                if (pod != null) { podPtrs[pid] = pod; listener?.onHapticTap(); return true }
                hitCtrl(x, y, false)?.let { c ->
                    if (c.isStick) { if (!macroLocked && stickPid == -1) { stickPid = pid; listener?.onHapticTap(); updateStick(c, x, y); emit() } }
                    else { btnPtrs[pid] = c.id; listener?.onHapticTap(); onBtn(c.id, true) }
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
                btnPtrs.remove(pid)?.let { onBtn(it, false); invalidate() }
                if (act == MotionEvent.ACTION_CANCEL) { btnPtrs.clear(); podPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; emit(); invalidate() }
            }
        }
        return true
    }

    private fun hitPod(x: Float, y: Float) = when {
        podBt.contains(x, y) -> "BT"; mode == ControllerMode.ARCADE && podFlip.contains(x, y) -> "FLIP"
        mode == ControllerMode.ARCADE && !podTeam.isEmpty && podTeam.contains(x, y) -> "TEAM"; podSet.contains(x, y) -> "SET"; else -> null
    }

    private fun triggerPod(p: String) {
        when (p) { "BT" -> listener?.onOpenBluetoothModal(); "FLIP" -> listener?.onFlipDirectionTapped(); "TEAM" -> listener?.onTeamCycleTapped(); "SET" -> listener?.onOpenSettingsModal() }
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

    private fun emit() {
        var btn = 0
        for (id in btnPtrs.values) btn = btn or when (id) {
            "A" -> MoveCatalog.BTN_A; "B" -> MoveCatalog.BTN_B; "C" -> MoveCatalog.BTN_C; "D" -> MoveCatalog.BTN_D
            "AB" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B; "BC" -> MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "CD" -> MoveCatalog.BTN_C or MoveCatalog.BTN_D; "ABC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "X" -> MoveCatalog.BTN_X; "Y" -> MoveCatalog.BTN_Y; "L1" -> MoveCatalog.BTN_L1; "R1" -> MoveCatalog.BTN_R1
            "L2" -> MoveCatalog.BTN_L2; "R2" -> MoveCatalog.BTN_R2; "L3" -> MoveCatalog.BTN_L3; "R3" -> MoveCatalog.BTN_R3
            "COIN" -> MoveCatalog.BTN_COIN; "START" -> MoveCatalog.BTN_START; else -> 0
        }
        var hat = 8; var ax = 0; var ay = 0
        if (!macroLocked && stickPid != -1) {
            hat = hatFromStick()
            if (hat != 8) {
                if (useDpadNow()) {
                    val xy = MoveCatalog.hatToXy(hat); ax = xy.first; ay = xy.second
                } else {
                    val dz = deadzonePct / 100f; val sens = sensitivityPct / 100f; val mag = hypot(sx, sy)
                    if (mag >= dz) {
                        val adj = (((mag - dz) / (1f - dz).coerceAtLeast(.05f)) * sens).coerceIn(0f, 1f)
                        ax = ((sx / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                        ay = ((sy / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                    }
                }
            }
        }
        if (btn != lastB || hat != lastH || ax != lastX || ay != lastY) {
            lastB = btn; lastH = hat; lastX = ax; lastY = ay
            listener?.onGamepadStateChanged(btn, hat, ax, ay)
        }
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
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.*
import android.provider.Settings
import android.text.Editable
import android.text.TextWatcher
import android.view.*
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
    private var customSlot = 0
    private var curButtons = 0; private var curHat = 8; private var curX = 0; private var curY = 0

    private var editBar: LinearLayout? = null
    private var editSizeSeek: SeekBar? = null
    private var editSizeTxt: TextView? = null
    private var editAlphaSeek: SeekBar? = null
    private var editAlphaTxt: TextView? = null
    private var editHideBtn: TextView? = null
    private var editFfBtn: TextView? = null
    private var skipSeek = false
    private var modal: FrameLayout? = null
    private var testModeOn = false
    private var liveHud: TextView? = null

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
        liveHud = TextView(this).apply {
            setTextColor(0xFF00E676.toInt()); textSize = 12f; typeface = Typeface.MONOSPACE
            setPadding(dp(12), dp(5), dp(12), dp(5)); background = bg(0xCC0D121C.toInt(), 0x6600E676, 12f)
            text = "TEST: Ready"; visibility = View.GONE
        }
        root.addView(liveHud, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(14) })
        setContentView(root)

        root.setOnApplyWindowInsetsListener { _, ins ->
            var l = 0; var t = 0; var r = 0; var b = 0
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) ins.displayCutout?.let { dc -> l = dc.safeInsetLeft; t = dc.safeInsetTop; r = dc.safeInsetRight; b = dc.safeInsetBottom }
            canvas.setSafeInsets(l, t, r, b); ins
        }
        immersive()
        loadPrefs()
        macro = MacroEngine({ b, h, x, y ->
            hid?.sendGamepadReport(b, h, x, y, 0)
            updateTesterStatus("Macro", String.format("0x%04X hat=%d", b, h))
        }, { run -> canvas.macroLocked = run })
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

    private fun loadPrefs() {
        canvas.mode = ControllerMode.values()[prefs.getInt("ctrl_mode", 0).coerceIn(0, 1)]
        canvas.standardLeftType = StandardLeftType.values()[prefs.getInt("std_left", 0).coerceIn(0, 1)]
        canvas.theme = GamepadTheme.values()[prefs.getInt("theme_idx", 0).coerceIn(0, GamepadTheme.values().lastIndex)]
        canvas.showFastForward = prefs.getBoolean("show_ff", false)
        canvas.showL3R3 = prefs.getBoolean("show_l3r3", true)
        canvas.deadzonePct = prefs.getInt("deadzone", 15).coerceIn(5, 35)
        canvas.sensitivityPct = prefs.getInt("sensitivity", 100).coerceIn(50, 150)
        vibPct = prefs.getInt("vibration", 60).coerceIn(0, 100)
        canvas.facingLeft = prefs.getBoolean("facing_left", false)
        gameId = ""; activeSlot = 0; syncFighter()
    }

    private fun syncFighter() {
        val spec = MoveCatalog.getGame(gameId)
        canvas.selectedEdition = spec?.id ?: ""
        if (spec == null) { canvas.activeFighterCode = ""; canvas.showAbcButton = false; canvas.superLabels = listOf(null, null, null); return }
        val f = team[activeSlot]
        canvas.activeFighterCode = f; canvas.showAbcButton = spec.hasAbc
        canvas.superLabels = (0..2).map { i -> val lbl = spec.supers.getOrNull(i); if (lbl != null && getMacro(gameId, f, i).isNotBlank()) lbl else null }
    }

    private fun getMacro(gid: String, f: String, slot: Int) = prefs.getString("cm_${gid}_${f}_$slot", null) ?: MoveCatalog.getDefaultMoves(gid, f).getOrElse(slot) { "" }

    private fun tapKeyboardKey(keyCode: Int) {
        hid?.sendKeyboardKey(keyCode)
        android.os.Handler(android.os.Looper.getMainLooper()).postDelayed({
            hid?.sendKeyboardKey(0x00)
        }, 85L)
    }

    override fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int) {
        curButtons = buttons; curHat = hat; curX = x; curY = y
        hid?.sendGamepadReport(buttons, hat, x, y, 0)
        if (testModeOn) updateLiveHud(buttons, hat, x, y)
    }

    private fun updateLiveHud(b: Int, h: Int, x: Int, y: Int, tag: String = "") {
        val dir = arrayOf("U","UF","R","DF","D","DB","L","UL","•")[h.coerceIn(0, 8)]
        val names = buildList {
            if (b and MoveCatalog.BTN_A != 0) add("A"); if (b and MoveCatalog.BTN_B != 0) add("B")
            if (b and MoveCatalog.BTN_C != 0) add("C/X"); if (b and MoveCatalog.BTN_D != 0) add("D/Y")
            if (b and MoveCatalog.BTN_COIN != 0) add("COIN"); if (b and MoveCatalog.BTN_START != 0) add("START")
        }.joinToString("+").ifEmpty { "NONE" }
        val pfx = if (tag.isNotEmpty()) "[$tag] " else ""
        liveHud?.text = "${pfx}Dir:$dir | Btn:$names | 0x${String.format("%04X", b)} ($x,$y)"
    }

    override fun onBackButtonChanged(pressed: Boolean) {
        if (pressed) {
            hid?.sendConsumerBack(true)
            hid?.sendGamepadReport(curButtons or MoveCatalog.BTN_B, curHat, curX, curY, 0)
            canvas.macroHandler.postDelayed({ hid?.sendGamepadReport(curButtons, curHat, curX, curY, 0) }, 40L)
        } else {
            hid?.sendConsumerBack(false)
            hid?.sendGamepadReport(curButtons, curHat, curX, curY, 0)
        }
    }

    override fun onFastForwardToggled(active: Boolean) {
        hid?.sendKeyboardKey(if (active) MoveCatalog.KEY_SPACE else 0x00)
        updateTesterStatus("FF (${if (active) "ON" else "OFF"})", if (active) "Space 0x2C Held" else "0x00 Released")
    }

    override fun onTriggerMacro(slotIndex: Int) {
        if (gameId.isEmpty() || team[activeSlot].isEmpty()) return
        val seq = getMacro(gameId, team[activeSlot], slotIndex)
        if (seq.isNotBlank()) macro.play(seq, canvas.facingLeft)
    }

    override fun onFlipDirectionTapped() { canvas.facingLeft = !canvas.facingLeft; prefs.edit().putBoolean("facing_left", canvas.facingLeft).apply() }
    override fun onTeamCycleTapped() { if (gameId.isEmpty()) return; activeSlot = (activeSlot + 1) % 3; syncFighter() }

    @Suppress("DEPRECATION")
    private fun legacyVibrator() = getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator

    override fun onHapticTap() {
        if (vibPct <= 0) return
        val amp = (vibPct * 2).coerceIn(1, 255)
        val v = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) (getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator else legacyVibrator()
        v?.vibrate(VibrationEffect.createOneShot(18L, amp))
    }

    override fun onEditSelectionChanged(ctrl: ControlConfig) {
        skipSeek = true
        editSizeSeek?.progress = ((ctrl.scale * 100f).toInt() - 50).coerceIn(0, 130); editSizeTxt?.text = "${(ctrl.scale * 100f).toInt()}%"
        editAlphaSeek?.progress = ((ctrl.alpha * 100f).toInt() - 20).coerceIn(0, 80); editAlphaTxt?.text = "${(ctrl.alpha * 100f).toInt()}%"
        editHideBtn?.text = if (ctrl.visible) "Hide" else "Show"
        skipSeek = false
    }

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
        val bd = backdrop(); val card = glassCard(450); val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; card.addView(col)
        col.addView(grabber()); col.addView(title("Bluetooth TV Connection", 17f))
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

        val sc = ScrollView(this); val inner = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; sc.addView(inner)
        inner.addView(title("Available Devices (Nearby TVs)", 13f))
        val nearCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; btModalNearbyCol = nearCol; inner.addView(nearCol)
        inner.addView(title("Paired Devices", 13f))
        val pairCol = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; btModalPairedCol = pairCol; inner.addView(pairCol)
        col.addView(sc, LinearLayout.LayoutParams(-1, dp(200)))
        col.addView(actionBtn("Open Bluetooth Settings", 0xFF7AD7FF.toInt()) { startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS)) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) })
        bd.addView(card); root.addView(bd); modal = bd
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
                text = "$dn (${d.address}) • Tap to Pair & Connect"; setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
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

    override fun onOpenSettingsModal() {
        closeModal(); val bd = backdrop(); val card = glassCard(550); val sc = ScrollView(this); val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; sc.addView(col); card.addView(sc)
        col.addView(grabber()); col.addView(title("Controller Mode", 14f))
        val arcSec = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val stdSec = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        val mr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        lateinit var ac: TextView; lateinit var stc: TextView
        fun refMode() { val a = canvas.mode == ControllerMode.ARCADE; styleChip(ac, a); styleChip(stc, !a); arcSec.visibility = if (a) View.VISIBLE else View.GONE; stdSec.visibility = if (a) View.GONE else View.VISIBLE }
        ac = chip("Arcade Fighting") { canvas.mode = ControllerMode.ARCADE; prefs.edit().putInt("ctrl_mode", 0).apply(); refMode() }
        stc = chip("Standard Gamepad") { canvas.mode = ControllerMode.STANDARD; prefs.edit().putInt("ctrl_mode", 1).apply(); refMode() }
        mr.addView(ac); mr.addView(stc); col.addView(mr)

        stdSec.addView(title("Left Control Type (Standard Mode)", 14f))
        val lr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        lateinit var dpC: TextView; lateinit var anC: TextView
        fun refLeft() { val d = canvas.standardLeftType == StandardLeftType.DPAD; styleChip(dpC, d); styleChip(anC, !d) }
        dpC = chip("Classic Plus (+) D-Pad") { canvas.standardLeftType = StandardLeftType.DPAD; prefs.edit().putInt("std_left", 0).apply(); refLeft() }
        anC = chip("Analog Joystick") { canvas.standardLeftType = StandardLeftType.ANALOG; prefs.edit().putInt("std_left", 1).apply(); refLeft() }
        lr.addView(dpC); lr.addView(anC); stdSec.addView(lr); refLeft(); col.addView(stdSec)

        buildArcadeUi(arcSec); col.addView(arcSec); refMode()

        col.addView(title("RetroArch Quick Actions & Extra Buttons", 14f))
        val savRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        savRow.addView(actionBtn("Save State (F2)", 0xFF00E676.toInt()) { hid?.sendKeyboardPulse(MoveCatalog.KEY_F2, 80L); updateTesterStatus("Save State", "Keyboard F2 (0x3B) 80ms") })
        savRow.addView(actionBtn("Load State (F4)", 0xFF7AD7FF.toInt()) { hid?.sendKeyboardPulse(MoveCatalog.KEY_F4, 80L); updateTesterStatus("Load State", "Keyboard F4 (0x3D) 80ms") })
        col.addView(savRow)

        val togRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; setPadding(0, dp(8), 0, 0) }
        lateinit var ffTog: TextView; lateinit var l3Tog: TextView; lateinit var testTog: TextView
        fun refTogs() {
            ffTog.text = if (canvas.showFastForward) "Fast Forward: ON" else "Fast Forward: OFF"
            styleChip(ffTog, canvas.showFastForward)
            l3Tog.text = if (canvas.showL3R3) "L3 / R3: ON" else "L3 / R3: OFF"
            styleChip(l3Tog, canvas.showL3R3)
            testTog.text = if (testModeOn) "Test: ON" else "Test: OFF"
            styleChip(testTog, testModeOn)
        }
        ffTog = chip("") {
            canvas.showFastForward = !canvas.showFastForward
            if (!canvas.showFastForward && canvas.fastForwardOn) { canvas.fastForwardOn = false; hid?.sendKeyboardKey(0x00) }
            prefs.edit().putBoolean("show_ff", canvas.showFastForward).apply(); refTogs()
        }
        l3Tog = chip("") { canvas.showL3R3 = !canvas.showL3R3; prefs.edit().putBoolean("show_l3r3", canvas.showL3R3).apply(); refTogs() }
        testTog = chip("") {
            testModeOn = !testModeOn
            liveHud?.visibility = if (testModeOn) View.VISIBLE else View.GONE
            if (testModeOn) liveHud?.text = "TEST: Ready"
            refTogs()
        }
        togRow.addView(ffTog); togRow.addView(l3Tog); togRow.addView(testTog); col.addView(togRow); refTogs()

        col.addView(title("Theme", 14f))
        val thSc = HorizontalScrollView(this); val thRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; val thChips = mutableListOf<TextView>()
        GamepadTheme.values().forEachIndexed { i, t ->
            val c = chip(t.title) { canvas.theme = t; prefs.edit().putInt("theme_idx", i).apply(); thChips.forEachIndexed { j, v -> styleChip(v, j == i) } }
            thChips.add(c); styleChip(c, canvas.theme == t); thRow.addView(c)
        }
        thSc.addView(thRow); col.addView(thSc)
        col.addView(actionBtn("Edit Layout", 0xFF7AD7FF.toInt()) { closeModal(); canvas.editMode = true; showEditBar() }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) })
        col.addView(slider("Joystick Deadzone", 5, 35, canvas.deadzonePct) { canvas.deadzonePct = it; prefs.edit().putInt("deadzone", it).apply() })
        col.addView(slider("Stick Sensitivity", 50, 150, canvas.sensitivityPct) { canvas.sensitivityPct = it; prefs.edit().putInt("sensitivity", it).apply() })
        col.addView(slider("Vibration", 0, 100, vibPct) { vibPct = it; prefs.edit().putInt("vibration", it).apply() })

        col.addView(Button(this).apply {
            text = "Exit App"; setTextColor(Color.WHITE); textSize = 14f; isAllCaps = false; background = bg(0xFFD32F2F.toInt(), 0xFFFF5252.toInt(), 14f)
            setOnClickListener { macro.stop(); hid?.shutdownAndExit(); finishAffinity() }
        }, LinearLayout.LayoutParams(-1, dp(44)).apply { topMargin = dp(12) })
        bd.addView(card); root.addView(bd); modal = bd
    }

    private fun buildLiveTesterPanel(): LinearLayout {
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(dp(10), dp(8), dp(10), dp(10)); background = bg(0x1AFFFFFF, 0x33FFFFFF, 14f) }
        box.addView(title("Live Button & Input Tester", 13f))
        val rd = TextView(this).apply {
            setTextColor(0xFF00E676.toInt()); textSize = 12f; typeface = Typeface.MONOSPACE; setPadding(0, dp(2), 0, dp(6))
        }
        // rd
        updateTesterStatus("Ready", "0x0000")
        box.addView(rd)

        val hs = HorizontalScrollView(this); val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val items = listOf(
            "COIN" to MoveCatalog.BTN_COIN, "START" to MoveCatalog.BTN_START, "A" to MoveCatalog.BTN_A,
            "B" to MoveCatalog.BTN_B, "X" to MoveCatalog.BTN_X, "Y" to MoveCatalog.BTN_Y
        )
        for ((lbl, mask) in items) {
            row.addView(chip(lbl) {
                hid?.sendGamepadReport(mask, 8, 0, 0, 0)
                updateTesterStatus(lbl, String.format("0x%04X", mask))
                canvas.macroHandler.postDelayed({ hid?.sendGamepadReport(0, 8, 0, 0, 0) }, 60L)
            })
        }
        row.addView(chip("BACK") {
            onBackButtonChanged(true); updateTesterStatus("BACK", "AC Back 0x0224")
            canvas.macroHandler.postDelayed({ onBackButtonChanged(false) }, 60L)
        })
        for ((lbl, h) in listOf("U" to 0, "D" to 4, "L" to 6, "R" to 2)) {
            row.addView(chip(lbl) {
                val (ax, ay) = MoveCatalog.hatToXy(h)
                hid?.sendGamepadReport(0, h, ax, ay, 0)
                updateTesterStatus("D-Pad $lbl", "hat=$h xy=($ax,$ay)")
                canvas.macroHandler.postDelayed({ hid?.sendGamepadReport(0, 8, 0, 0, 0) }, 60L)
            })
        }
        row.addView(chip("FF") {
            canvas.fastForwardOn = !canvas.fastForwardOn; onFastForwardToggled(canvas.fastForwardOn)
        })
        hs.addView(row); box.addView(hs)
        return LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; addView(box, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) }) }
    }

    private fun updateTesterStatus(name: String, detail: String) {
        val hidTxt = if (hid?.getConnectionState() == BluetoothHidService.ConnState.CONNECTED) "HID: Connected" else "HID: Local Preview"
        // "Pressed: $name | $detail | $hidTxt"
    }

    private fun buildArcadeUi(p: LinearLayout) {
        p.addView(title("Arcade Game / Edition (Tap to Select / Tap Again to Deselect)", 14f))
        val gs = HorizontalScrollView(this); val gr = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; gs.addView(gr); p.addView(gs)
        val gChips = mutableMapOf<String, TextView>()

        val teamBox = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; visibility = if (gameId.isEmpty()) View.GONE else View.VISIBLE }
        p.addView(teamBox)

        teamBox.addView(title("3-Player Team Picker (Search to Fill)", 14f))
        val slRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; teamBox.addView(slRow)
        val slChips = mutableListOf<TextView>()
        val search = EditText(this).apply {
            hint = "Type 1-2 letters (e.g. KY, IO, K-, RY)..."; setHintTextColor(0xFF8A96A8.toInt()); setTextColor(Color.WHITE); textSize = 13f
            setPadding(dp(12), dp(8), dp(12), dp(8)); background = bg(0x22FFFFFF, 0x44FFFFFF, 10f)
        }
        teamBox.addView(search, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
        val rsSc = HorizontalScrollView(this).apply { visibility = View.GONE }
        val rsRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }; rsSc.addView(rsRow)
        teamBox.addView(rsSc, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        val cPanel = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; visibility = View.GONE; setPadding(dp(10), dp(10), dp(10), dp(10)); background = bg(0x18FFFFFF, 0x33FFFFFF, 12f) }
        val cBtn = actionBtn("+ Create / Edit Custom Macro", 0xFFFFB300.toInt()) {}
        teamBox.addView(cBtn, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(10) })
        teamBox.addView(cPanel, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        val mEdit = EditText(this).apply { hint = "D DF R D DF R A"; setHintTextColor(0xFF8A96A8.toInt()); setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(10), dp(8), dp(10), dp(8)); background = bg(0x22000000, 0x44FFFFFF, 8f) }
        val ssRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        fun refCustom() {
            val sp = MoveCatalog.getGame(gameId) ?: return
            val f = team[activeSlot]; if (f.isEmpty()) return
            mEdit.setText(getMacro(gameId, f, customSlot)); ssRow.removeAllViews()
            sp.supers.forEachIndexed { idx, l -> if (l != null) { val ch = chip("$f $l") { customSlot = idx; refCustom() }; styleChip(ch, customSlot == idx); ssRow.addView(ch) } }
        }
        cBtn.setOnClickListener { cPanel.visibility = if (cPanel.visibility == View.VISIBLE) View.GONE else View.VISIBLE; if (cPanel.visibility == View.VISIBLE) refCustom() }
        cPanel.addView(ssRow); cPanel.addView(mEdit, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })
        cPanel.addView(TextView(this).apply { text = "Syntax: U D L R DF DB UF UB A B C D AB BC CD ABC WAIT"; setTextColor(0xFF90A4AE.toInt()); textSize = 11f; setPadding(0, dp(4), 0, dp(4)) })
        val tkSc = HorizontalScrollView(this); val tkRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        for (tk in listOf("D","DF","R","DB","L","U","A","B","C","D","AB","BC","CD","AC","BD","WAIT")) tkRow.addView(chip(tk) { val cur = mEdit.text.toString().trim(); mEdit.setText(if (cur.isEmpty()) tk else "$cur $tk"); mEdit.setSelection(mEdit.text.length) })
        tkSc.addView(tkRow); cPanel.addView(tkSc)
        val br = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        br.addView(actionBtn("Clear", 0xFF90A4AE.toInt()) { mEdit.setText("") })
        br.addView(actionBtn("Test", 0xFF00E676.toInt()) { val q = mEdit.text.toString(); if (q.isNotBlank()) macro.play(q, canvas.facingLeft) })
        br.addView(actionBtn("Save", 0xFF7AD7FF.toInt()) { if (gameId.isNotEmpty() && team[activeSlot].isNotEmpty()) { prefs.edit().putString("cm_${gameId}_${team[activeSlot]}_$customSlot", mEdit.text.toString().trim()).apply(); syncFighter() } })
        cPanel.addView(br, LinearLayout.LayoutParams(-1, -2).apply { topMargin = dp(6) })

        fun refSlots() { slChips.forEachIndexed { i, v -> v.text = "Slot ${i + 1}: ${team[i].ifEmpty { "-" }}"; styleChip(v, editTeamSlot == i) } }
        fun refRoster(q: String) {
            rsRow.removeAllViews()
            val uq = q.trim().uppercase(); val spec = MoveCatalog.getGame(gameId)
            if (uq.isEmpty() || spec == null) { rsSc.visibility = View.GONE; return }
            val hits = spec.roster.filter { it.contains(uq) }
            rsSc.visibility = if (hits.isEmpty()) View.GONE else View.VISIBLE
            for (code in hits) {
                val ch = chip(code) {
                    team[editTeamSlot] = code; activeSlot = editTeamSlot
                    prefs.edit().putString("team_${gameId}_$editTeamSlot", code).apply()
                    syncFighter(); refSlots(); if (cPanel.visibility == View.VISIBLE) refCustom()
                }
                styleChip(ch, team[editTeamSlot] == code); rsRow.addView(ch)
            }
        }
        for (i in 0..2) {
            val sc = chip("Slot ${i + 1}") { editTeamSlot = i; activeSlot = i; syncFighter(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom() }
            slChips.add(sc); slRow.addView(sc)
        }
        for (g in MoveCatalog.games) {
            val gc = chip(g.chip) {
                if (gameId == g.id) {
                    gameId = ""; teamBox.visibility = View.GONE; search.setText("")
                } else {
                    gameId = g.id; teamBox.visibility = View.VISIBLE
                    for (i in 0..2) { val s = prefs.getString("team_${g.id}_$i", null); team[i] = if (s != null && g.roster.contains(s)) s else g.roster.getOrElse(i % g.roster.size) { g.roster[0] } }
                    activeSlot = 0; editTeamSlot = 0
                }
                gChips.forEach { (id, v) -> styleChip(v, id == gameId) }; syncFighter(); refSlots(); refRoster(search.text.toString()); if (cPanel.visibility == View.VISIBLE) refCustom()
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

    private fun showEditBar() {
        hideEditBar()
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(10), dp(8), dp(10), dp(8)); background = bg(0xD9161822.toInt(), 0x44FFFFFF, 22f) }
        bar.addView(TextView(this).apply {
            text = "⊞"; textSize = 18f; setPadding(dp(6), dp(4), dp(6), dp(4))
            setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt())
            setOnClickListener { canvas.gridEnabled = !canvas.gridEnabled; setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt()) }
        })
        val sTxt = TextView(this).apply { text = "100%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(3), 0, dp(5), 0) }
        val sSk = SeekBar(this).apply {
            max = 130; progress = 50
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 50; sTxt.text = "$pct%"; canvas.updateSelectedScale(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editSizeSeek = sSk; editSizeTxt = sTxt
        bar.addView(TextView(this).apply { text = "Size"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(sSk, LinearLayout.LayoutParams(dp(80), -2)); bar.addView(sTxt)

        val aTxt = TextView(this).apply { text = "92%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(3), 0, dp(5), 0) }
        val aSk = SeekBar(this).apply {
            max = 80; progress = 72
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 20; aTxt.text = "$pct%"; canvas.updateSelectedAlpha(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editAlphaSeek = aSk; editAlphaTxt = aTxt
        bar.addView(TextView(this).apply { text = "Alpha"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(aSk, LinearLayout.LayoutParams(dp(72), -2)); bar.addView(aTxt)

        val hBtn = TextView(this).apply {
            text = "Hide"; setTextColor(Color.WHITE); textSize = 12f; typeface = Typeface.DEFAULT_BOLD
            setPadding(dp(8), dp(6), dp(8), dp(6)); background = bg(0x28FFFFFF, 0x44FFFFFF, 10f)
            setOnClickListener { text = if (canvas.toggleSelectedVisibility()) "Hide" else "Show" }
        }
        editHideBtn = hBtn; bar.addView(hBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(4) })

        val ffBtn = TextView(this).apply {
            text = "▶▶"; textSize = 12f; typeface = Typeface.DEFAULT_BOLD
            setPadding(dp(8), dp(6), dp(8), dp(6))
            setTextColor(if (canvas.showFastForward) 0xFF0A0D14.toInt() else Color.WHITE)
            background = bg(if (canvas.showFastForward) canvas.theme.acc else 0x28FFFFFF, 0x44FFFFFF, 10f)
            setOnClickListener {
                canvas.showFastForward = !canvas.showFastForward
                prefs.edit().putBoolean("show_ff", canvas.showFastForward).apply()
                setTextColor(if (canvas.showFastForward) 0xFF0A0D14.toInt() else Color.WHITE)
                background = bg(if (canvas.showFastForward) canvas.theme.acc else 0x28FFFFFF, 0x44FFFFFF, 10f)
            }
        }
        editFfBtn = ffBtn; bar.addView(ffBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(4) })

        bar.addView(iconBtn("↺", 0xFFFFB300.toInt()) { canvas.resetCurrentLayoutDefaults() })
        bar.addView(iconBtn("✕", 0xFFFF3B30.toInt()) { canvas.cancelEditChanges(); hideEditBar() })
        bar.addView(iconBtn("✓", 0xFF00E676.toInt()) { canvas.saveEditChanges(); hideEditBar() })

        root.addView(bar, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(12) })
        editBar = bar; canvas.getSelectedControl()?.let { onEditSelectionChanged(it) }
    }

    private fun hideEditBar() { editBar?.let { root.removeView(it) }; editBar = null; editFfBtn = null }
    private fun closeModal() {
        hid?.cancelDiscovery(); unregisterBtReceiver(); btModalNearbyCol = null; btModalPairedCol = null; // null
        modal?.let { root.removeView(it) }; modal = null
    }
    private fun backdrop() = FrameLayout(this).apply { setBackgroundColor(0x77000000); isClickable = true; setOnClickListener { closeModal() } }
    private fun glassCard(wDp: Int): FrameLayout {
        val mw = (resources.displayMetrics.widthPixels * .90f).toInt(); val mh = (resources.displayMetrics.heightPixels * .88f).toInt()
        return FrameLayout(this).apply {
            background = bg(0xD9161822.toInt(), 0x33FFFFFF, 24f); setPadding(dp(18), dp(10), dp(18), dp(16)); isClickable = true
            alpha = 0f; translationY = dp(24).toFloat(); animate().alpha(1f).translationY(0f).setDuration(180L).start()
            layoutParams = FrameLayout.LayoutParams(minOf(dp(wDp), mw), -2).apply { gravity = Gravity.CENTER; topMargin = dp(12); bottomMargin = dp(12) }
            addOnLayoutChangeListener { v, _, top, _, bottom, _, _, _, _ -> if (bottom - top > mh) v.layoutParams = (v.layoutParams as FrameLayout.LayoutParams).apply { height = mh } }
        }
    }
    private fun grabber() = View(this).apply { background = bg(0x55FFFFFF, 0, 4f); layoutParams = LinearLayout.LayoutParams(dp(42), dp(4)).apply { gravity = Gravity.CENTER_HORIZONTAL; bottomMargin = dp(8) } }
    private fun title(t: String, sp: Float) = TextView(this).apply { text = t; setTextColor(Color.WHITE); textSize = sp; typeface = Typeface.DEFAULT_BOLD; setPadding(0, dp(8), 0, dp(4)) }
    private fun chip(l: String, oc: () -> Unit) = TextView(this).apply { text = l; textSize = 12f; typeface = Typeface.DEFAULT_BOLD; setPadding(dp(12), dp(7), dp(12), dp(7)); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) } }
    private fun styleChip(v: TextView, sel: Boolean) { if (sel) { v.setTextColor(0xFF0A0D14.toInt()); v.background = bg(canvas.theme.acc, canvas.theme.acc, 14f) } else { v.setTextColor(0xFFE0E6F0.toInt()); v.background = bg(0x22FFFFFF, 0x33FFFFFF, 14f) } }
    private fun actionBtn(l: String, col: Int, oc: () -> Unit) = TextView(this).apply { text = l; setTextColor(col); textSize = 13f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(12), dp(9), dp(12), dp(9)); background = bg(0x22FFFFFF, col, 12f); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(6) } }
    private fun iconBtn(s: String, col: Int, oc: () -> Unit) = TextView(this).apply { text = s; setTextColor(col); textSize = 16f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(9), dp(4), dp(9), dp(4)); background = bg(0x22FFFFFF, 0x44FFFFFF, 10f); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { leftMargin = dp(4) } }
    private fun slider(lbl: String, min: Int, max: Int, cur: Int, onChange: (Int) -> Unit): LinearLayout {
        val box = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(0, dp(6), 0, dp(2)) }
        val tv = TextView(this).apply { text = "$lbl: $cur%"; setTextColor(0xFFE0E6F0.toInt()); textSize = 12f }
        val sb = SeekBar(this).apply {
            this.max = max - min; progress = (cur - min).coerceIn(0, max - min)
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(s: SeekBar?, p: Int, u: Boolean) { val v = p + min; tv.text = "$lbl: $v%"; onChange(v) }
                override fun onStartTrackingTouch(s: SeekBar?) = Unit; override fun onStopTrackingTouch(s: SeekBar?) = Unit
            })
        }
        box.addView(tv); box.addView(sb); return box
    }
    private fun bg(fill: Int, strk: Int, rDp: Float) = GradientDrawable().apply { setColor(fill); cornerRadius = dp(rDp.toInt()).toFloat(); if (strk != 0) setStroke(dp(1), strk) }
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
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
    print("TV GAMEPAD update_app.py (v11) applied successfully.")