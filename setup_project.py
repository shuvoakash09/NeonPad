#!/usr/bin/env python3
"""
NeonPad project generator.

Run:   python3 setup_project.py            (creates ./NeonPad)
       python3 setup_project.py my_folder  (creates ./my_folder)

Creates the complete folder structure and writes all 26 project files
(Gradle, GitHub Actions workflow, manifest, resources and Kotlin sources).
Then push the folder to GitHub: the workflow builds NeonPad.apk automatically.
"""
import os
import sys

FILES = {}
FILES['.github/workflows/build.yml'] = r'''name: Build NeonPad APK

on:
  push:
    branches: [ main, master ]
  pull_request:
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'

      - name: Set up Gradle (no wrapper needed)
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.9'

      - name: Accept Android SDK licenses
        run: yes | "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --licenses > /dev/null || true

      - name: Build debug APK
        run: gradle assembleDebug --stacktrace

      - name: Rename APK
        run: cp app/build/outputs/apk/debug/app-debug.apk NeonPad.apk

      - name: Upload NeonPad.apk
        uses: actions/upload-artifact@v4
        with:
          name: NeonPad
          path: NeonPad.apk
'''
FILES['app/build.gradle.kts'] = r'''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.neonpad.gamepad"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.neonpad.gamepad"
        minSdk = 28
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
}
'''
FILES['app/src/main/AndroidManifest.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" />
    <uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />
    <uses-permission android:name="android.permission.BLUETOOTH_ADVERTISE" />
    <uses-permission android:name="android.permission.BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_CONNECTED_DEVICE" />
    <uses-permission android:name="android.permission.VIBRATE" />

    <uses-feature android:name="android.hardware.bluetooth" android:required="true" />
    <uses-feature android:name="android.hardware.touchscreen.multitouch" android:required="false" />

    <application
        android:allowBackup="false"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:largeHeap="false"
        android:supportsRtl="false"
        android:theme="@style/Theme.NeonPad">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTask"
            android:screenOrientation="sensorLandscape"
            android:configChanges="orientation|screenSize|smallestScreenSize|screenLayout|keyboard|keyboardHidden|navigation|density|uiMode">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <service
            android:name=".BluetoothHidService"
            android:exported="false"
            android:foregroundServiceType="connectedDevice" />
    </application>
</manifest>
'''
FILES['app/src/main/java/com/neonpad/gamepad/BluetoothHidService.kt'] = r'''package com.neonpad.gamepad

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
'''
FILES['app/src/main/java/com/neonpad/gamepad/EditPanel.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** Side panel shown in Edit Mode. Works for both Standard and KOF 2002 layouts. */
class EditPanel(private val ctx: Context, private val gv: GamepadView, private val host: Host) : ScrollView(ctx) {

    interface Host {
        fun onEditChanged()
        fun onGlobalChanged()
        fun onHapticTest()
        fun onResetDefault()
        fun onSaveProfile()
        fun onLoadProfile()
        fun onExport()
        fun onImport()
        fun onEditDone()
    }

    private val accent = Neon.CYAN
    private val body = LinearLayout(ctx)
    private val selLabel: TextView
    private val sizeSlider: Slider
    private val alphaSlider: Slider
    private val visRow: SwitchRow
    private val turboRow: SwitchRow
    private val swatches = ArrayList<View>()
    private val autoChip: TextView
    private val hapticSlider: Slider
    private val sensSlider: Slider
    private val dzSlider: Slider
    private val neonSlider: Slider
    private var dockRight = true
    private var padL = 0
    private var padT = 0
    private var padR = 0
    private var padB = 0
    private var curColor = -1
    private var hasSelection = false

    init {
        background = Ui.box(ctx, 0xE8000000.toInt(), accent, 0f, 1f)
        body.orientation = LinearLayout.VERTICAL
        addView(body, FrameLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        // header
        val head = LinearLayout(ctx)
        head.orientation = LinearLayout.HORIZONTAL
        head.gravity = Gravity.CENTER_VERTICAL
        head.addView(Ui.label(ctx, "EDIT LAYOUT", 14f, accent, true), LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        val side = Ui.button(ctx, "SIDE", Neon.MAGENTA) { toggleDock() }
        head.addView(side, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        head.addView(Ui.space(ctx, 1f), LinearLayout.LayoutParams(Ui.dp(ctx, 6f), 1))
        val done = Ui.button(ctx, "DONE", Neon.GREEN) { host.onEditDone() }
        head.addView(done, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        body.addView(head)

        selLabel = Ui.label(ctx, "Tap a control to select it", 13f, Color.WHITE, true)
        selLabel.setPadding(0, Ui.dp(ctx, 10f), 0, Ui.dp(ctx, 2f))
        body.addView(selLabel)

        sizeSlider = Slider(ctx, "Size", 0.5f, 2.0f, accent, { String.format("%.2fx", it) }, {
            gv.selectedSpec()?.let { s -> s.scale = it }
            gv.refreshSelected()
        }, { host.onEditChanged() })
        body.addView(sizeSlider.view)

        alphaSlider = Slider(ctx, "Neon opacity", 0.2f, 1.0f, accent, { "${(it * 100).toInt()}%" }, {
            gv.selectedSpec()?.let { s -> s.alpha = it }
            gv.invalidate()
        }, { host.onEditChanged() })
        body.addView(alphaSlider.view)

        // swatches
        body.addView(Ui.label(ctx, "Key colour", 12f, Ui.GRAY).also { it.setPadding(0, Ui.dp(ctx, 6f), 0, Ui.dp(ctx, 3f)) })
        val row = LinearLayout(ctx)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        for (i in Neon.SWATCHES.indices) {
            val v = View(ctx)
            val lp = LinearLayout.LayoutParams(Ui.dp(ctx, 22f), Ui.dp(ctx, 22f))
            lp.setMargins(Ui.dp(ctx, 2f), 0, Ui.dp(ctx, 2f), 0)
            v.setOnClickListener { pickColor(i) }
            swatches.add(v)
            row.addView(v, lp)
        }
        autoChip = Ui.label(ctx, "AUTO", 10f, Color.WHITE, true)
        autoChip.setPadding(Ui.dp(ctx, 5f), Ui.dp(ctx, 4f), Ui.dp(ctx, 5f), Ui.dp(ctx, 4f))
        autoChip.setOnClickListener { pickColor(-1) }
        row.addView(autoChip)
        body.addView(row)

        visRow = SwitchRow(ctx, "Visible", accent) {
            gv.selectedSpec()?.visible = it
            gv.invalidate()
            host.onEditChanged()
        }
        body.addView(visRow.view)

        turboRow = SwitchRow(ctx, "Turbo / Auto-fire", accent) {
            gv.selectedSpec()?.turbo = it
            gv.invalidate()
            host.onEditChanged()
        }
        body.addView(turboRow.view)

        // global
        body.addView(Ui.section(ctx, "GLOBAL", Neon.MAGENTA))
        hapticSlider = Slider(ctx, "Haptic feedback", 0f, 100f, Neon.MAGENTA, {
            if (it < 1f) "Off" else "${it.toInt()}%"
        }, {
            gv.profile.haptic = it.toInt()
            host.onGlobalChanged()
        }, { host.onHapticTest() })
        body.addView(hapticSlider.view)

        sensSlider = Slider(ctx, "Joystick sensitivity", 0.5f, 2.0f, Neon.MAGENTA, { String.format("%.2f", it) }, {
            gv.profile.sensitivity = it
            host.onGlobalChanged()
        }, { host.onEditChanged() })
        body.addView(sensSlider.view)

        dzSlider = Slider(ctx, "Joystick deadzone", 0f, 0.4f, Neon.MAGENTA, { "${(it * 100).toInt()}%" }, {
            gv.profile.deadzone = it
            host.onGlobalChanged()
        }, { host.onEditChanged() })
        body.addView(dzSlider.view)

        neonSlider = Slider(ctx, "Neon brightness (all)", 0.3f, 1.0f, Neon.MAGENTA, { "${(it * 100).toInt()}%" }, {
            gv.profile.neon = it
            host.onGlobalChanged()
        }, { host.onEditChanged() })
        body.addView(neonSlider.view)

        // actions
        body.addView(Ui.section(ctx, "LAYOUT", Neon.MAGENTA))
        addAction("Reset to Default", Neon.RED) { host.onResetDefault() }
        addAction("Save Profile", Neon.CYAN) { host.onSaveProfile() }
        addAction("Load Profile", Neon.CYAN) { host.onLoadProfile() }
        addAction("Export Layout (JSON)", Neon.YELLOW) { host.onExport() }
        addAction("Import Layout (JSON)", Neon.YELLOW) { host.onImport() }

        refreshGlobals()
        bind(null, null)
    }

    private fun addAction(text: String, color: Int, onClick: () -> Unit) {
        val b = Ui.button(ctx, text, color, onClick)
        val lp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        lp.topMargin = Ui.dp(ctx, 6f)
        body.addView(b, lp)
    }

    private fun pickColor(i: Int) {
        val s = gv.selectedSpec() ?: return
        s.color = i
        curColor = i
        paintSwatches()
        gv.invalidate()
        host.onEditChanged()
    }

    private fun paintSwatches() {
        for (i in swatches.indices) {
            val g = GradientDrawable()
            g.shape = GradientDrawable.OVAL
            g.setColor(Neon.SWATCHES[i])
            val sel = hasSelection && curColor == i
            g.setStroke(Ui.dp(ctx, if (sel) 3f else 1f), if (sel) Color.WHITE else 0xFF444444.toInt())
            swatches[i].background = g
            swatches[i].alpha = if (hasSelection) 1f else 0.35f
        }
        val autoOn = hasSelection && curColor == -1
        autoChip.background = Ui.box(ctx, Color.BLACK, if (autoOn) Color.WHITE else 0xFF444444.toInt(), 6f, if (autoOn) 2f else 1f)
        autoChip.alpha = if (hasSelection) 1f else 0.35f
    }

    /** Called when the selected control changes (null = nothing selected). */
    fun bind(def: ControlDef?, spec: ControlSpec?) {
        hasSelection = def != null && spec != null
        if (def == null || spec == null) {
            selLabel.text = "Tap a control to select it"
            curColor = -2
            sizeSlider.view.alpha = 0.35f
            alphaSlider.view.alpha = 0.35f
            visRow.view.alpha = 0.35f
            turboRow.view.visibility = View.GONE
        } else {
            selLabel.text = "Selected: ${def.label}"
            curColor = spec.color
            sizeSlider.set(spec.scale)
            alphaSlider.set(spec.alpha)
            visRow.set(spec.visible)
            turboRow.set(spec.turbo)
            sizeSlider.view.alpha = 1f
            alphaSlider.view.alpha = 1f
            visRow.view.alpha = 1f
            turboRow.view.alpha = 1f
            turboRow.view.visibility = if (def.kind == Kind.BUTTON) View.VISIBLE else View.GONE
        }
        paintSwatches()
    }

    /** Re-reads the global sliders from the current profile (after import / reset / load). */
    fun refreshGlobals() {
        val p = gv.profile
        hapticSlider.set(p.haptic.toFloat())
        sensSlider.set(p.sensitivity)
        dzSlider.set(p.deadzone)
        neonSlider.set(p.neon)
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        padL = l
        padT = t
        padR = r
        padB = b
        applyPadding()
    }

    private fun applyPadding() {
        val base = Ui.dp(ctx, 10f)
        setPadding(base + (if (dockRight) 0 else padL), base + padT, base + (if (dockRight) padR else 0), base + padB)
    }

    private fun toggleDock() {
        dockRight = !dockRight
        val lp = layoutParams as? FrameLayout.LayoutParams
        if (lp != null) {
            lp.gravity = if (dockRight) Gravity.END else Gravity.START
            layoutParams = lp
        }
        applyPadding()
    }

    fun show() {
        visibility = View.VISIBLE
    }

    fun hide() {
        visibility = View.GONE
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/GamepadEngine.kt'] = r'''package com.neonpad.gamepad

import android.os.Handler
import android.os.HandlerThread
import android.os.Process
import android.os.SystemClock

/**
 * Collects every input source (buttons, hat, analog, macro, turbo, hotkey pulses) and packs them into
 * ONE 5-byte HID report. Reports are queued in order and sent from a dedicated high-priority thread.
 */
object GamepadEngine {

    interface Sink {
        fun send(report: ByteArray): Boolean
    }

    class MacroStep(val dir: Int, val buttons: Int, val ms: Long)

    private const val SLOTS = 40
    private const val TURBO_HALF_MS = 40L
    private const val MIN_HOLD_MS = 16L
    const val MACRO_STEP_MS = 25L
    const val MACRO_FINAL_HOLD_MS = 40L
    const val PULSE_MS = 40L

    @Volatile
    var sink: Sink? = null

    @Volatile
    var listener: (() -> Unit)? = null

    @Volatile
    private var last = ByteArray(5)

    private val lock = Any()
    private val srcButtons = IntArray(SLOTS)
    private val srcTurbo = IntArray(SLOTS)
    private val srcDir = IntArray(SLOTS)
    private val srcHybrid = BooleanArray(SLOTS)

    private var pulseMask = 0
    private var macroActive = false
    private var macroDir = 0
    private var macroButtons = 0
    private var macroSuppress = 0
    private var turboPhase = true
    private var turboRunning = false

    private val thread = HandlerThread("NeonPad-HID", Process.THREAD_PRIORITY_URGENT_DISPLAY).also { it.start() }
    private val handler = Handler(thread.looper)

    // Only touched on the HID thread
    private var lastButtons = 0
    private val pressTime = LongArray(16)

    fun currentReport(): ByteArray = last

    // ------------------------------------------------------------------ inputs

    fun setButtons(slot: Int, mask: Int, turbo: Boolean) {
        if (slot < 0 || slot >= SLOTS) return
        var startTurbo = false
        synchronized(lock) {
            if (turbo) {
                srcTurbo[slot] = mask
                srcButtons[slot] = 0
                if (mask != 0 && !turboRunning) {
                    turboRunning = true
                    turboPhase = true
                    startTurbo = true
                }
            } else {
                srcButtons[slot] = mask
                srcTurbo[slot] = 0
            }
            postLocked()
        }
        if (startTurbo) handler.postDelayed(turboTick, TURBO_HALF_MS)
    }

    /** dir = Dir bitmask. hybrid=true also drives the left analog stick (arcade joystick). */
    fun setDirection(slot: Int, dir: Int, hybrid: Boolean) {
        if (slot < 0 || slot >= SLOTS) return
        synchronized(lock) {
            srcDir[slot] = dir
            srcHybrid[slot] = hybrid
            postLocked()
        }
    }

    fun releaseAll() {
        synchronized(lock) {
            srcButtons.fill(0)
            srcTurbo.fill(0)
            srcDir.fill(0)
            srcHybrid.fill(false)
            pulseMask = 0
            postLocked()
        }
    }

    fun resend() {
        synchronized(lock) { postLocked() }
    }

    /** Presses the given bits for at least PULSE_MS, then releases (emulator hotkeys). */
    fun pulse(mask: Int, ms: Long = PULSE_MS) {
        synchronized(lock) {
            pulseMask = pulseMask or mask
            postLocked()
        }
        handler.postDelayed({
            synchronized(lock) {
                pulseMask = pulseMask and mask.inv()
                postLocked()
            }
        }, maxOf(ms, PULSE_MS))
    }

    // ------------------------------------------------------------------ macros

    val isMacroRunning: Boolean get() = synchronized(lock) { macroActive }

    /**
     * Runs a directional macro. Manual joystick input is ignored while it runs (anti-collision) and the
     * direction is reset to neutral when it finishes. Returns false if another macro is still running.
     */
    fun runMacro(steps: List<MacroStep>, mirror: Boolean): Boolean {
        if (steps.isEmpty()) return false
        synchronized(lock) {
            if (macroActive) return false
            macroActive = true
            macroDir = 0
            macroButtons = 0
            var m = 0
            for (s in steps) m = m or s.buttons
            macroSuppress = m
        }
        handler.post { macroStep(steps, 0, mirror) }
        return true
    }

    private fun macroStep(steps: List<MacroStep>, index: Int, mirror: Boolean) {
        if (index >= steps.size) {
            finishMacro()
            return
        }
        val s = steps[index]
        synchronized(lock) {
            macroDir = if (mirror) Dir.mirror(s.dir) else s.dir
            macroButtons = s.buttons
            postLocked()
        }
        handler.postDelayed({ macroStep(steps, index + 1, mirror) }, s.ms)
    }

    private fun finishMacro() {
        synchronized(lock) {
            // 1) explicit neutral packet
            macroDir = 0
            macroButtons = 0
            postLocked()
            // 2) hand control back to the live touch state
            macroActive = false
            macroSuppress = 0
            postLocked()
        }
    }

    // ------------------------------------------------------------------ turbo

    private val turboTick = object : Runnable {
        override fun run() {
            var keepGoing = false
            synchronized(lock) {
                for (i in 0 until SLOTS) if (srcTurbo[i] != 0) keepGoing = true
                if (keepGoing) {
                    turboPhase = !turboPhase
                } else {
                    turboRunning = false
                    turboPhase = true
                }
                postLocked()
            }
            if (keepGoing) handler.postDelayed(this, TURBO_HALF_MS)
        }
    }

    // ------------------------------------------------------------------ report building

    private fun cleanDir(d: Int): Int {
        var r = d
        if ((r and (Dir.UP or Dir.DOWN)) == (Dir.UP or Dir.DOWN)) r = r and (Dir.UP or Dir.DOWN).inv()
        if ((r and (Dir.LEFT or Dir.RIGHT)) == (Dir.LEFT or Dir.RIGHT)) r = r and (Dir.LEFT or Dir.RIGHT).inv()
        return r
    }

    private fun buildLocked(): ByteArray {
        var btn = 0
        var dir = 0
        var hybrid = false
        for (i in 0 until SLOTS) {
            btn = btn or srcButtons[i]
            if (turboPhase) btn = btn or srcTurbo[i]
            dir = dir or srcDir[i]
            if (srcHybrid[i]) hybrid = true
        }
        if (macroActive) {
            btn = (btn and macroSuppress.inv()) or macroButtons
            dir = macroDir
            hybrid = true
        }
        btn = btn or pulseMask
        dir = cleanDir(dir)
        var x = 0
        var y = 0
        if (hybrid) {
            if ((dir and Dir.RIGHT) != 0) x = 127 else if ((dir and Dir.LEFT) != 0) x = -127
            if ((dir and Dir.DOWN) != 0) y = 127 else if ((dir and Dir.UP) != 0) y = -127
        }
        return byteArrayOf(
            (btn and 0xFF).toByte(),
            ((btn shr 8) and 0xFF).toByte(),
            Dir.hat(dir).toByte(),
            x.toByte(),
            y.toByte()
        )
    }

    /** Must be called while holding [lock] so reports are enqueued in the same order they are built. */
    private fun postLocked() {
        val r = buildLocked()
        last = r
        handler.post { dispatch(r) }
        listener?.invoke()
    }

    private fun dispatch(rep: ByteArray) {
        val b = (rep[0].toInt() and 0xFF) or ((rep[1].toInt() and 0xFF) shl 8)
        val released = lastButtons and b.inv()
        if (released != 0) {
            // Guarantee every press lasts at least one frame so emulators never miss a tap
            val now = SystemClock.uptimeMillis()
            var wait = 0L
            for (i in 0 until 16) {
                if ((released and (1 shl i)) != 0) wait = maxOf(wait, MIN_HOLD_MS - (now - pressTime[i]))
            }
            if (wait > 0L) SystemClock.sleep(wait)
        }
        val pressed = b and lastButtons.inv()
        if (pressed != 0) {
            val now = SystemClock.uptimeMillis()
            for (i in 0 until 16) if ((pressed and (1 shl i)) != 0) pressTime[i] = now
        }
        lastButtons = b
        try {
            sink?.send(rep)
        } catch (e: Throwable) {
            // never crash the HID thread
        }
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/GamepadView.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.CornerPathEffect
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.view.MotionEvent
import android.view.View
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.max

/**
 * One custom view draws and handles every control (cheap on RAM, zero allocations while drawing).
 * Touch handling: true multi-touch, historical samples are replayed so fast diagonal slides are never
 * skipped, and buttons/joystick react on ACTION_DOWN / ACTION_UP with no gesture delay.
 */
class GamepadView(context: Context) : View(context) {

    interface Host {
        fun onBackTap()
        fun onLedTap()
        fun onSettingsTap()
        fun onHsdmPress()
        fun onHsdmLongPress()
        fun onFlipPress()
        fun onSelectionChanged(def: ControlDef?, spec: ControlSpec?)
        fun onLayoutEdited()
    }

    private class Ctl(val def: ControlDef, val spec: ControlSpec, val slot: Int) {
        var cx = 0f
        var cy = 0f
        var w = 0f
        var h = 0f
        var pointer = -1
        var pressed = false
        var dir = 0
        var kx = 0f
        var ky = 0f
        val path = Path()
        var effect: CornerPathEffect? = null
    }

    // ------------------------------------------------------------------ public state

    var host: Host? = null
    var haptics: Haptics? = null

    var profile: Profile = Profile()
        set(value) {
            field = value
            selectedId = null
            rebuild()
            host?.onSelectionChanged(null, null)
        }

    var mode: Mode = Mode.STANDARD
        set(value) {
            field = value
            selectedId = null
            rebuild()
            host?.onSelectionChanged(null, null)
        }

    var editMode: Boolean = false
        set(value) {
            if (field != value) {
                cancelAll()
                field = value
                selectedId = null
                host?.onSelectionChanged(null, null)
                invalidate()
            }
        }

    var facingLeft: Boolean = false
        set(value) {
            field = value
            for (c in ctls) if (c.def.kind == Kind.JOY && c.pointer != -1) pushDir(c)
            invalidate()
        }

    var inputTester: Boolean = false
        set(value) {
            field = value
            GamepadEngine.listener = if (value) invalidator else null
            invalidate()
        }

    var hsdmLabel: String = "K9999"
        set(value) {
            field = value
            invalidate()
        }

    private var ledOn = false
    private var statusText = ""

    fun setStatus(connected: Boolean, text: String) {
        ledOn = connected
        statusText = text
        invalidate()
    }

    // ------------------------------------------------------------------ internals

    private val invalidator: () -> Unit = { postInvalidateOnAnimation() }
    private val dens = resources.displayMetrics.density

    private var ctls: Array<Ctl> = emptyArray()
    private val ptrCtl = arrayOfNulls<Ctl>(32)
    private val slideActive = BooleanArray(32)
    private val fixedDown = IntArray(32)
    private var selectedId: String? = null

    private var dragCtl: Ctl? = null
    private var dragPointer = -1
    private var dragDX = 0f
    private var dragDY = 0f

    private var longCtl: Ctl? = null
    private val longPress = Runnable {
        val c = longCtl
        if (c != null && c.pointer != -1) {
            longCtl = null
            host?.onHsdmLongPress()
        }
    }

    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0
    private var sl = 0f
    private var st = 0f
    private var sw = 1f
    private var sh = 1f

    private val backRect = RectF()
    private val gearRect = RectF()
    private val ledRect = RectF()

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }
    private val txt = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        textAlign = Paint.Align.CENTER
        typeface = Typeface.create(Typeface.DEFAULT, Typeface.BOLD)
    }
    private val rect = RectF()
    private val tmp = Path()

    // ------------------------------------------------------------------ build / layout

    private fun rebuild() {
        cancelAll()
        val defs = Controls.defs(mode)
        val specs = profile.specs(mode)
        ctls = Array(defs.size) { i ->
            val d = defs[i]
            Ctl(d, specs.first { it.id == d.id }, i)
        }
        relayout()
        invalidate()
    }

    fun setSafeInsets(l: Int, t: Int, r: Int, b: Int) {
        insL = l
        insT = t
        insR = r
        insB = b
        relayout()
        invalidate()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        relayout()
    }

    private fun relayout() {
        sl = insL.toFloat()
        st = insT.toFloat()
        sw = max(1f, (width - insL - insR).toFloat())
        sh = max(1f, (height - insT - insB).toFloat())
        for (c in ctls) place(c)
        val m = 8f * dens
        val top = st + 5f * dens
        backRect.set(sl + m, top + dens, sl + m + 64f * dens, top + dens + 34f * dens)
        val gs = 38f * dens
        gearRect.set(sl + sw - m - gs, top, sl + sw - m, top + gs)
        val ls = 26f * dens
        ledRect.set(gearRect.left - 10f * dens - ls, top + (gs - ls) / 2f, gearRect.left - 10f * dens, top + (gs + ls) / 2f)
    }

    private fun place(c: Ctl) {
        val base = sh * c.def.size * c.spec.scale
        c.h = base
        c.w = base * c.def.aspect
        c.cx = sl + c.spec.x * sw
        c.cy = st + c.spec.y * sh
        if (c.def.kind == Kind.DPAD) buildCross(c)
    }

    private fun buildCross(c: Ctl) {
        val l = c.w / 2f
        val t = l * 0.34f
        val x = c.cx
        val y = c.cy
        val p = c.path
        p.reset()
        p.moveTo(x - t, y - l)
        p.lineTo(x + t, y - l)
        p.lineTo(x + t, y - t)
        p.lineTo(x + l, y - t)
        p.lineTo(x + l, y + t)
        p.lineTo(x + t, y + t)
        p.lineTo(x + t, y + l)
        p.lineTo(x - t, y + l)
        p.lineTo(x - t, y + t)
        p.lineTo(x - l, y + t)
        p.lineTo(x - l, y - t)
        p.lineTo(x - t, y - t)
        p.close()
        c.effect = CornerPathEffect(l * 0.12f)
    }

    // ------------------------------------------------------------------ selection API (edit panel)

    private fun selectedCtl(): Ctl? {
        val id = selectedId ?: return null
        for (c in ctls) if (c.def.id == id) return c
        return null
    }

    fun select(id: String?) {
        selectedId = id
        val c = selectedCtl()
        host?.onSelectionChanged(c?.def, c?.spec)
        invalidate()
    }

    fun selectedSpec(): ControlSpec? = selectedCtl()?.spec

    fun refreshSelected() {
        selectedCtl()?.let { place(it) }
        invalidate()
    }

    // ------------------------------------------------------------------ colours / drawing helpers

    private fun colorFor(c: Ctl): Int {
        val i = c.spec.color
        return if (i in 0..7) Neon.SWATCHES[i] else Neon.themeColor(profile.theme, c.def)
    }

    private fun argb(color: Int, a: Float): Int =
        (color and 0x00FFFFFF) or ((a.coerceIn(0f, 1f) * 255f).toInt() shl 24)

    private fun glowCircle(cv: Canvas, x: Float, y: Float, r: Float, color: Int, a: Float, w: Float) {
        stroke.pathEffect = null
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawCircle(x, y, r, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawCircle(x, y, r, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawCircle(x, y, r, stroke)
    }

    private fun glowRect(cv: Canvas, r: RectF, rad: Float, color: Int, a: Float, w: Float) {
        stroke.pathEffect = null
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawRoundRect(r, rad, rad, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawRoundRect(r, rad, rad, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawRoundRect(r, rad, rad, stroke)
    }

    private fun glowPath(cv: Canvas, p: Path, color: Int, a: Float, w: Float, fx: CornerPathEffect?) {
        stroke.pathEffect = fx
        stroke.color = argb(color, a * 0.10f)
        stroke.strokeWidth = w * 5f
        cv.drawPath(p, stroke)
        stroke.color = argb(color, a * 0.22f)
        stroke.strokeWidth = w * 2.6f
        cv.drawPath(p, stroke)
        stroke.color = argb(color, a)
        stroke.strokeWidth = w
        cv.drawPath(p, stroke)
        stroke.pathEffect = null
    }

    private fun drawLabel(cv: Canvas, text: String, x: Float, y: Float, size: Float, color: Int) {
        txt.textSize = size
        txt.color = color
        txt.textAlign = Paint.Align.CENTER
        cv.drawText(text, x, y - (txt.ascent() + txt.descent()) / 2f, txt)
    }

    private fun tri(cv: Canvas, x: Float, y: Float, vx: Float, vy: Float, s: Float) {
        val px = -vy
        val py = vx
        tmp.reset()
        tmp.moveTo(x + vx * s, y + vy * s)
        tmp.lineTo(x - vx * s * 0.6f + px * s * 0.9f, y - vy * s * 0.6f + py * s * 0.9f)
        tmp.lineTo(x - vx * s * 0.6f - px * s * 0.9f, y - vy * s * 0.6f - py * s * 0.9f)
        tmp.close()
        cv.drawPath(tmp, fill)
    }

    // ------------------------------------------------------------------ drawing

    override fun onDraw(canvas: Canvas) {
        canvas.drawColor(Color.BLACK)
        for (c in ctls) {
            if (!c.spec.visible && !editMode) continue
            drawControl(canvas, c)
        }
        drawFixed(canvas)
        if (inputTester) drawTester(canvas)
        if (editMode) {
            txt.textSize = 11f * dens
            txt.color = 0xFF888888.toInt()
            canvas.drawText("EDIT MODE  -  drag to move, tap to select (dashed = hidden)", sl + sw / 2f, st + sh - 10f * dens, txt)
        }
    }

    private fun drawControl(cv: Canvas, c: Ctl) {
        val ghost = !c.spec.visible
        val base = colorFor(c)
        val a = if (ghost) 0.30f else (c.spec.alpha * profile.neon).coerceIn(0.08f, 1f)
        when (c.def.kind) {
            Kind.DPAD -> drawDpad(cv, c, base, a)
            Kind.JOY -> drawJoy(cv, c, base, a)
            Kind.FLIP -> drawFlip(cv, c, base, a)
            else -> drawKey(cv, c, base, a)
        }
        if (editMode && c.def.id == selectedId) {
            stroke.pathEffect = null
            stroke.color = Color.WHITE
            stroke.strokeWidth = 1.5f * dens
            val pad = 8f * dens
            rect.set(c.cx - c.w / 2f - pad, c.cy - c.h / 2f - pad, c.cx + c.w / 2f + pad, c.cy + c.h / 2f + pad)
            cv.drawRoundRect(rect, pad, pad, stroke)
        }
    }

    private fun drawKey(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val circle = c.def.aspect == 1f
        val r = c.h / 2f
        fill.pathEffect = null
        fill.color = argb(base, if (c.pressed) a * 0.55f else a * 0.10f)
        if (circle) {
            cv.drawCircle(c.cx, c.cy, r, fill)
            glowCircle(cv, c.cx, c.cy, r, base, a, 2.2f * dens)
        } else {
            rect.set(c.cx - c.w / 2f, c.cy - c.h / 2f, c.cx + c.w / 2f, c.cy + c.h / 2f)
            cv.drawRoundRect(rect, r, r, fill)
            glowRect(cv, rect, r, base, a, 2.2f * dens)
        }
        val textColor = if (c.pressed) Color.WHITE else argb(base, max(a, 0.75f))
        if (c.def.kind == Kind.HSDM) {
            drawLabel(cv, "HSDM", c.cx, c.cy - c.h * 0.08f, c.h * 0.26f, textColor)
            val sub = hsdmLabel
            val size = if (sub.length > 8) c.h * 0.11f else c.h * 0.14f
            drawLabel(cv, sub, c.cx, c.cy + c.h * 0.23f, size, argb(base, max(a, 0.6f)))
        } else {
            val len = c.def.label.length
            val size = if (!circle) c.h * 0.38f else if (len <= 1) c.h * 0.46f else if (len == 2) c.h * 0.36f else c.h * 0.28f
            drawLabel(cv, c.def.label, c.cx, c.cy, size, textColor)
        }
        if (c.spec.turbo && c.def.kind == Kind.BUTTON) {
            drawLabel(cv, "T", c.cx + c.w * 0.32f, c.cy - c.h * 0.30f, c.h * 0.20f, Color.WHITE)
        }
    }

    private fun drawDpad(cv: Canvas, c: Ctl, base: Int, a: Float) {
        fill.color = argb(base, a * 0.08f)
        fill.pathEffect = c.effect
        cv.drawPath(c.path, fill)
        fill.pathEffect = null
        glowPath(cv, c.path, base, a, 2.2f * dens, c.effect)
        val l = c.w / 2f
        val d = l * 0.68f
        val s = l * 0.16f
        for (i in 0 until 4) {
            val on = (c.dir and DIR4[i]) != 0
            fill.color = argb(base, if (on) 1f else a * 0.45f)
            tri(cv, c.cx + DX4[i] * d, c.cy + DY4[i] * d, DX4[i], DY4[i], s)
        }
        fill.color = argb(base, a * 0.30f)
        cv.drawCircle(c.cx, c.cy, l * 0.09f, fill)
    }

    private fun drawJoy(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.w / 2f
        fill.pathEffect = null
        fill.color = argb(base, a * 0.05f)
        cv.drawCircle(c.cx, c.cy, r, fill)
        glowCircle(cv, c.cx, c.cy, r, base, a, 2.4f * dens)
        stroke.pathEffect = null
        stroke.strokeWidth = 1.2f * dens
        stroke.color = argb(base, a * 0.35f)
        cv.drawCircle(c.cx, c.cy, r * 0.62f, stroke)
        val dz = (profile.deadzone / max(0.5f, profile.sensitivity)) * r
        stroke.color = argb(base, a * 0.25f)
        cv.drawCircle(c.cx, c.cy, max(dz, 3f * dens), stroke)
        for (i in 0 until 8) {
            val on = c.dir == JBIT[i]
            fill.color = argb(base, if (on) 1f else a * 0.45f)
            cv.drawCircle(c.cx + JX[i] * r * 0.82f, c.cy + JY[i] * r * 0.82f, r * (if (on) 0.06f else 0.035f), fill)
        }
        val kr = r * 0.30f
        fill.color = argb(base, if (c.pointer != -1) a * 0.55f else a * 0.18f)
        cv.drawCircle(c.cx + c.kx, c.cy + c.ky, kr, fill)
        glowCircle(cv, c.cx + c.kx, c.cy + c.ky, kr, base, a, 2f * dens)
    }

    private fun drawFlip(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.h / 2f
        fill.pathEffect = null
        fill.color = argb(base, if (c.pressed) a * 0.55f else a * 0.10f)
        cv.drawCircle(c.cx, c.cy, r, fill)
        glowCircle(cv, c.cx, c.cy, r, base, a, 2.2f * dens)
        val ax = c.w * 0.24f
        val dy = c.h * 0.13f
        val hd = c.w * 0.09f
        stroke.pathEffect = null
        stroke.strokeWidth = 2f * dens
        // top arrow  ->  (facing right)
        stroke.color = argb(base, if (!facingLeft) 1f else a * 0.4f)
        cv.drawLine(c.cx - ax, c.cy - dy, c.cx + ax, c.cy - dy, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy - hd, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy + hd, stroke)
        // bottom arrow  <-  (facing left)
        stroke.color = argb(base, if (facingLeft) 1f else a * 0.4f)
        cv.drawLine(c.cx + ax, c.cy + dy, c.cx - ax, c.cy + dy, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy - hd, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy + hd, stroke)
    }

    private fun drawFixed(cv: Canvas) {
        val col = Neon.themePrimary(profile.theme)
        // BACK
        val br = backRect.height() / 2f
        fill.pathEffect = null
        fill.color = argb(col, 0.08f)
        cv.drawRoundRect(backRect, br, br, fill)
        glowRect(cv, backRect, br, col, 0.9f, 1.6f * dens)
        drawLabel(cv, "BACK", backRect.centerX(), backRect.centerY(), backRect.height() * 0.38f, argb(col, 1f))

        // GEAR
        val gx = gearRect.centerX()
        val gy = gearRect.centerY()
        val gr = gearRect.width() / 2f
        stroke.pathEffect = null
        stroke.color = argb(col, 1f)
        stroke.strokeWidth = 2f * dens
        cv.drawCircle(gx, gy, gr * 0.52f, stroke)
        cv.drawCircle(gx, gy, gr * 0.20f, stroke)
        stroke.strokeWidth = 3.4f * dens
        for (i in 0 until 8) {
            cv.drawLine(gx + JX[i] * gr * 0.62f, gy + JY[i] * gr * 0.62f, gx + JX[i] * gr * 0.86f, gy + JY[i] * gr * 0.86f, stroke)
        }

        // LED + status text
        val lc = if (ledOn) 0xFF00FF66.toInt() else 0xFFFF2255.toInt()
        val lx = ledRect.centerX()
        val ly = ledRect.centerY()
        val lr = ledRect.width() / 2f
        fill.color = lc
        cv.drawCircle(lx, ly, lr * 0.55f, fill)
        glowCircle(cv, lx, ly, lr * 0.8f, lc, 0.9f, 1.4f * dens)
        txt.textSize = 10.5f * dens
        txt.color = 0xFFB8B8B8.toInt()
        txt.textAlign = Paint.Align.RIGHT
        cv.drawText(statusText, ledRect.left - 8f * dens, ly - (txt.ascent() + txt.descent()) / 2f, txt)
        txt.textAlign = Paint.Align.CENTER
    }

    private fun drawTester(cv: Canvas) {
        val rep = GamepadEngine.currentReport()
        val b = (rep[0].toInt() and 0xFF) or ((rep[1].toInt() and 0xFF) shl 8)
        val hat = (rep[2].toInt() and 0x0F).coerceIn(0, 8)
        val sb = StringBuilder()
        for (i in 0 until 16) if ((b and (1 shl i)) != 0) sb.append(Btn.NAMES[i]).append(' ')
        val l1 = "BTN: " + (if (sb.isEmpty()) "-" else sb.toString())
        val l2 = "HAT: " + HAT_NAMES[hat] + "    X: " + rep[3] + "    Y: " + rep[4]
        val l3 = "LINK: " + HidStatus.shortText()
        val ts = 12f * dens
        val pw = sw * 0.36f
        val ph = ts * 5.2f
        val x = sl + sw / 2f
        val y = st + sh * 0.40f
        rect.set(x - pw / 2f, y - ph / 2f, x + pw / 2f, y + ph / 2f)
        fill.color = 0xE6000000.toInt()
        cv.drawRoundRect(rect, 10f * dens, 10f * dens, fill)
        stroke.pathEffect = null
        stroke.color = 0xFF00F0FF.toInt()
        stroke.strokeWidth = 1.2f * dens
        cv.drawRoundRect(rect, 10f * dens, 10f * dens, stroke)
        drawLabel(cv, "INPUT TESTER", x, rect.top + ts * 0.9f, ts * 0.9f, 0xFF00F0FF.toInt())
        drawLabel(cv, l1, x, rect.top + ts * 2.2f, ts, Color.WHITE)
        drawLabel(cv, l2, x, rect.top + ts * 3.4f, ts, Color.WHITE)
        drawLabel(cv, l3, x, rect.top + ts * 4.5f, ts * 0.9f, 0xFFB8B8B8.toInt())
    }

    // ------------------------------------------------------------------ touch

    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val i = e.actionIndex
                onDown(e.getPointerId(i), e.getX(i), e.getY(i))
            }
            MotionEvent.ACTION_MOVE -> {
                val pc = e.pointerCount
                val hs = e.historySize
                for (h in 0 until hs) {
                    for (p in 0 until pc) onMove(e.getPointerId(p), e.getHistoricalX(p, h), e.getHistoricalY(p, h))
                }
                for (p in 0 until pc) onMove(e.getPointerId(p), e.getX(p), e.getY(p))
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> {
                val i = e.actionIndex
                onUp(e.getPointerId(i), e.getX(i), e.getY(i))
            }
            MotionEvent.ACTION_CANCEL -> cancelAll()
        }
        return true
    }

    private fun inRect(r: RectF, x: Float, y: Float, pad: Float): Boolean =
        x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad

    private fun hitFixed(x: Float, y: Float): Int {
        val pad = 6f * dens
        if (inRect(gearRect, x, y, pad)) return FIX_GEAR
        if (inRect(ledRect, x, y, pad + 4f * dens)) return FIX_LED
        if (inRect(backRect, x, y, pad)) return FIX_BACK
        return 0
    }

    private fun fire(f: Int) {
        when (f) {
            FIX_BACK -> host?.onBackTap()
            FIX_LED -> host?.onLedTap()
            FIX_GEAR -> host?.onSettingsTap()
        }
    }

    private fun hitCtl(x: Float, y: Float, limit: Float, slideOnly: Boolean, includeHidden: Boolean): Ctl? {
        var best: Ctl? = null
        var bestScore = limit
        for (c in ctls) {
            if (!c.spec.visible && !includeHidden) continue
            if (slideOnly && !(c.def.kind == Kind.BUTTON && c.def.role == Role.FACE)) continue
            val dx = abs(x - c.cx)
            val dy = abs(y - c.cy)
            var sc = if (c.def.aspect == 1f) hypot(dx, dy) / (c.w / 2f) else max(dx / (c.w / 2f), dy / (c.h / 2f))
            if (!c.spec.visible) sc += 0.25f
            if (sc < bestScore) {
                best = c
                bestScore = sc
            }
        }
        return best
    }

    private fun onDown(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        val f = hitFixed(x, y)
        if (f != 0) {
            fixedDown[id] = f
            return
        }
        if (editMode) {
            editDown(id, x, y)
            return
        }
        val c = hitCtl(x, y, 1.18f, false, false) ?: return
        if (c.pointer != -1) return
        bind(id, c, x, y)
    }

    private fun bind(id: Int, c: Ctl, x: Float, y: Float) {
        c.pointer = id
        ptrCtl[id] = c
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> {
                c.dir = 0
                haptics?.tick()
                updateDir(c, x, y, true)
            }
            Kind.BUTTON -> {
                if (c.def.role == Role.FACE) slideActive[id] = true
                press(c)
            }
            Kind.HSDM -> {
                c.pressed = true
                haptics?.tick()
                host?.onHsdmPress()
                longCtl = c
                removeCallbacks(longPress)
                postDelayed(longPress, 550)
            }
            Kind.FLIP -> {
                c.pressed = true
                haptics?.tick()
                host?.onFlipPress()
            }
        }
        invalidate()
    }

    private fun press(c: Ctl) {
        c.pressed = true
        GamepadEngine.setButtons(c.slot, c.def.mask, c.spec.turbo)
        haptics?.tick()
    }

    private fun release(c: Ctl) {
        c.pressed = false
        GamepadEngine.setButtons(c.slot, 0, false)
    }

    private fun onMove(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        if (fixedDown[id] != 0) return
        if (editMode) {
            editMove(id, x, y)
            return
        }
        val c = ptrCtl[id]
        if (c == null) {
            if (slideActive[id]) slideTo(id, null, x, y)
            return
        }
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> updateDir(c, x, y, false)
            Kind.BUTTON -> if (c.def.role == Role.FACE) slideTo(id, c, x, y)
            else -> {}
        }
    }

    /** Finger-sliding across face buttons: release the old key and press the new one instantly. */
    private fun slideTo(id: Int, cur: Ctl?, x: Float, y: Float) {
        val n = hitCtl(x, y, 1.05f, true, false)
        if (n === cur) return
        if (cur != null) {
            release(cur)
            cur.pointer = -1
            ptrCtl[id] = null
        }
        if (n != null && n.pointer == -1) {
            n.pointer = id
            ptrCtl[id] = n
            press(n)
        }
        invalidate()
    }

    private fun onUp(id: Int, x: Float, y: Float) {
        if (id < 0 || id >= 32) return
        val f = fixedDown[id]
        if (f != 0) {
            fixedDown[id] = 0
            if (hitFixed(x, y) == f) fire(f)
            return
        }
        if (editMode) {
            editUp(id)
            return
        }
        slideActive[id] = false
        val c = ptrCtl[id] ?: return
        ptrCtl[id] = null
        c.pointer = -1
        when (c.def.kind) {
            Kind.DPAD, Kind.JOY -> {
                c.dir = 0
                c.kx = 0f
                c.ky = 0f
                GamepadEngine.setDirection(c.slot, 0, c.def.kind == Kind.JOY)
            }
            Kind.BUTTON -> release(c)
            Kind.HSDM -> {
                c.pressed = false
                removeCallbacks(longPress)
                longCtl = null
            }
            Kind.FLIP -> c.pressed = false
        }
        invalidate()
    }

    private fun cancelAll() {
        removeCallbacks(longPress)
        longCtl = null
        for (c in ctls) {
            c.pointer = -1
            c.pressed = false
            c.dir = 0
            c.kx = 0f
            c.ky = 0f
        }
        ptrCtl.fill(null)
        slideActive.fill(false)
        fixedDown.fill(0)
        dragPointer = -1
        dragCtl = null
        GamepadEngine.releaseAll()
        invalidate()
    }

    override fun onDetachedFromWindow() {
        GamepadEngine.listener = null
        GamepadEngine.releaseAll()
        super.onDetachedFromWindow()
    }

    // ------------------------------------------------------------------ direction logic

    private fun computeDir(dx: Float, dy: Float, r: Float, prev: Int): Int {
        val m = hypot(dx, dy) / r * profile.sensitivity
        if (m < profile.deadzone) return 0
        val ax = abs(dx)
        val ay = abs(dy)
        val hOn = (prev and (Dir.LEFT or Dir.RIGHT)) != 0
        val vOn = (prev and (Dir.UP or Dir.DOWN)) != 0
        val rh = if (hOn) 0.32f else 0.42f
        val rv = if (vOn) 0.32f else 0.42f
        var d = 0
        if (ax > ay * rh) d = d or (if (dx > 0f) Dir.RIGHT else Dir.LEFT)
        if (ay > ax * rv) d = d or (if (dy > 0f) Dir.DOWN else Dir.UP)
        return d
    }

    private fun updateDir(c: Ctl, x: Float, y: Float, initial: Boolean) {
        val dx = x - c.cx
        val dy = y - c.cy
        val r = c.w / 2f
        val d = computeDir(dx, dy, r, c.dir)
        val len = hypot(dx, dy)
        val maxK = r * 0.62f
        if (len > maxK && len > 0f) {
            c.kx = dx * maxK / len
            c.ky = dy * maxK / len
        } else {
            c.kx = dx
            c.ky = dy
        }
        if (d != c.dir || initial) {
            val changed = d != c.dir
            c.dir = d
            pushDir(c)
            if (changed && d != 0) haptics?.tick()
        }
        invalidate()
    }

    private fun pushDir(c: Ctl) {
        val joy = c.def.kind == Kind.JOY
        val out = if (joy && facingLeft) Dir.mirror(c.dir) else c.dir
        GamepadEngine.setDirection(c.slot, out, joy)
    }

    // ------------------------------------------------------------------ edit mode

    private fun editDown(id: Int, x: Float, y: Float) {
        if (dragPointer != -1) return
        val c = hitCtl(x, y, 1.1f, false, true)
        if (c == null) {
            select(null)
            return
        }
        dragPointer = id
        dragCtl = c
        dragDX = x - c.cx
        dragDY = y - c.cy
        select(c.def.id)
    }

    private fun editMove(id: Int, x: Float, y: Float) {
        if (id != dragPointer) return
        val c = dragCtl ?: return
        c.spec.x = ((x - dragDX - sl) / sw).coerceIn(0f, 1f)
        c.spec.y = ((y - dragDY - st) / sh).coerceIn(0f, 1f)
        place(c)
        invalidate()
    }

    private fun editUp(id: Int) {
        if (id != dragPointer) return
        dragPointer = -1
        dragCtl = null
        host?.onLayoutEdited()
    }

    companion object {
        private const val FIX_BACK = 1
        private const val FIX_LED = 2
        private const val FIX_GEAR = 3

        private val DIR4 = intArrayOf(Dir.UP, Dir.DOWN, Dir.LEFT, Dir.RIGHT)
        private val DX4 = floatArrayOf(0f, 0f, -1f, 1f)
        private val DY4 = floatArrayOf(-1f, 1f, 0f, 0f)

        // 8-way: U, UR, R, DR, D, DL, L, UL
        private const val K = 0.70710678f
        private val JX = floatArrayOf(0f, K, 1f, K, 0f, -K, -1f, -K)
        private val JY = floatArrayOf(-1f, -K, 0f, K, 1f, K, 0f, -K)
        private val JBIT = intArrayOf(
            Dir.UP, Dir.UP or Dir.RIGHT, Dir.RIGHT, Dir.DOWN or Dir.RIGHT,
            Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT, Dir.UP or Dir.LEFT
        )

        private val HAT_NAMES = arrayOf("-", "UP", "UP-RIGHT", "RIGHT", "DOWN-RIGHT", "DOWN", "DOWN-LEFT", "LEFT", "UP-LEFT")
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/Haptics.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager

/** Customizable haptics (0 = off .. 100 = strong). Falls back gracefully without amplitude control. */
class Haptics(ctx: Context) {

    private val vib: Vibrator? = try {
        if (Build.VERSION.SDK_INT >= 31) {
            (ctx.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as? VibratorManager)?.defaultVibrator
        } else {
            @Suppress("DEPRECATION")
            ctx.getSystemService(Context.VIBRATOR_SERVICE) as? Vibrator
        }
    } catch (e: Throwable) {
        null
    }

    private val hasAmplitude: Boolean = try {
        vib?.hasAmplitudeControl() == true
    } catch (e: Throwable) {
        false
    }

    private var effect: VibrationEffect? = null

    fun setIntensity(percent: Int) {
        val p = percent.coerceIn(0, 100)
        effect = if (p <= 0 || vib == null || !vib.hasVibrator()) {
            null
        } else try {
            if (hasAmplitude) {
                val ms = 8L + p / 10            // 8..18 ms
                val amp = (p * 255 / 100).coerceIn(1, 255)
                VibrationEffect.createOneShot(ms, amp)
            } else {
                // No amplitude control: scale the duration instead (6..31 ms)
                val ms = 6L + p / 4
                VibrationEffect.createOneShot(ms, VibrationEffect.DEFAULT_AMPLITUDE)
            }
        } catch (e: Throwable) {
            null
        }
    }

    fun tick() {
        val e = effect ?: return
        try {
            vib?.vibrate(e)
        } catch (t: Throwable) {
            // ignore
        }
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/HidDescriptor.kt'] = r'''package com.neonpad.gamepad

/**
 * Standard Android gamepad HID descriptor (Generic Desktop / Game Pad).
 *
 * Report layout (Report ID 1, payload = 5 bytes, the ID is NOT part of the payload we send):
 *   byte 0..1 : 16 buttons (usage page 0x09, bit N = button N+1)
 *   byte 2    : low nibble = hat switch (0 = neutral, 1=N 2=NE 3=E 4=SE 5=S 6=SW 7=W 8=NW), high nibble padding
 *   byte 3    : Left stick X, signed -127..127
 *   byte 4    : Left stick Y, signed -127..127 (positive = down)
 *
 * Bit order (maps to Android generic.kl):
 *   0=A 1=B 2=C(spare) 3=X 4=Y 5=Z(spare) 6=L1 7=R1 8=L2 9=R2 10=Select 11=Start 12=Mode 13=L3 14=R3 15=spare
 */
object HidDescriptor {
    const val REPORT_ID = 1

    private val RAW = intArrayOf(
        0x05, 0x01,             // Usage Page (Generic Desktop)
        0x09, 0x05,             // Usage (Game Pad)
        0xA1, 0x01,             // Collection (Application)
        0x85, REPORT_ID,        //   Report ID
        // ---- 16 buttons ----
        0x05, 0x09,             //   Usage Page (Button)
        0x19, 0x01,             //   Usage Minimum (1)
        0x29, 0x10,             //   Usage Maximum (16)
        0x15, 0x00,             //   Logical Minimum (0)
        0x25, 0x01,             //   Logical Maximum (1)
        0x75, 0x01,             //   Report Size (1)
        0x95, 0x10,             //   Report Count (16)
        0x81, 0x02,             //   Input (Data, Var, Abs)
        // ---- Hat switch (D-Pad) ----
        0x05, 0x01,             //   Usage Page (Generic Desktop)
        0x09, 0x39,             //   Usage (Hat switch)
        0x15, 0x01,             //   Logical Minimum (1)
        0x25, 0x08,             //   Logical Maximum (8)
        0x35, 0x00,             //   Physical Minimum (0)
        0x46, 0x3B, 0x01,       //   Physical Maximum (315)
        0x65, 0x14,             //   Unit (Degrees)
        0x75, 0x04,             //   Report Size (4)
        0x95, 0x01,             //   Report Count (1)
        0x81, 0x42,             //   Input (Data, Var, Abs, Null state)
        0x65, 0x00,             //   Unit (None)
        0x75, 0x04,             //   Report Size (4)
        0x95, 0x01,             //   Report Count (1)
        0x81, 0x03,             //   Input (Const) - padding nibble
        // ---- Left analog stick X / Y ----
        0x05, 0x01,             //   Usage Page (Generic Desktop)
        0x09, 0x30,             //   Usage (X)
        0x09, 0x31,             //   Usage (Y)
        0x15, 0x81,             //   Logical Minimum (-127)
        0x25, 0x7F,             //   Logical Maximum (127)
        0x35, 0x00,             //   Physical Minimum (0)
        0x45, 0x00,             //   Physical Maximum (0)
        0x75, 0x08,             //   Report Size (8)
        0x95, 0x02,             //   Report Count (2)
        0x81, 0x02,             //   Input (Data, Var, Abs)
        0xC0                    // End Collection
    )

    val BYTES: ByteArray = ByteArray(RAW.size) { RAW[it].toByte() }
}

enum class HidState { STOPPED, NO_PERMISSION, BT_OFF, UNSUPPORTED, STARTING, READY, CONNECTING, CONNECTED, ERROR }

/** Process-wide status holder written by the service, read by the UI. */
object HidStatus {
    @Volatile
    var state: HidState = HidState.STOPPED
        private set

    @Volatile
    var message: String = "Service not running"
        private set

    @Volatile
    var deviceName: String? = null
        private set

    @Volatile
    var listener: (() -> Unit)? = null

    fun set(newState: HidState, msg: String, device: String? = null) {
        state = newState
        message = msg
        deviceName = device
        listener?.invoke()
    }

    val isConnected: Boolean get() = state == HidState.CONNECTED

    fun shortText(): String = when (state) {
        HidState.STOPPED -> "Stopped"
        HidState.NO_PERMISSION -> "Permission needed"
        HidState.BT_OFF -> "Bluetooth off"
        HidState.UNSUPPORTED -> "HID unsupported"
        HidState.STARTING -> "Starting..."
        HidState.READY -> "Tap to pair"
        HidState.CONNECTING -> "Connecting..."
        HidState.CONNECTED -> "Connected"
        HidState.ERROR -> "Error - tap"
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/LayoutModel.kt'] = r'''package com.neonpad.gamepad

import org.json.JSONArray
import org.json.JSONObject

enum class Mode { STANDARD, KOF }
enum class Kind { DPAD, JOY, BUTTON, HSDM, FLIP }
enum class Role { DIR, FACE, SHOULDER, SYSTEM, MACRO }

/** HID button bits (bit N of the 16-bit button field). */
object Btn {
    const val A = 1 shl 0
    const val B = 1 shl 1
    const val C = 1 shl 2          // spare
    const val X = 1 shl 3
    const val Y = 1 shl 4
    const val Z = 1 shl 5          // spare - used for FAST FORWARD hotkey
    const val L1 = 1 shl 6
    const val R1 = 1 shl 7
    const val L2 = 1 shl 8
    const val R2 = 1 shl 9
    const val SELECT = 1 shl 10
    const val START = 1 shl 11
    const val HK_SAVE = 1 shl 12   // emulator hotkey: SAVE STATE
    const val L3 = 1 shl 13
    const val R3 = 1 shl 14
    const val HK_LOAD = 1 shl 15   // emulator hotkey: LOAD STATE
    const val HK_FF = Z            // emulator hotkey: FAST FORWARD

    val NAMES = arrayOf("A", "B", "C", "X", "Y", "FF", "L1", "R1", "L2", "R2", "SEL", "START", "SAVE", "L3", "R3", "LOAD")
}

/** Direction bitmask helpers. */
object Dir {
    const val UP = 1
    const val DOWN = 2
    const val LEFT = 4
    const val RIGHT = 8

    fun mirror(d: Int): Int {
        var r = d and (LEFT or RIGHT).inv()
        if ((d and LEFT) != 0) r = r or RIGHT
        if ((d and RIGHT) != 0) r = r or LEFT
        return r
    }

    /** HID hat value: 0 = neutral, 1=N 2=NE 3=E 4=SE 5=S 6=SW 7=W 8=NW */
    fun hat(d: Int): Int = when (d) {
        UP -> 1
        UP or RIGHT -> 2
        RIGHT -> 3
        DOWN or RIGHT -> 4
        DOWN -> 5
        DOWN or LEFT -> 6
        LEFT -> 7
        UP or LEFT -> 8
        else -> 0
    }
}

/**
 * Static definition of a control. x/y are normalized (0..1) centre positions inside the safe area,
 * size is the control height as a fraction of the safe-area height.
 */
class ControlDef(
    val id: String,
    val label: String,
    val kind: Kind,
    val role: Role,
    val mask: Int,
    val size: Float,
    val aspect: Float,
    val x: Float,
    val y: Float,
    val faceIdx: Int = -1,
    val visible: Boolean = true,
    val color: Int = -1
)

object Controls {

    private fun coin() = ControlDef("coin", "COIN", Kind.BUTTON, Role.SYSTEM, Btn.SELECT, 0.095f, 2.3f, 0.43f, 0.07f)
    private fun start() = ControlDef("start", "START", Kind.BUTTON, Role.SYSTEM, Btn.START, 0.095f, 2.3f, 0.57f, 0.07f)

    val STANDARD: List<ControlDef> = listOf(
        ControlDef("dpad", "D-PAD", Kind.DPAD, Role.DIR, 0, 0.52f, 1f, 0.14f, 0.66f),
        ControlDef("a", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.17f, 1f, 0.86f, 0.77f, faceIdx = 0),
        ControlDef("b", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.17f, 1f, 0.922f, 0.64f, faceIdx = 1),
        ControlDef("x", "X", Kind.BUTTON, Role.FACE, Btn.X, 0.17f, 1f, 0.798f, 0.64f, faceIdx = 2),
        ControlDef("y", "Y", Kind.BUTTON, Role.FACE, Btn.Y, 0.17f, 1f, 0.86f, 0.51f, faceIdx = 3),
        ControlDef("l2", "L2", Kind.BUTTON, Role.SHOULDER, Btn.L2, 0.12f, 1.7f, 0.065f, 0.24f),
        ControlDef("l1", "L1", Kind.BUTTON, Role.SHOULDER, Btn.L1, 0.12f, 1.7f, 0.185f, 0.24f),
        ControlDef("r1", "R1", Kind.BUTTON, Role.SHOULDER, Btn.R1, 0.12f, 1.7f, 0.815f, 0.24f),
        ControlDef("r2", "R2", Kind.BUTTON, Role.SHOULDER, Btn.R2, 0.12f, 1.7f, 0.935f, 0.24f),
        ControlDef("l3", "L3", Kind.BUTTON, Role.SHOULDER, Btn.L3, 0.13f, 1f, 0.30f, 0.80f, visible = false),
        ControlDef("r3", "R3", Kind.BUTTON, Role.SHOULDER, Btn.R3, 0.13f, 1f, 0.70f, 0.80f, visible = false),
        coin(),
        start()
    )

    val KOF: List<ControlDef> = listOf(
        ControlDef("joy", "JOYSTICK", Kind.JOY, Role.DIR, 0, 0.58f, 1f, 0.17f, 0.64f),
        ControlDef("ka", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.21f, 1f, 0.58f, 0.78f, faceIdx = 0),
        ControlDef("kb", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.21f, 1f, 0.69f, 0.72f, faceIdx = 1),
        ControlDef("kc", "C", Kind.BUTTON, Role.FACE, Btn.X, 0.21f, 1f, 0.80f, 0.66f, faceIdx = 2),
        ControlDef("kd", "D", Kind.BUTTON, Role.FACE, Btn.Y, 0.21f, 1f, 0.91f, 0.60f, faceIdx = 3),
        ControlDef("kab", "AB", Kind.BUTTON, Role.FACE, Btn.A or Btn.B, 0.12f, 1f, 0.635f, 0.58f, visible = false),
        ControlDef("kbc", "BC", Kind.BUTTON, Role.FACE, Btn.B or Btn.X, 0.12f, 1f, 0.745f, 0.52f, visible = false),
        ControlDef("kcd", "CD", Kind.BUTTON, Role.FACE, Btn.X or Btn.Y, 0.12f, 1f, 0.855f, 0.46f, visible = false),
        ControlDef("hsdm", "HSDM", Kind.HSDM, Role.MACRO, 0, 0.21f, 1f, 0.42f, 0.74f, color = 6),
        ControlDef("flip", "FLIP", Kind.FLIP, Role.MACRO, 0, 0.11f, 1f, 0.42f, 0.50f),
        coin(),
        start()
    )

    fun defs(m: Mode): List<ControlDef> = if (m == Mode.STANDARD) STANDARD else KOF

    fun defaults(m: Mode): MutableList<ControlSpec> = defs(m).map { ControlSpec.default(it) }.toMutableList()
}

/** User-editable, persisted state of one control. */
class ControlSpec(
    val id: String,
    var x: Float,
    var y: Float,
    var scale: Float = 1f,
    var color: Int = -1,          // -1 = theme colour, 0..7 = swatch index
    var visible: Boolean = true,
    var turbo: Boolean = false,
    var alpha: Float = 1f
) {
    fun toJson(): JSONObject = JSONObject()
        .put("id", id)
        .put("x", x.toDouble())
        .put("y", y.toDouble())
        .put("s", scale.toDouble())
        .put("c", color)
        .put("v", visible)
        .put("t", turbo)
        .put("a", alpha.toDouble())

    companion object {
        fun default(d: ControlDef) = ControlSpec(d.id, d.x, d.y, 1f, d.color, d.visible, false, 1f)

        fun fromJson(o: JSONObject, d: ControlDef): ControlSpec {
            val c = o.optInt("c", d.color)
            return ControlSpec(
                d.id,
                o.optDouble("x", d.x.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("y", d.y.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("s", 1.0).toFloat().coerceIn(0.4f, 2.5f),
                if (c in 0..7) c else -1,
                o.optBoolean("v", d.visible),
                o.optBoolean("t", false),
                o.optDouble("a", 1.0).toFloat().coerceIn(0.15f, 1f)
            )
        }
    }
}

/** A complete layout profile (both modes + global sliders + theme). */
class Profile(
    var standard: MutableList<ControlSpec> = Controls.defaults(Mode.STANDARD),
    var kof: MutableList<ControlSpec> = Controls.defaults(Mode.KOF),
    var theme: Int = 0,
    var haptic: Int = 60,
    var deadzone: Float = 0.08f,
    var sensitivity: Float = 1f,
    var neon: Float = 1f
) {
    fun specs(m: Mode): MutableList<ControlSpec> = if (m == Mode.STANDARD) standard else kof

    fun resetGlobals() {
        haptic = 60
        deadzone = 0.08f
        sensitivity = 1f
        neon = 1f
    }

    fun toJson(): JSONObject {
        val std = JSONArray()
        for (s in standard) std.put(s.toJson())
        val k = JSONArray()
        for (s in kof) k.put(s.toJson())
        return JSONObject()
            .put("app", "NeonPad")
            .put("version", 1)
            .put("theme", theme)
            .put("haptic", haptic)
            .put("deadzone", deadzone.toDouble())
            .put("sensitivity", sensitivity.toDouble())
            .put("neon", neon.toDouble())
            .put("standard", std)
            .put("kof", k)
    }

    companion object {
        private fun merge(arr: JSONArray?, mode: Mode): MutableList<ControlSpec> {
            val byId = HashMap<String, JSONObject>()
            if (arr != null) {
                for (i in 0 until arr.length()) {
                    val j = arr.optJSONObject(i) ?: continue
                    byId[j.optString("id")] = j
                }
            }
            return Controls.defs(mode).map { d ->
                val j = byId[d.id]
                if (j != null) ControlSpec.fromJson(j, d) else ControlSpec.default(d)
            }.toMutableList()
        }

        /** Throws IllegalArgumentException when the JSON is not a NeonPad layout. */
        fun fromJson(o: JSONObject): Profile {
            if (!o.has("standard") && !o.has("kof")) throw IllegalArgumentException("Not a NeonPad layout")
            return Profile(
                merge(o.optJSONArray("standard"), Mode.STANDARD),
                merge(o.optJSONArray("kof"), Mode.KOF),
                o.optInt("theme", 0).coerceIn(0, 3),
                o.optInt("haptic", 60).coerceIn(0, 100),
                o.optDouble("deadzone", 0.08).toFloat().coerceIn(0f, 0.4f),
                o.optDouble("sensitivity", 1.0).toFloat().coerceIn(0.5f, 2f),
                o.optDouble("neon", 1.0).toFloat().coerceIn(0.3f, 1f)
            )
        }
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/MacroLibrary.kt'] = r'''package com.neonpad.gamepad

/**
 * KOF 2002 HSDM presets. Sequences are written "facing right":  R = forward, L = back.
 * Syntax:  <directions> + <buttons>      e.g.  "D DR R DR D DL L + AC"
 * Directions : U D L R UL UR DL DR  (also F B DF DB UF UB N, or arrows)
 * Motions    : QCF QCB HCF HCB DP RDP     Repeat: "HCB x2"
 * Buttons    : A B C D  (C = X bit, D = Y bit)
 *
 * NOTE: The character -> command assignments below are best effort. Check the in-game command list
 * and use the "Custom sequence" option (Settings > HSDM preset) to fix any character.
 */
object MacroLibrary {

    class Preset(val key: String, val seq: String)

    const val CUSTOM = "CUSTOM"
    const val DEFAULT_KEY = "K9999"
    const val CUSTOM_EXAMPLE = "D DR R DR D DL L + AC"

    private const val G1 = "D DR R DR D DL L + AC"       // Iori / Terry / Ryo / Robert / Takuma / Yamazaki
    private const val G2 = "D DR R D DR R + AC"          // Kyo / K' / Whip / Vanessa / Seth
    private const val G3 = "D DL L DL D DR R + BD"       // Leona / Mai / Athena / Yuri / King / Kula

    val PRESETS: List<Preset> = buildList {
        add(Preset("K9999", "L + ABCD"))                 // 7UP: Back + ABCD
        for (n in listOf("Iori", "Terry", "Ryo", "Robert", "Takuma", "Yamazaki")) add(Preset(n, G1))
        for (n in listOf("Kyo", "K'", "Whip", "Vanessa", "Seth")) add(Preset(n, G2))
        for (n in listOf("Leona", "Mai", "Athena", "Yuri", "King", "Kula")) add(Preset(n, G3))
        add(Preset("Rugal", "HCB x2 + BD"))
        add(Preset("Clark", "HCB x2 + AC"))
        add(Preset("Ralf", "HCB x2 + BD"))
        add(Preset("Daimon", "HCB x2 + AC"))
        add(Preset("Yashiro", "HCB x2 + ABCD"))
        add(Preset("Shermie", "HCB x2 + BD"))
        add(Preset("Chris", "HCB x2 + AC"))
        add(Preset("Billy", "HCB x2 + BD"))
        add(Preset("Angel", "HCB + BCD"))
        // Special sequences (best effort - verify in the in-game command list)
        add(Preset("Choi", "D DL L D DL L + BD"))
        add(Preset("Chang", "D DR R DR D DL L + BD"))
        add(Preset("Chin", "D DL L DL D DR R + AC"))
        add(Preset("Kensou", "D DR R D DR R + BD"))
        add(Preset("Ramon", "D DL L D DL L + AC"))
        add(Preset("Maxima", "D DL L DL D DR R + AC"))
        // Generic helpers
        add(Preset("Generic QCFx2 AC", "QCF x2 + AC"))
        add(Preset("Generic QCBx2 BD", "QCB x2 + BD"))
        add(Preset("Generic HCFx2 AC", "HCF x2 + AC"))
    }

    fun find(key: String): Preset? = PRESETS.firstOrNull { it.key == key }

    fun sequenceFor(key: String, custom: String): String =
        if (key == CUSTOM) custom else (find(key)?.seq ?: PRESETS[0].seq)

    fun stepsFor(key: String, custom: String): List<GamepadEngine.MacroStep>? = parse(sequenceFor(key, custom))

    private val ARROWS = mapOf(
        "U" to "\u2191", "D" to "\u2193", "L" to "\u2190", "R" to "\u2192",
        "UL" to "\u2196", "UR" to "\u2197", "DL" to "\u2199", "DR" to "\u2198"
    )

    /** Human readable version of a sequence (letters -> arrows). */
    fun pretty(seq: String): String =
        seq.trim().split(' ').filter { it.isNotEmpty() }.joinToString(" ") { ARROWS[it.uppercase()] ?: it }

    private fun expand(tok: String): List<Int>? = when (tok) {
        "N" -> listOf(0)
        "U", "UP" -> listOf(Dir.UP)
        "D", "DOWN" -> listOf(Dir.DOWN)
        "L", "B" -> listOf(Dir.LEFT)
        "R", "F" -> listOf(Dir.RIGHT)
        "UL", "UB" -> listOf(Dir.UP or Dir.LEFT)
        "UR", "UF" -> listOf(Dir.UP or Dir.RIGHT)
        "DL", "DB" -> listOf(Dir.DOWN or Dir.LEFT)
        "DR", "DF" -> listOf(Dir.DOWN or Dir.RIGHT)
        "QCF" -> listOf(Dir.DOWN, Dir.DOWN or Dir.RIGHT, Dir.RIGHT)
        "QCB" -> listOf(Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT)
        "HCF" -> listOf(Dir.LEFT, Dir.DOWN or Dir.LEFT, Dir.DOWN, Dir.DOWN or Dir.RIGHT, Dir.RIGHT)
        "HCB" -> listOf(Dir.RIGHT, Dir.DOWN or Dir.RIGHT, Dir.DOWN, Dir.DOWN or Dir.LEFT, Dir.LEFT)
        "DP" -> listOf(Dir.RIGHT, Dir.DOWN, Dir.DOWN or Dir.RIGHT)
        "RDP" -> listOf(Dir.LEFT, Dir.DOWN, Dir.DOWN or Dir.LEFT)
        else -> null
    }

    /**
     * Converts a sequence to timed steps: every directional step lasts ~25ms, the last direction is held
     * together with the buttons for ~40ms. Returns null when the text is invalid.
     */
    fun parse(input: String): List<GamepadEngine.MacroStep>? {
        val sb = StringBuilder()
        for (ch in input.uppercase()) {
            when (ch) {
                '\u2191' -> sb.append(" U ")
                '\u2193' -> sb.append(" D ")
                '\u2190' -> sb.append(" L ")
                '\u2192' -> sb.append(" R ")
                '\u2196' -> sb.append(" UL ")
                '\u2197' -> sb.append(" UR ")
                '\u2199' -> sb.append(" DL ")
                '\u2198' -> sb.append(" DR ")
                '\u00D7' -> sb.append('X')
                else -> sb.append(ch)
            }
        }
        val parts = sb.toString().split("+")
        if (parts.size > 2) return null
        val btnPart = if (parts.size == 2) parts[1] else ""

        val dirs = ArrayList<Int>()
        var lastExp: List<Int> = emptyList()
        val repeat = Regex("^X(\\d+)$")
        for (tok in parts[0].split(' ', ',', '\t', '-', '>').filter { it.isNotEmpty() }) {
            val m = repeat.find(tok)
            if (m != null) {
                val n = m.groupValues[1].toIntOrNull() ?: return null
                if (n < 1 || n > 4 || lastExp.isEmpty()) return null
                for (i in 1 until n) dirs.addAll(lastExp)
                continue
            }
            val exp = expand(tok) ?: return null
            dirs.addAll(exp)
            lastExp = exp
        }

        var mask = 0
        for (ch in btnPart) {
            when (ch) {
                'A' -> mask = mask or Btn.A
                'B' -> mask = mask or Btn.B
                'C' -> mask = mask or Btn.X
                'D' -> mask = mask or Btn.Y
                ' ', ',' -> {}
                else -> return null
            }
        }
        if (dirs.isEmpty() && mask == 0) return null
        if (dirs.size > 24) return null

        val steps = ArrayList<GamepadEngine.MacroStep>()
        if (dirs.isEmpty()) {
            steps.add(GamepadEngine.MacroStep(0, mask, GamepadEngine.MACRO_FINAL_HOLD_MS))
        } else {
            for (i in 0 until dirs.size - 1) steps.add(GamepadEngine.MacroStep(dirs[i], 0, GamepadEngine.MACRO_STEP_MS))
            steps.add(GamepadEngine.MacroStep(dirs[dirs.size - 1], mask, GamepadEngine.MACRO_FINAL_HOLD_MS))
        }
        return steps
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/MainActivity.kt'] = r'''package com.neonpad.gamepad

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.bluetooth.BluetoothAdapter
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.InputType
import android.view.Gravity
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.Toast
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import org.json.JSONObject

class MainActivity : Activity() {

    private lateinit var prefs: Prefs
    private lateinit var haptics: Haptics
    private lateinit var gamepad: GamepadView
    private lateinit var editPanel: EditPanel
    private lateinit var drawer: SettingsDrawer
    private lateinit var root: FrameLayout

    private val ui = Handler(Looper.getMainLooper())
    private var permissionsAsked = false

    private val profile: Profile get() = gamepad.profile

    companion object {
        private const val REQ_PERMS = 10
        private const val REQ_DISCOVERABLE = 11
        private const val REQ_ENABLE_BT = 12
        const val PAIR_HELP = "Open Bluetooth settings on your Android TV and select 'NeonPad' to connect"
    }

    // ------------------------------------------------------------------ lifecycle

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = Prefs(this)
        haptics = Haptics(this)

        val lp = window.attributes
        lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        window.attributes = lp
        WindowCompat.setDecorFitsSystemWindows(window, false)
        applyKeepOn()

        gamepad = GamepadView(this)
        gamepad.haptics = haptics
        gamepad.profile = prefs.loadProfile()
        gamepad.mode = prefs.mode
        gamepad.facingLeft = prefs.facingLeft
        haptics.setIntensity(profile.haptic)
        applyHsdmLabel()

        root = FrameLayout(this)
        root.setBackgroundColor(Color.BLACK)
        root.addView(gamepad, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        editPanel = EditPanel(this, gamepad, editHost)
        editPanel.visibility = android.view.View.GONE
        root.addView(editPanel, FrameLayout.LayoutParams(Ui.dp(this, 320f), Ui.MATCH, Gravity.END))

        drawer = SettingsDrawer(this, settingsHost)
        root.addView(drawer, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        gamepad.host = gamepadHost
        setContentView(root)

        ViewCompat.setOnApplyWindowInsetsListener(root) { _, insets ->
            val i = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            gamepad.setSafeInsets(i.left, i.top, i.right, i.bottom)
            editPanel.applyInsets(i.left, i.top, i.right, i.bottom)
            drawer.applyInsets(i.left, i.top, i.right, i.bottom)
            insets
        }

        HidStatus.listener = { ui.post { onHidStatus() } }
        onHidStatus()
        hideSystemBars()
        ensurePermissionsAndStart()
    }

    override fun onResume() {
        super.onResume()
        hideSystemBars()
        onHidStatus()
    }

    override fun onPause() {
        gamepad.editMode = false
        editPanel.hide()
        prefs.saveProfile(profile)
        super.onPause()
    }

    override fun onDestroy() {
        HidStatus.listener = null
        GamepadEngine.listener = null
        super.onDestroy()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus) hideSystemBars()
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        when {
            drawer.visibility == android.view.View.VISIBLE -> drawer.hide()
            gamepad.editMode -> enterEdit(false)
            else -> confirmExit()
        }
    }

    // ------------------------------------------------------------------ immersive / window

    private fun hideBars(w: Window) {
        val c = WindowCompat.getInsetsController(w, w.decorView)
        c.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
        c.hide(WindowInsetsCompat.Type.systemBars())
    }

    private fun hideSystemBars() = hideBars(window)

    private fun applyKeepOn() {
        if (prefs.keepScreenOn) window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
    }

    /** Shows an AlertDialog without letting the system bars flash back in. */
    private fun showDlg(b: AlertDialog.Builder): AlertDialog {
        val d = b.create()
        d.window?.setFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE, WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE)
        d.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE or WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
        d.show()
        d.window?.let {
            hideBars(it)
            it.clearFlags(WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE)
        }
        return d
    }

    private fun builder(): AlertDialog.Builder = AlertDialog.Builder(this, R.style.NeonDialog)

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()

    // ------------------------------------------------------------------ permissions & service

    private fun btPermissions(): List<String> =
        if (Build.VERSION.SDK_INT >= 31) listOf(
            Manifest.permission.BLUETOOTH_CONNECT,
            Manifest.permission.BLUETOOTH_ADVERTISE,
            Manifest.permission.BLUETOOTH_SCAN
        ) else emptyList()

    private fun allPermissions(): List<String> =
        if (Build.VERSION.SDK_INT >= 33) btPermissions() + Manifest.permission.POST_NOTIFICATIONS else btPermissions()

    private fun granted(p: String) = checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED

    private fun hasConnect() = Build.VERSION.SDK_INT < 31 || granted(Manifest.permission.BLUETOOTH_CONNECT)

    private fun ensurePermissionsAndStart() {
        val missing = allPermissions().filter { !granted(it) }
        if (missing.isEmpty()) {
            startHidService()
            return
        }
        permissionsAsked = true
        try {
            requestPermissions(missing.toTypedArray(), REQ_PERMS)
        } catch (e: Throwable) {
            HidStatus.set(HidState.NO_PERMISSION, "Could not request permissions")
        }
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode != REQ_PERMS) return
        if (hasConnect()) {
            startHidService()
        } else {
            HidStatus.set(HidState.NO_PERMISSION, "Bluetooth permission denied - tap the LED to grant it")
            val blocked = btPermissions().any { !granted(it) && !shouldShowRequestPermissionRationale(it) }
            if (blocked) showSettingsDialog()
        }
    }

    private fun showSettingsDialog() {
        showDlg(
            builder().setTitle("Bluetooth permission needed")
                .setMessage("NeonPad needs the Nearby devices (Bluetooth) permission to act as a gamepad. Enable it in the app settings.")
                .setPositiveButton("Open settings") { _, _ ->
                    try {
                        startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName")))
                    } catch (e: Throwable) {
                        toast("Open Android Settings > Apps > NeonPad > Permissions")
                    }
                }
                .setNegativeButton("Not now", null)
        )
    }

    private fun startHidService() {
        try {
            ContextCompat.startForegroundService(this, Intent(this, BluetoothHidService::class.java))
        } catch (e: Throwable) {
            HidStatus.set(HidState.ERROR, "Could not start service: ${e.message}")
        }
    }

    private fun onHidStatus() {
        gamepad.setStatus(HidStatus.isConnected, HidStatus.shortText())
        if (drawer.visibility == android.view.View.VISIBLE) drawer.refresh()
    }

    // ------------------------------------------------------------------ LED: pairing helper / reconnect

    private fun onLed() {
        if (!hasConnect()) {
            val blocked = permissionsAsked && btPermissions().any { !granted(it) && !shouldShowRequestPermissionRationale(it) }
            if (blocked) showSettingsDialog() else ensurePermissionsAndStart()
            return
        }
        when (HidStatus.state) {
            HidState.STOPPED, HidState.ERROR, HidState.NO_PERMISSION -> {
                toast("Starting Bluetooth HID...")
                if (BluetoothHidService.instance != null) BluetoothHidService.instance?.resetHid() else startHidService()
                return
            }
            HidState.UNSUPPORTED -> {
                showDlg(
                    builder().setTitle("Bluetooth HID not available")
                        .setMessage(HidStatus.message + "\n\nSome Android Go / custom firmwares disable the Bluetooth HID Device profile. NeonPad cannot work on those devices.")
                        .setPositiveButton("OK", null)
                        .setNeutralButton("Retry") { _, _ -> BluetoothHidService.instance?.resetHid() ?: startHidService() }
                )
                return
            }
            HidState.BT_OFF -> {
                try {
                    startActivityForResult(Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE), REQ_ENABLE_BT)
                } catch (e: Throwable) {
                    toast("Please turn Bluetooth on")
                }
                return
            }
            HidState.CONNECTED -> {
                showDlg(
                    builder().setTitle("Connected")
                        .setMessage("Connected to ${HidStatus.deviceName ?: "your TV"}.")
                        .setPositiveButton("OK", null)
                        .setNegativeButton("Disconnect") { _, _ -> BluetoothHidService.instance?.disconnectHost() }
                )
                return
            }
            else -> {}
        }
        // READY / STARTING / CONNECTING: one-tap reconnect + make discoverable + helper
        BluetoothHidService.instance?.reconnectLastHost()
        requestDiscoverable()
    }

    private fun requestDiscoverable() {
        try {
            val i = Intent(BluetoothAdapter.ACTION_REQUEST_DISCOVERABLE)
            i.putExtra(BluetoothAdapter.EXTRA_DISCOVERABLE_DURATION, 120)
            startActivityForResult(i, REQ_DISCOVERABLE)
            Toast.makeText(this, PAIR_HELP, Toast.LENGTH_LONG).show()
        } catch (e: Throwable) {
            showPairHelper()
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQ_DISCOVERABLE) showPairHelper()
        if (requestCode == REQ_ENABLE_BT) hideSystemBars()
    }

    private fun showPairHelper() {
        showDlg(
            builder().setTitle("Pair with your TV")
                .setMessage(PAIR_HELP)
                .setPositiveButton("Got it", null)
                .setNeutralButton("Phone Bluetooth settings") { _, _ ->
                    try {
                        startActivity(Intent(Settings.ACTION_BLUETOOTH_SETTINGS))
                    } catch (e: Throwable) {
                        toast("Could not open Bluetooth settings")
                    }
                }
        )
    }

    private fun confirmExit() {
        showDlg(
            builder().setTitle("Exit NeonPad?")
                .setMessage("The Bluetooth gamepad connection will be closed.")
                .setPositiveButton("Exit") { _, _ ->
                    stopService(Intent(this, BluetoothHidService::class.java))
                    finishAndRemoveTask()
                }
                .setNegativeButton("Stay", null)
        )
    }

    // ------------------------------------------------------------------ HSDM

    private fun applyHsdmLabel() {
        gamepad.hsdmLabel = if (prefs.hsdmKey == MacroLibrary.CUSTOM) "CUSTOM" else prefs.hsdmKey
    }

    private fun hsdmSummary(): String =
        if (prefs.hsdmKey == MacroLibrary.CUSTOM) "Custom: " + MacroLibrary.pretty(prefs.customMacro)
        else prefs.hsdmKey + ":  " + MacroLibrary.pretty(MacroLibrary.sequenceFor(prefs.hsdmKey, prefs.customMacro))

    private fun runHsdm() {
        val steps = MacroLibrary.stepsFor(prefs.hsdmKey, prefs.customMacro)
        if (steps == null) {
            toast("Invalid HSDM sequence - check Settings")
            return
        }
        GamepadEngine.runMacro(steps, gamepad.facingLeft)
    }

    private fun pickHsdm() {
        val items = MacroLibrary.PRESETS.map { it.key + "    " + MacroLibrary.pretty(it.seq) } + "Custom sequence..."
        showDlg(
            builder().setTitle("KOF 2002 HSDM preset")
                .setItems(items.toTypedArray()) { _, i ->
                    if (i < MacroLibrary.PRESETS.size) {
                        prefs.hsdmKey = MacroLibrary.PRESETS[i].key
                        applyHsdmLabel()
                        drawer.refresh()
                        toast("HSDM: " + prefs.hsdmKey)
                    } else {
                        customHsdm()
                    }
                }
                .setNegativeButton("Cancel", null)
        )
    }

    private fun customHsdm() {
        val et = styledEdit("e.g. " + MacroLibrary.CUSTOM_EXAMPLE, prefs.customMacro, 3)
        showDlg(builder().setTitle("Custom HSDM sequence")
            .setMessage(
                "Write it facing right. Directions: U D L R UL UR DL DR (or arrows), motions QCF QCB HCF HCB DP, " +
                    "repeat with x2. Buttons after '+': A B C D."
            )
            .setView(et)
            .setPositiveButton("Use") { _, _ ->
                val s = et.text.toString().trim()
                if (MacroLibrary.parse(s) == null) {
                    toast("Invalid sequence")
                } else {
                    prefs.customMacro = s
                    prefs.hsdmKey = MacroLibrary.CUSTOM
                    applyHsdmLabel()
                    drawer.refresh()
                }
            }
            .setNegativeButton("Cancel", null))
    }

    private fun styledEdit(hint: String, text: String, lines: Int): EditText {
        val et = EditText(this)
        et.setTextColor(Color.WHITE)
        et.setHintTextColor(0xFF777777.toInt())
        et.hint = hint
        et.setText(text)
        et.setTextColor(Color.WHITE)
        et.textSize = 13f
        if (lines > 1) {
            et.inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE
            et.setLines(lines)
            et.gravity = Gravity.TOP or Gravity.START
        } else {
            et.inputType = InputType.TYPE_CLASS_TEXT
            et.setSingleLine()
        }
        return et
    }

    // ------------------------------------------------------------------ edit mode

    private fun enterEdit(on: Boolean) {
        if (on) {
            drawer.hide()
            gamepad.editMode = true
            editPanel.refreshGlobals()
            editPanel.bind(null, null)
            editPanel.show()
        } else {
            gamepad.editMode = false
            editPanel.hide()
            prefs.saveProfile(profile)
        }
        drawer.refresh()
    }

    private fun applyProfile() {
        haptics.setIntensity(profile.haptic)
        editPanel.refreshGlobals()
        drawer.refresh()
        gamepad.invalidate()
        prefs.saveProfile(profile)
    }

    // ------------------------------------------------------------------ hosts

    private val gamepadHost = object : GamepadView.Host {
        override fun onBackTap() = confirmExit()
        override fun onLedTap() = onLed()
        override fun onSettingsTap() {
            if (drawer.visibility == android.view.View.VISIBLE) drawer.hide() else drawer.show()
        }

        override fun onHsdmPress() = runHsdm()
        override fun onHsdmLongPress() = pickHsdm()
        override fun onFlipPress() {
            prefs.facingLeft = !prefs.facingLeft
            gamepad.facingLeft = prefs.facingLeft
        }

        override fun onSelectionChanged(def: ControlDef?, spec: ControlSpec?) {
            editPanel.bind(def, spec)
        }

        override fun onLayoutEdited() {
            prefs.saveProfile(profile)
        }
    }

    private val editHost = object : EditPanel.Host {
        override fun onEditChanged() {
            prefs.saveProfile(profile)
        }

        override fun onGlobalChanged() {
            haptics.setIntensity(profile.haptic)
            gamepad.invalidate()
        }

        override fun onHapticTest() {
            haptics.setIntensity(profile.haptic)
            haptics.tick()
            prefs.saveProfile(profile)
        }

        override fun onResetDefault() {
            showDlg(
                builder().setTitle("Reset to default?")
                    .setMessage("Resets the current mode's layout and the global sliders. Your saved profiles are not touched.")
                    .setPositiveButton("Reset") { _, _ ->
                        val p = profile
                        if (gamepad.mode == Mode.STANDARD) p.standard = Controls.defaults(Mode.STANDARD)
                        else p.kof = Controls.defaults(Mode.KOF)
                        p.resetGlobals()
                        gamepad.profile = p
                        applyProfile()
                        toast("Layout reset")
                    }
                    .setNegativeButton("Cancel", null)
            )
        }

        override fun onSaveProfile() {
            val et = styledEdit("Profile name", "", 1)
            val b = builder().setTitle("Save profile")
                .setView(et)
                .setPositiveButton("Save") { _, _ ->
                    val n = et.text.toString().trim()
                    if (n.isEmpty()) {
                        toast("Enter a name")
                    } else {
                        prefs.saveNamed(n, profile)
                        toast("Saved '$n'")
                    }
                }
                .setNegativeButton("Cancel", null)
            showDlg(b)
        }

        override fun onLoadProfile() {
            val names = prefs.profileNames()
            if (names.isEmpty()) {
                toast("No saved profiles yet")
                return
            }
            showDlg(
                builder().setTitle("Load profile")
                    .setItems(names.toTypedArray()) { _, i ->
                        val p = prefs.loadNamed(names[i])
                        if (p == null) {
                            toast("Profile is damaged")
                        } else {
                            gamepad.profile = p
                            applyProfile()
                            toast("Loaded '${names[i]}'")
                        }
                    }
                    .setNeutralButton("Delete...") { _, _ -> deleteProfileDialog() }
                    .setNegativeButton("Cancel", null)
            )
        }

        override fun onExport() {
            val json = profile.toJson().toString(2)
            val et = styledEdit("", json, 8)
            et.setTextIsSelectable(true)
            showDlg(
                builder().setTitle("Export layout (JSON)")
                    .setView(et)
                    .setPositiveButton("Copy") { _, _ ->
                        val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                        cm.setPrimaryClip(ClipData.newPlainText("NeonPad layout", json))
                        toast("Copied to clipboard")
                    }
                    .setNegativeButton("Close", null)
            )
        }

        override fun onImport() {
            val et = styledEdit("Paste layout JSON here", "", 8)
            val d = showDlg(
                builder().setTitle("Import layout (JSON)")
                    .setView(et)
                    .setPositiveButton("Import") { _, _ ->
                        try {
                            val p = Profile.fromJson(JSONObject(et.text.toString().trim()))
                            gamepad.profile = p
                            applyProfile()
                            toast("Layout imported")
                        } catch (e: Exception) {
                            toast("Invalid layout JSON")
                        }
                    }
                    .setNeutralButton("Paste", null)
                    .setNegativeButton("Cancel", null)
            )
            d.getButton(AlertDialog.BUTTON_NEUTRAL)?.setOnClickListener {
                try {
                    val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                    val t = cm.primaryClip?.getItemAt(0)?.coerceToText(this@MainActivity)?.toString()
                    if (t != null) et.setText(t) else toast("Clipboard is empty")
                } catch (e: Throwable) {
                    toast("Cannot read clipboard")
                }
            }
        }

        override fun onEditDone() {
            enterEdit(false)
        }
    }

    private fun deleteProfileDialog() {
        val names = prefs.profileNames()
        if (names.isEmpty()) return
        showDlg(
            builder().setTitle("Delete profile")
                .setItems(names.toTypedArray()) { _, i ->
                    prefs.deleteNamed(names[i])
                    toast("Deleted '${names[i]}'")
                }
                .setNegativeButton("Cancel", null)
        )
    }

    private val settingsHost = object : SettingsDrawer.Host {
        override fun mode(): Mode = gamepad.mode
        override fun theme(): Int = profile.theme
        override fun editMode(): Boolean = gamepad.editMode
        override fun inputTester(): Boolean = gamepad.inputTester
        override fun autoConnect(): Boolean = prefs.autoConnect
        override fun keepOn(): Boolean = prefs.keepScreenOn
        override fun hsdmSummary(): String = this@MainActivity.hsdmSummary()

        override fun setMode(m: Mode) {
            prefs.mode = m
            gamepad.mode = m
            GamepadEngine.releaseAll()
        }

        override fun setTheme(i: Int) {
            profile.theme = i
            gamepad.invalidate()
            prefs.saveProfile(profile)
        }

        override fun setEditMode(b: Boolean) = enterEdit(b)

        override fun setInputTester(b: Boolean) {
            gamepad.inputTester = b
        }

        override fun setAutoConnect(b: Boolean) {
            prefs.autoConnect = b
        }

        override fun setKeepOn(b: Boolean) {
            prefs.keepScreenOn = b
            applyKeepOn()
        }

        override fun resetHid() {
            val s = BluetoothHidService.instance
            if (s != null) {
                s.resetHid()
                toast("Resetting Bluetooth HID...")
            } else {
                startHidService()
                toast("Starting Bluetooth HID...")
            }
        }

        override fun pickHsdm() = this@MainActivity.pickHsdm()

        override fun hotkey(which: Int) {
            val mask: Int
            val name: String
            when (which) {
                0 -> { mask = Btn.HK_SAVE; name = "SAVE STATE (button bit 12)" }
                1 -> { mask = Btn.HK_LOAD; name = "LOAD STATE (button bit 15)" }
                else -> { mask = Btn.HK_FF; name = "FAST FORWARD (button bit 5)" }
            }
            GamepadEngine.pulse(mask)
            haptics.tick()
            toast("Sent $name")
        }
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/NeonTheme.kt'] = r'''package com.neonpad.gamepad

object Neon {
    const val CYAN = 0xFF00F0FF.toInt()
    const val MAGENTA = 0xFFFF2BD6.toInt()
    const val RED = 0xFFFF2A2A.toInt()
    const val YELLOW = 0xFFFFE600.toInt()
    const val GREEN = 0xFF22FF55.toInt()
    const val BLUE = 0xFF2D6BFF.toInt()
    const val GOLD = 0xFFFFA800.toInt()
    const val WHITE = 0xFFFFFFFF.toInt()
    const val SOFT_WHITE = 0xFFDDEEFF.toInt()

    /** The 8 per-key swatches (index stored in the layout). */
    val SWATCHES = intArrayOf(CYAN, MAGENTA, RED, YELLOW, GREEN, BLUE, GOLD, WHITE)
    val SWATCH_NAMES = arrayOf("Cyan", "Magenta", "Red", "Yellow", "Green", "Blue", "Gold", "White")

    val THEME_NAMES = arrayOf("Cyber Neon", "Neo Geo Classic", "Emerald Matrix", "Crimson Fire")

    private val NEO_KEYS = intArrayOf(RED, YELLOW, GREEN, BLUE) // A, B, C, D

    /** Accent used for fixed UI (BACK, gear, panels). */
    fun themePrimary(theme: Int): Int = when (theme) {
        1 -> SOFT_WHITE
        2 -> GREEN
        3 -> RED
        else -> CYAN
    }

    /** Preview colour for the theme chips in Settings. */
    fun themePreview(theme: Int): Int = when (theme) {
        1 -> YELLOW
        2 -> GREEN
        3 -> RED
        else -> CYAN
    }

    fun themeColor(theme: Int, def: ControlDef): Int = when (theme) {
        1 -> when (def.role) {
            Role.FACE -> if (def.faceIdx in 0..3) NEO_KEYS[def.faceIdx] else SOFT_WHITE
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        2 -> when (def.role) {
            Role.DIR, Role.SHOULDER, Role.MACRO -> GREEN
            else -> WHITE
        }
        3 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> RED
            else -> GOLD
        }
        else -> when (def.role) {
            Role.FACE -> MAGENTA
            Role.MACRO -> YELLOW
            else -> CYAN
        }
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/Prefs.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import org.json.JSONObject

class Prefs(ctx: Context) {
    private val app = ctx.applicationContext
    private val sp = app.getSharedPreferences("neonpad", Context.MODE_PRIVATE)
    private val named = app.getSharedPreferences("neonpad_profiles", Context.MODE_PRIVATE)

    var mode: Mode
        get() = if (sp.getString("mode", "STANDARD") == "KOF") Mode.KOF else Mode.STANDARD
        set(v) { sp.edit().putString("mode", v.name).apply() }

    var autoConnect: Boolean
        get() = sp.getBoolean("auto_connect", true)
        set(v) { sp.edit().putBoolean("auto_connect", v).apply() }

    var keepScreenOn: Boolean
        get() = sp.getBoolean("keep_on", true)
        set(v) { sp.edit().putBoolean("keep_on", v).apply() }

    var facingLeft: Boolean
        get() = sp.getBoolean("facing_left", false)
        set(v) { sp.edit().putBoolean("facing_left", v).apply() }

    var hsdmKey: String
        get() = sp.getString("hsdm_key", MacroLibrary.DEFAULT_KEY) ?: MacroLibrary.DEFAULT_KEY
        set(v) { sp.edit().putString("hsdm_key", v).apply() }

    var customMacro: String
        get() = sp.getString("custom_macro", MacroLibrary.CUSTOM_EXAMPLE) ?: MacroLibrary.CUSTOM_EXAMPLE
        set(v) { sp.edit().putString("custom_macro", v).apply() }

    var lastHost: String?
        get() = sp.getString("last_host", null)
        set(v) { sp.edit().putString("last_host", v).apply() }

    var origBtName: String?
        get() = sp.getString("orig_bt_name", null)
        set(v) { sp.edit().putString("orig_bt_name", v).apply() }

    // ---- current profile -------------------------------------------------
    fun loadProfile(): Profile {
        val s = sp.getString("profile", null) ?: return Profile()
        return try {
            Profile.fromJson(JSONObject(s))
        } catch (e: Exception) {
            Profile()
        }
    }

    fun saveProfile(p: Profile) {
        sp.edit().putString("profile", p.toJson().toString()).apply()
    }

    // ---- named local profiles --------------------------------------------
    fun profileNames(): List<String> = named.all.keys.sorted()

    fun saveNamed(name: String, p: Profile) {
        named.edit().putString(name, p.toJson().toString()).apply()
    }

    fun loadNamed(name: String): Profile? {
        val s = named.getString(name, null) ?: return null
        return try {
            Profile.fromJson(JSONObject(s))
        } catch (e: Exception) {
            null
        }
    }

    fun deleteNamed(name: String) {
        named.edit().remove(name).apply()
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/SettingsDrawer.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.view.Gravity
import android.view.View
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** Right-side settings drawer opened by the gear icon. */
class SettingsDrawer(private val ctx: Context, private val host: Host) : FrameLayout(ctx) {

    interface Host {
        fun mode(): Mode
        fun theme(): Int
        fun editMode(): Boolean
        fun inputTester(): Boolean
        fun autoConnect(): Boolean
        fun keepOn(): Boolean
        fun hsdmSummary(): String
        fun setMode(m: Mode)
        fun setTheme(i: Int)
        fun setEditMode(b: Boolean)
        fun setInputTester(b: Boolean)
        fun setAutoConnect(b: Boolean)
        fun setKeepOn(b: Boolean)
        fun resetHid()
        fun pickHsdm()
        fun hotkey(which: Int)
    }

    private val accent = Neon.CYAN
    private val magenta = Neon.MAGENTA
    private val scroll = ScrollView(ctx)
    private val col = LinearLayout(ctx)

    private val modeStd: TextView
    private val modeKof: TextView
    private val themeChips = ArrayList<TextView>()
    private val editRow: SwitchRow
    private val testerRow: SwitchRow
    private val autoRow: SwitchRow
    private val keepRow: SwitchRow
    private val hsdmBtn: TextView
    private val statusLabel: TextView

    init {
        setBackgroundColor(0x99000000.toInt())
        isClickable = true
        setOnClickListener { hide() }

        scroll.background = Ui.box(ctx, Color.BLACK, accent, 0f, 1f)
        scroll.isClickable = true
        addView(scroll, FrameLayout.LayoutParams(Ui.dp(ctx, 340f), Ui.MATCH, Gravity.END))

        col.orientation = LinearLayout.VERTICAL
        col.setPadding(Ui.dp(ctx, 16f), Ui.dp(ctx, 12f), Ui.dp(ctx, 16f), Ui.dp(ctx, 16f))
        scroll.addView(col, FrameLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        // title
        val head = LinearLayout(ctx)
        head.orientation = LinearLayout.HORIZONTAL
        head.gravity = Gravity.CENTER_VERTICAL
        head.addView(Ui.label(ctx, "SETTINGS", 16f, accent, true), LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        head.addView(Ui.button(ctx, "CLOSE", Neon.MAGENTA) { hide() }, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        col.addView(head)

        statusLabel = Ui.label(ctx, "", 11f, Ui.GRAY)
        statusLabel.setPadding(0, Ui.dp(ctx, 6f), 0, 0)
        col.addView(statusLabel)

        // mode switcher
        col.addView(Ui.section(ctx, "MODE", magenta))
        val modeRow = LinearLayout(ctx)
        modeRow.orientation = LinearLayout.HORIZONTAL
        modeStd = Ui.button(ctx, "Standard Mode", accent) { host.setMode(Mode.STANDARD); refresh() }
        modeKof = Ui.button(ctx, "KOF 2002 Mode", accent) { host.setMode(Mode.KOF); refresh() }
        val lpA = LinearLayout.LayoutParams(0, Ui.WRAP, 1f)
        lpA.rightMargin = Ui.dp(ctx, 4f)
        val lpB = LinearLayout.LayoutParams(0, Ui.WRAP, 1f)
        lpB.leftMargin = Ui.dp(ctx, 4f)
        modeRow.addView(modeStd, lpA)
        modeRow.addView(modeKof, lpB)
        col.addView(modeRow)

        // theme selector
        col.addView(Ui.section(ctx, "NEON COLOR THEME", magenta))
        for (r in 0 until 2) {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            for (k in 0 until 2) {
                val idx = r * 2 + k
                val chip = Ui.button(ctx, Neon.THEME_NAMES[idx], Neon.themePreview(idx)) {
                    host.setTheme(idx)
                    refresh()
                }
                chip.textSize = 11f
                val lp = LinearLayout.LayoutParams(0, Ui.WRAP, 1f)
                lp.setMargins(Ui.dp(ctx, 2f), Ui.dp(ctx, 3f), Ui.dp(ctx, 2f), Ui.dp(ctx, 3f))
                row.addView(chip, lp)
                themeChips.add(chip)
            }
            col.addView(row)
        }

        // toggles
        col.addView(Ui.section(ctx, "TOOLS", magenta))
        editRow = SwitchRow(ctx, "Edit Layout", accent) { host.setEditMode(it) }
        testerRow = SwitchRow(ctx, "Input Tester", accent) { host.setInputTester(it) }
        autoRow = SwitchRow(ctx, "Auto-Connect on Startup", accent) { host.setAutoConnect(it) }
        keepRow = SwitchRow(ctx, "Keep Screen On", accent) { host.setKeepOn(it) }
        col.addView(editRow.view)
        col.addView(testerRow.view)
        col.addView(autoRow.view)
        col.addView(keepRow.view)

        val reset = Ui.button(ctx, "Reset Bluetooth HID", Neon.RED) { host.resetHid() }
        val rlp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        rlp.topMargin = Ui.dp(ctx, 8f)
        col.addView(reset, rlp)

        // HSDM
        col.addView(Ui.section(ctx, "KOF 2002 HSDM PRESET", magenta))
        hsdmBtn = Ui.button(ctx, "", Neon.GOLD) { host.pickHsdm() }
        col.addView(hsdmBtn, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))
        col.addView(Ui.label(ctx, "Tip: long-press the HSDM button in KOF mode to open this list.", 10.5f, Ui.GRAY)
            .also { it.setPadding(0, Ui.dp(ctx, 4f), 0, 0) })

        // hotkeys
        col.addView(Ui.section(ctx, "EMULATOR HOTKEYS", magenta))
        val hk = LinearLayout(ctx)
        hk.orientation = LinearLayout.HORIZONTAL
        val names = arrayOf("SAVE STATE", "LOAD STATE", "FAST FWD")
        for (i in names.indices) {
            val b = Ui.button(ctx, names[i], Neon.GREEN) { host.hotkey(i) }
            b.textSize = 10.5f
            b.setPadding(Ui.dp(ctx, 4f), Ui.dp(ctx, 10f), Ui.dp(ctx, 4f), Ui.dp(ctx, 10f))
            val lp = LinearLayout.LayoutParams(0, Ui.WRAP, 1f)
            lp.setMargins(Ui.dp(ctx, 2f), 0, Ui.dp(ctx, 2f), 0)
            hk.addView(b, lp)
        }
        col.addView(hk)
        col.addView(Ui.label(
            ctx,
            "Bound to HID buttons: SAVE = bit 12 (Mode), LOAD = bit 15, FAST FWD = bit 5 (Z). Map them in your emulator's hotkey menu.",
            10.5f, Ui.GRAY
        ).also { it.setPadding(0, Ui.dp(ctx, 4f), 0, 0) })

        col.addView(Ui.label(ctx, "NeonPad 1.0  -  Bluetooth device name: NeonPad", 10.5f, Ui.GRAY)
            .also { it.setPadding(0, Ui.dp(ctx, 16f), 0, 0) })

        visibility = View.GONE
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        setPadding(l, t, r, b)
    }

    /** Re-reads every control from the host. */
    fun refresh() {
        Ui.styleToggle(ctx, modeStd, host.mode() == Mode.STANDARD, accent)
        Ui.styleToggle(ctx, modeKof, host.mode() == Mode.KOF, accent)
        for (i in themeChips.indices) {
            val sel = host.theme() == i
            val c = Neon.themePreview(i)
            Ui.styleToggle(ctx, themeChips[i], sel, c)
        }
        editRow.set(host.editMode())
        testerRow.set(host.inputTester())
        autoRow.set(host.autoConnect())
        keepRow.set(host.keepOn())
        hsdmBtn.text = host.hsdmSummary()
        statusLabel.text = "Bluetooth: " + HidStatus.message
    }

    fun show() {
        refresh()
        visibility = View.VISIBLE
    }

    fun hide() {
        visibility = View.GONE
    }
}
'''
FILES['app/src/main/java/com/neonpad/gamepad/Ui.kt'] = r'''package com.neonpad.gamepad

import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.ViewGroup
import android.widget.LinearLayout
import android.widget.SeekBar
import android.widget.Switch
import android.widget.TextView

object Ui {
    const val MATCH = ViewGroup.LayoutParams.MATCH_PARENT
    const val WRAP = ViewGroup.LayoutParams.WRAP_CONTENT
    const val GRAY = 0xFFB8B8B8.toInt()

    fun dp(c: Context, v: Float): Int = (v * c.resources.displayMetrics.density + 0.5f).toInt()

    fun box(c: Context, fill: Int, stroke: Int, radiusDp: Float, strokeDp: Float = 1f): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(fill)
        g.setStroke(dp(c, strokeDp), stroke)
        g.cornerRadius = dp(c, radiusDp).toFloat()
        return g
    }

    fun label(c: Context, text: String, sp: Float, color: Int, bold: Boolean = false): TextView {
        val t = TextView(c)
        t.text = text
        t.textSize = sp
        t.setTextColor(color)
        if (bold) t.setTypeface(t.typeface, Typeface.BOLD)
        return t
    }

    fun button(c: Context, text: String, color: Int, onClick: () -> Unit): TextView {
        val t = label(c, text, 12f, color, true)
        t.gravity = Gravity.CENTER
        t.background = box(c, Color.BLACK, color, 10f, 1.5f)
        t.setPadding(dp(c, 12f), dp(c, 9f), dp(c, 12f), dp(c, 9f))
        t.isClickable = true
        t.setOnClickListener { onClick() }
        return t
    }

    /** Filled (selected) or outlined toggle style for chips / segmented buttons. */
    fun styleToggle(c: Context, t: TextView, on: Boolean, color: Int) {
        t.setTextColor(if (on) Color.BLACK else color)
        t.background = box(c, if (on) color else Color.BLACK, color, 10f, 1.5f)
    }

    fun space(c: Context, heightDp: Float): android.view.View {
        val v = android.view.View(c)
        v.layoutParams = LinearLayout.LayoutParams(MATCH, dp(c, heightDp))
        return v
    }

    fun section(c: Context, text: String, color: Int): TextView {
        val t = label(c, text, 11f, color, true)
        t.setPadding(0, dp(c, 14f), 0, dp(c, 4f))
        return t
    }
}

class SwitchRow(c: Context, text: String, color: Int, private val onChange: (Boolean) -> Unit) {
    val view = LinearLayout(c)
    private val sw = Switch(c)
    private var quiet = false

    init {
        view.orientation = LinearLayout.HORIZONTAL
        view.gravity = Gravity.CENTER_VERTICAL
        view.setPadding(0, Ui.dp(c, 4f), 0, Ui.dp(c, 4f))
        val t = Ui.label(c, text, 13f, Color.WHITE)
        view.addView(t, LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        val states = arrayOf(intArrayOf(android.R.attr.state_checked), intArrayOf())
        sw.thumbTintList = ColorStateList(states, intArrayOf(color, 0xFF888888.toInt()))
        sw.trackTintList = ColorStateList(states, intArrayOf((color and 0x00FFFFFF) or 0x66000000, 0x55888888))
        sw.setOnCheckedChangeListener { _, checked -> if (!quiet) onChange(checked) }
        view.addView(sw, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
    }

    fun set(checked: Boolean) {
        quiet = true
        sw.isChecked = checked
        quiet = false
    }
}

class Slider(
    c: Context,
    title: String,
    private val min: Float,
    private val max: Float,
    color: Int,
    private val fmt: (Float) -> String,
    private val onChange: (Float) -> Unit,
    private val onStop: () -> Unit
) {
    val view = LinearLayout(c)
    private val valueLabel = Ui.label(c, "", 12f, Color.WHITE)
    private val bar = SeekBar(c)

    init {
        view.orientation = LinearLayout.VERTICAL
        view.setPadding(0, Ui.dp(c, 4f), 0, Ui.dp(c, 2f))
        val row = LinearLayout(c)
        row.orientation = LinearLayout.HORIZONTAL
        row.addView(Ui.label(c, title, 12f, Ui.GRAY), LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        row.addView(valueLabel, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        view.addView(row, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))
        bar.max = 1000
        bar.progressTintList = ColorStateList.valueOf(color)
        bar.thumbTintList = ColorStateList.valueOf(color)
        bar.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
            override fun onProgressChanged(sb: SeekBar?, p: Int, fromUser: Boolean) {
                val v = min + (max - min) * p / 1000f
                valueLabel.text = fmt(v)
                if (fromUser) onChange(v)
            }

            override fun onStartTrackingTouch(sb: SeekBar?) {}

            override fun onStopTrackingTouch(sb: SeekBar?) {
                onStop()
            }
        })
        view.addView(bar, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))
    }

    fun set(v: Float) {
        bar.progress = (((v - min) / (max - min)).coerceIn(0f, 1f) * 1000f).toInt()
        valueLabel.text = fmt(v)
    }
}
'''
FILES['app/src/main/res/drawable/dialog_bg.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FF000000" />
    <stroke android:width="1dp" android:color="#FF00F0FF" />
    <corners android:radius="14dp" />
</shape>
'''
FILES['app/src/main/res/drawable/ic_launcher_foreground.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#00000000"
        android:strokeColor="#00F0FF"
        android:strokeWidth="4"
        android:pathData="M54,54m-26,0a26,26 0,1 1,52 0a26,26 0,1 1,-52 0" />
    <path
        android:fillColor="#FF2BD6"
        android:pathData="M54,54m-9,0a9,9 0,1 1,18 0a9,9 0,1 1,-18 0" />
    <path
        android:fillColor="#00F0FF"
        android:pathData="M50,36h8v8h-8z M50,64h8v8h-8z M36,50h8v8h-8z M64,50h8v8h-8z" />
</vector>
'''
FILES['app/src/main/res/drawable/ic_notification.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FFFFFFFF"
        android:pathData="M6,8h12a4,4 0,0 1,4 4v2a4,4 0,0 1,-4 4h-2l-2,-2h-4l-2,2h-2a4,4 0,0 1,-4 -4v-2a4,4 0,0 1,4 -4z" />
</vector>
'''
FILES['app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
'''
FILES['app/src/main/res/values/colors.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="black">#FF000000</color>
    <color name="ic_launcher_background">#FF000000</color>
</resources>
'''
FILES['app/src/main/res/values/strings.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">NeonPad</string>
</resources>
'''
FILES['app/src/main/res/values/themes.xml'] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.NeonPad" parent="@android:style/Theme.Material.NoActionBar">
        <item name="android:windowBackground">@color/black</item>
        <item name="android:colorBackground">@color/black</item>
        <item name="android:statusBarColor">@android:color/transparent</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowLayoutInDisplayCutoutMode">shortEdges</item>
        <item name="android:windowKeepScreenOn">true</item>
    </style>

    <style name="NeonDialog" parent="@android:style/Theme.Material.Dialog.Alert">
        <item name="android:colorAccent">#00F0FF</item>
        <item name="android:windowBackground">@drawable/dialog_bg</item>
        <item name="android:textColorPrimary">#FFFFFFFF</item>
        <item name="android:textColorSecondary">#B3FFFFFF</item>
    </style>
</resources>
'''
FILES['build.gradle.kts'] = r'''plugins {
    id("com.android.application") version "8.7.3" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
}
'''
FILES['gradle.properties'] = r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
'''
FILES['settings.gradle.kts'] = r'''pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "NeonPad"
include(":app")
'''


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "NeonPad"
    for rel, content in FILES.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("created", path)
    print("\nDone: %d files written to ./%s" % (len(FILES), root))
    print("Next: push the folder to GitHub (the build.yml workflow builds NeonPad.apk).")


if __name__ == "__main__":
    main()
