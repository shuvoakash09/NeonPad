package com.neonpad.gamepad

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
