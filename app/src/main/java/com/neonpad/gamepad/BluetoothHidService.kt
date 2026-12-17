package com.neonpad.gamepad

import android.Manifest
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.bluetooth.BluetoothAdapter
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothHidDevice
import android.bluetooth.BluetoothHidDeviceAppSdpSettings
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothProfile
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.graphics.drawable.Icon
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import androidx.core.app.ServiceCompat
import androidx.core.content.ContextCompat
import java.util.concurrent.Executor

/**
 * Runs the Bluetooth HID Device profile inside a connectedDevice foreground service so the connection
 * survives calls, app switches and Android 14/15 background restrictions.
 */
class BluetoothHidService : Service() {

    companion object {
        const val DEVICE_NAME = "NeonPad"
        const val ACTION_STOP = "com.neonpad.gamepad.STOP"
        private const val CHANNEL_ID = "neonpad_hid"
        private const val NOTIF_ID = 1
        private const val SUBCLASS_GAMEPAD: Byte = 0x02

        @Volatile
        var instance: BluetoothHidService? = null
    }

    private val main = Handler(Looper.getMainLooper())
    private val exec = Executor { r -> main.post(r) }
    private lateinit var prefs: Prefs

    private var adapter: BluetoothAdapter? = null
    private var hid: BluetoothHidDevice? = null
    private var registered = false
    private var proxyRequested = false
    private var receiverRegistered = false

    @Volatile
    private var host: BluetoothDevice? = null

    private val watchdog = Runnable {
        if (hid == null) {
            st(HidState.UNSUPPORTED, "Bluetooth HID profile is not available on this firmware / ROM")
        }
    }

    private val sink = object : GamepadEngine.Sink {
        override fun send(report: ByteArray): Boolean {
            val h = hid ?: return false
            val d = host ?: return false
            return try {
                h.sendReport(d, HidDescriptor.REPORT_ID, report)
            } catch (e: Throwable) {
                false
            }
        }
    }

    private val btReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action != BluetoothAdapter.ACTION_STATE_CHANGED) return
            when (intent.getIntExtra(BluetoothAdapter.EXTRA_STATE, BluetoothAdapter.ERROR)) {
                BluetoothAdapter.STATE_ON -> if (hid == null && !proxyRequested) setup()
                BluetoothAdapter.STATE_TURNING_OFF, BluetoothAdapter.STATE_OFF -> {
                    teardown()
                    st(HidState.BT_OFF, "Bluetooth is off - turn it on")
                }
            }
        }
    }

    // ------------------------------------------------------------------ lifecycle

    override fun onCreate() {
        super.onCreate()
        instance = this
        prefs = Prefs(this)
        createChannel()
        GamepadEngine.sink = sink
        try {
            ContextCompat.registerReceiver(
                this, btReceiver, IntentFilter(BluetoothAdapter.ACTION_STATE_CHANGED),
                ContextCompat.RECEIVER_NOT_EXPORTED
            )
            receiverRegistered = true
        } catch (e: Throwable) {
            receiverRegistered = false
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        try {
            ServiceCompat.startForeground(
                this, NOTIF_ID, buildNotification(),
                ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE
            )
        } catch (e: Throwable) {
            st(HidState.ERROR, "Foreground service blocked: ${e.message}")
            stopSelf()
            return START_NOT_STICKY
        }
        if (hid == null && !proxyRequested) setup()
        return START_NOT_STICKY
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        teardown()
        restoreName()
        if (receiverRegistered) {
            try {
                unregisterReceiver(btReceiver)
            } catch (e: Throwable) {
            }
        }
        GamepadEngine.releaseAll()
        GamepadEngine.sink = null
        instance = null
        HidStatus.set(HidState.STOPPED, "Service stopped - tap the LED to start again")
        super.onDestroy()
    }

    // ------------------------------------------------------------------ setup / teardown

    private fun hasConnectPermission(): Boolean =
        Build.VERSION.SDK_INT < 31 ||
            checkSelfPermission(Manifest.permission.BLUETOOTH_CONNECT) == PackageManager.PERMISSION_GRANTED

    private fun setup() {
        val bm = getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager
        val ad = bm?.adapter
        adapter = ad
        if (ad == null) {
            st(HidState.UNSUPPORTED, "This device has no Bluetooth")
            return
        }
        if (!hasConnectPermission()) {
            st(HidState.NO_PERMISSION, "Bluetooth permission needed")
            return
        }
        if (!ad.isEnabled) {
            st(HidState.BT_OFF, "Bluetooth is off - turn it on")
            return
        }
        st(HidState.STARTING, "Starting Bluetooth HID...")
        applyName(ad)
        val ok = try {
            ad.getProfileProxy(this, profileListener, BluetoothProfile.HID_DEVICE)
        } catch (e: Throwable) {
            false
        }
        proxyRequested = ok
        if (!ok) {
            st(HidState.UNSUPPORTED, "Bluetooth HID Device is not supported by this firmware")
            return
        }
        main.removeCallbacks(watchdog)
        main.postDelayed(watchdog, 6000)
    }

    private fun teardown() {
        main.removeCallbacks(watchdog)
        val h = hid
        try {
            if (h != null) {
                host?.let { h.disconnect(it) }
                h.unregisterApp()
            }
        } catch (e: Throwable) {
        }
        try {
            if (h != null) adapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE, h)
        } catch (e: Throwable) {
        }
        hid = null
        registered = false
        proxyRequested = false
        host = null
    }

    /** Clears stale HID registrations and registers cleanly again (use after the TV restarted). */
    fun resetHid() {
        main.removeCallbacksAndMessages(null)
        teardown()
        st(HidState.STARTING, "Resetting Bluetooth HID...")
        main.postDelayed({ setup() }, 900)
    }

    fun reconnectLastHost(): Boolean {
        val h = hid
        val a = adapter
        val addr = prefs.lastHost
        if (h == null || a == null || addr == null || !registered || host != null) return false
        return try {
            h.connect(a.getRemoteDevice(addr))
        } catch (e: Throwable) {
            false
        }
    }

    fun disconnectHost() {
        val d = host ?: return
        try {
            hid?.disconnect(d)
        } catch (e: Throwable) {
        }
    }

    // ------------------------------------------------------------------ adapter name

    private fun applyName(a: BluetoothAdapter) {
        try {
            val cur = a.name
            if (cur != DEVICE_NAME) {
                prefs.origBtName = cur
                a.name = DEVICE_NAME
            }
        } catch (e: Throwable) {
        }
    }

    private fun restoreName() {
        try {
            val orig = prefs.origBtName
            val a = adapter
            if (orig != null && a != null && a.isEnabled) {
                a.name = orig
                prefs.origBtName = null
            }
        } catch (e: Throwable) {
        }
    }

    // ------------------------------------------------------------------ HID callbacks

    private val profileListener = object : BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile: Int, proxy: BluetoothProfile?) {
            if (profile != BluetoothProfile.HID_DEVICE || proxy == null) return
            main.removeCallbacks(watchdog)
            hid = proxy as BluetoothHidDevice
            registerHidApp()
        }

        override fun onServiceDisconnected(profile: Int) {
            if (profile != BluetoothProfile.HID_DEVICE) return
            hid = null
            registered = false
            host = null
            proxyRequested = false
            st(HidState.ERROR, "Bluetooth HID service disconnected")
        }
    }

    private fun registerHidApp() {
        val h = hid ?: return
        try {
            val sdp = BluetoothHidDeviceAppSdpSettings(
                DEVICE_NAME, "NeonPad Android Gamepad", "NeonPad", SUBCLASS_GAMEPAD, HidDescriptor.BYTES
            )
            val ok = h.registerApp(sdp, null, null, exec, hidCallback)
            if (!ok) {
                st(HidState.ERROR, "HID registration failed - another HID app may be active. Tap Reset in Settings.")
            }
        } catch (e: Throwable) {
            st(HidState.ERROR, "HID registration error: ${e.message}")
        }
    }

    private val hidCallback = object : BluetoothHidDevice.Callback() {

        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            this@BluetoothHidService.registered = registered
            if (!registered) {
                if (HidStatus.state != HidState.STOPPED) st(HidState.STARTING, "HID unregistered")
                return
            }
            st(HidState.READY, "Ready - pair '$DEVICE_NAME' from your TV")
            try {
                val connected = hid?.getDevicesMatchingConnectionStates(intArrayOf(BluetoothProfile.STATE_CONNECTED))
                if (!connected.isNullOrEmpty()) {
                    onConnected(connected[0])
                    return
                }
            } catch (e: Throwable) {
            }
            if (prefs.autoConnect) reconnectLastHost()
        }

        override fun onConnectionStateChanged(device: BluetoothDevice?, state: Int) {
            if (device == null) return
            when (state) {
                BluetoothProfile.STATE_CONNECTED -> onConnected(device)
                BluetoothProfile.STATE_CONNECTING -> st(HidState.CONNECTING, "Connecting...")
                BluetoothProfile.STATE_DISCONNECTED -> {
                    if (host?.address == device.address) host = null
                    if (registered) st(HidState.READY, "Disconnected - tap the LED to reconnect")
                }
            }
        }

        override fun onGetReport(device: BluetoothDevice?, type: Byte, id: Byte, bufferSize: Int) {
            try {
                if (device != null) hid?.replyReport(device, type, id, GamepadEngine.currentReport())
            } catch (e: Throwable) {
            }
        }

        override fun onSetReport(device: BluetoothDevice?, type: Byte, id: Byte, data: ByteArray?) {
            try {
                if (device != null) hid?.reportError(device, BluetoothHidDevice.ERROR_RSP_UNSUPPORTED_REQ)
            } catch (e: Throwable) {
            }
        }

        override fun onSetProtocol(device: BluetoothDevice?, protocol: Byte) {}

        override fun onInterruptData(device: BluetoothDevice?, reportId: Byte, data: ByteArray?) {}

        override fun onVirtualCableUnplug(device: BluetoothDevice?) {
            host = null
            if (registered) st(HidState.READY, "Unplugged by host - tap the LED to pair again")
        }
    }

    private fun onConnected(device: BluetoothDevice) {
        host = device
        prefs.lastHost = device.address
        val name = try {
            device.name ?: device.address
        } catch (e: Throwable) {
            device.address
        }
        st(HidState.CONNECTED, "Connected to $name", name)
        GamepadEngine.resend()
    }

    // ------------------------------------------------------------------ notification

    private fun st(state: HidState, msg: String, device: String? = null) {
        HidStatus.set(state, msg, device)
        try {
            getSystemService(NotificationManager::class.java)?.notify(NOTIF_ID, buildNotification())
        } catch (e: Throwable) {
        }
    }

    private fun createChannel() {
        val ch = NotificationChannel(CHANNEL_ID, "NeonPad connection", NotificationManager.IMPORTANCE_LOW)
        ch.description = "Keeps the Bluetooth gamepad connection alive"
        getSystemService(NotificationManager::class.java)?.createNotificationChannel(ch)
    }

    private fun buildNotification(): Notification {
        val open = PendingIntent.getActivity(
            this, 0,
            Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP or Intent.FLAG_ACTIVITY_NEW_TASK),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val stop = PendingIntent.getService(
            this, 1,
            Intent(this, BluetoothHidService::class.java).setAction(ACTION_STOP),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val stopAction = Notification.Action.Builder(
            Icon.createWithResource(this, R.drawable.ic_notification), "Stop", stop
        ).build()
        return Notification.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_notification)
            .setContentTitle("NeonPad gamepad")
            .setContentText(HidStatus.message)
            .setContentIntent(open)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .addAction(stopAction)
            .build()
    }
}
