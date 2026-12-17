#!/usr/bin/env python3
import os

JAVA = "app/src/main/java/com/neonpad/gamepad"
RES  = "app/src/main/res"

# ---------- Cleanup ----------
if os.path.isdir(JAVA):
    for f in os.listdir(JAVA):
        if f.endswith(".kt"):
            os.remove(os.path.join(JAVA, f))
for root, _, files in os.walk(RES):
    for f in files:
        if f.startswith("ic_launcher"):
            os.remove(os.path.join(root, f))

for d in ["drawable", "mipmap-anydpi-v26", "values"]:
    os.makedirs(os.path.join(RES, d), exist_ok=True)
os.makedirs(JAVA, exist_ok=True)

# ---------- strings.xml ----------
with open(os.path.join(RES, "values", "strings.xml"), "w") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">TV GAMEPAD</string>
</resources>
''')

# ---------- ic_launcher_background.xml ----------
with open(os.path.join(RES, "drawable", "ic_launcher_background.xml"), "w") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="radial"
                android:centerX="54" android:centerY="54"
                android:gradientRadius="68">
                <item android:offset="0" android:color="#FF0B0E17"/>
                <item android:offset="1" android:color="#FF030408"/>
            </gradient>
        </aapt:attr>
    </path>
</vector>
''')

# ---------- ic_launcher_foreground.xml ----------
with open(os.path.join(RES, "drawable", "ic_launcher_foreground.xml"), "w") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <!-- TV screen silhouette -->
    <path android:pathData="M30,26 L78,26 Q84,26 84,32 L84,56 Q84,62 78,62 L30,62 Q24,62 24,56 L24,32 Q24,26 30,26 Z"
        android:fillColor="#00000000"
        android:strokeColor="#FF00E5FF"
        android:strokeWidth="2.4"/>
    <path android:pathData="M40,62 L38,68 L70,68 L68,62 Z"
        android:fillColor="#FF00E5FF"/>
    <!-- Bluetooth rune inside TV -->
    <path android:pathData="M54,30 L54,54 M54,30 L62,38 L54,42 L54,46 L62,50 L54,54"
        android:fillColor="#00000000"
        android:strokeColor="#FFFF2ED6"
        android:strokeWidth="2.2"
        android:strokeLineJoin="round"
        android:strokeLineCap="round"/>
    <!-- Gamepad silhouette front -->
    <path android:pathData="M34,66 Q30,66 28,72 Q24,82 26,88 Q28,92 34,88 L40,82 L68,82 L74,88 Q80,92 82,88 Q84,82 80,72 Q78,66 74,66 Z"
        android:fillColor="#FF141A2E"
        android:strokeColor="#FFFF2ED6"
        android:strokeWidth="2.2"/>
    <!-- D-pad -->
    <path android:pathData="M41,73 L45,73 L45,70 L47,70 L47,73 L51,73 L51,75 L47,75 L47,78 L45,78 L45,75 L41,75 Z"
        android:fillColor="#FF00E5FF"/>
    <!-- Action buttons -->
    <path android:pathData="M64,71 m-1.6,0 a1.6,1.6 0 1,0 3.2,0 a1.6,1.6 0 1,0 -3.2,0"
        android:fillColor="#FFFF2ED6"/>
    <path android:pathData="M67,74 m-1.6,0 a1.6,1.6 0 1,0 3.2,0 a1.6,1.6 0 1,0 -3.2,0"
        android:fillColor="#FF00E5FF"/>
    <path android:pathData="M64,77 m-1.6,0 a1.6,1.6 0 1,0 3.2,0 a1.6,1.6 0 1,0 -3.2,0"
        android:fillColor="#FFFF2ED6"/>
    <path android:pathData="M61,74 m-1.6,0 a1.6,1.6 0 1,0 3.2,0 a1.6,1.6 0 1,0 -3.2,0"
        android:fillColor="#FF00E5FF"/>
</vector>
''')

# ---------- mipmap-anydpi-v26 adaptive icons ----------
adaptive = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
'''
with open(os.path.join(RES, "mipmap-anydpi-v26", "ic_launcher.xml"), "w") as f:
    f.write(adaptive)
with open(os.path.join(RES, "mipmap-anydpi-v26", "ic_launcher_round.xml"), "w") as f:
    f.write(adaptive)

# ---------- BluetoothHidService.kt ----------
with open(os.path.join(JAVA, "BluetoothHidService.kt"), "w") as f:
    f.write(r'''package com.neonpad.gamepad

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.bluetooth.*
import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.IBinder
import android.util.Log

class BluetoothHidService : Service() {

    companion object {
        const val DEVICE_NAME = "TV GAMEPAD"
        var instance: BluetoothHidService? = null
        @Volatile var isConnected: Boolean = false
    }

    private var adapter: BluetoothAdapter? = null
    private var hidDevice: BluetoothHidDevice? = null
    private var connectedDevice: BluetoothDevice? = null

    private val reportDesc = byteArrayOf(
        0x05, 0x01, 0x09, 0x05, 0xA1, 0x01,
        0x05, 0x09, 0x19, 0x01, 0x29, 0x10,
        0x15, 0x00, 0x25, 0x01, 0x75, 0x01, 0x95, 0x10, 0x81, 0x02,
        0x05, 0x01, 0x09, 0x39, 0x15, 0x00, 0x25, 0x07,
        0x35, 0x00, 0x46, 0x3B, 0x01, 0x65, 0x14, 0x75, 0x08, 0x95, 0x01, 0x81, 0x42,
        0x09, 0x30, 0x09, 0x31, 0x15, 0x81, 0x25, 0x7F,
        0x75, 0x08, 0x95, 0x02, 0x81, 0x02,
        0xC0
    )

    private val callback = object : BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice: BluetoothDevice?, registered: Boolean) {
            Log.d("TVGAMEPAD", "app status registered=$registered")
        }
        override fun onConnectionStateChanged(device: BluetoothDevice?, state: Int) {
            connectedDevice = if (state == BluetoothProfile.STATE_CONNECTED) device else null
            isConnected = connectedDevice != null
            Log.d("TVGAMEPAD", "conn state=$state connected=$isConnected")
        }
    }

    private val serviceListener = object : BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile: Int, proxy: BluetoothProfile) {
            if (profile != BluetoothProfile.HID_DEVICE) return
            hidDevice = proxy as? BluetoothHidDevice ?: return
            try {
                val sdp = BluetoothHidDevice.SdpSettings(
                    DEVICE_NAME,
                    "NeonPad Bluetooth Gamepad",
                    "NeonPad",
                    BluetoothHidDevice.SUBCLASS2_GAMEPAD
                )
                val exec = if (Build.VERSION.SDK_INT >= 28) mainExecutor else null
                if (exec != null) {
                    hidDevice?.registerApp(sdp, null, exec, callback)
                }
            } catch (e: Exception) {
                Log.e("TVGAMEPAD", "registerApp failed", e)
            }
        }
        override fun onServiceDisconnected(profile: Int) {
            hidDevice = null
        }
    }

    override fun onCreate() {
        super.onCreate()
        instance = this
        isConnected = false
        val bm = getSystemService(Context.BLUETOOTH_SERVICE) as BluetoothManager
        adapter = bm.adapter
        try {
            adapter?.getProfileProxy(this, serviceListener, BluetoothProfile.HID_DEVICE)
        } catch (e: Exception) {
            Log.e("TVGAMEPAD", "getProfileProxy failed", e)
        }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        try {
            val notif = buildNotification()
            if (Build.VERSION.SDK_INT >= 29) {
                startForeground(1, notif, android.content.pm.ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE)
            } else {
                startForeground(1, notif)
            }
        } catch (e: Exception) {
            try { startForeground(1, buildNotification()) } catch (_: Exception) {}
        }
        return START_STICKY
    }

    fun sendReport(data: ByteArray) {
        val dev = connectedDevice ?: return
        try {
            hidDevice?.sendReport(dev, 0, data)
        } catch (e: Exception) {
            Log.e("TVGAMEPAD", "sendReport failed", e)
        }
    }

    private fun buildNotification(): Notification {
        val chId = "tv_gamepad_hid"
        if (Build.VERSION.SDK_INT >= 26) {
            val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (nm.getNotificationChannel(chId) == null) {
                nm.createNotificationChannel(
                    NotificationChannel(chId, "HID", NotificationManager.IMPORTANCE_LOW)
                )
            }
        }
        val pi = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )
        val builder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, chId)
        else @Suppress("DEPRECATION") Notification.Builder(this)
        return builder
            .setContentTitle("TV GAMEPAD")
            .setContentText("HID Registered")
            .setSmallIcon(android.R.drawable.ic_menu_manage)
            .setOngoing(true)
            .setContentIntent(pi)
            .build()
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        super.onDestroy()
        instance = null
        isConnected = false
        try {
            connectedDevice?.let { hidDevice?.disconnect(it) }
        } catch (_: Exception) {}
        try { hidDevice?.unregisterApp() } catch (_: Exception) {}
        try {
            if (adapter != null && hidDevice != null) {
                adapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE, hidDevice)
            }
        } catch (_: Exception) {}
    }
}
''')

# ---------- MainActivity.kt ----------
with open(os.path.join(JAVA, "MainActivity.kt"), "w") as f:
    f.write(r'''package com.neonpad.gamepad

import android.Manifest
import android.app.Activity
import android.bluetooth.BluetoothManager
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.graphics.*
import android.os.Build
import android.os.Bundle
import android.os.VibrationEffect
import android.os.Vibrator
import android.view.MotionEvent
import android.view.View
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin
import kotlin.math.sqrt

class MainActivity : Activity() {
    lateinit var prefs: SharedPreferences
    lateinit var gp: GamepadView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        prefs = getSharedPreferences("tv_gamepad_prefs_v2", MODE_PRIVATE)
        gp = GamepadView(this)
        setContentView(gp)
        requestBtPerms()
        try { startService(Intent(this, BluetoothHidService::class.java)) } catch (_: Exception) {}
    }

    private fun requestBtPerms() {
        if (Build.VERSION.SDK_INT >= 31) {
            val perms = arrayOf(
                Manifest.permission.BLUETOOTH_CONNECT,
                Manifest.permission.BLUETOOTH_SCAN,
                Manifest.permission.BLUETOOTH_ADVERTISE
            )
            val need = perms.filter {
                checkSelfPermission(it) != PackageManager.PERMISSION_GRANTED
            }
            if (need.isNotEmpty()) requestPermissions(need.toTypedArray(), 42)
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        if (isFinishing) {
            try {
                stopService(Intent(this, BluetoothHidService::class.java))
            } catch (_: Exception) {}
        }
    }
}

data class MacroStep(val dir: String, val buttons: String)

class GamepadView(val act: MainActivity) : View(act) {

    val prefs = act.prefs
    val density = resources.displayMetrics.density
    fun dp(v: Float) = v * density
    fun dp(v: Int) = v * density

    // Theme
    var themeIdx = prefs.getInt("theme", 0)
    val themeNames = arrayOf("Cyber Grid", "Carbon Kevlar", "Synthwave", "Arcade Steel", "AMOLED")
    val themeAccents = arrayOf(
        Color.parseColor("#00E5FF"),
        Color.parseColor("#FF8C42"),
        Color.parseColor("#FF2ED6"),
        Color.parseColor("#7CFFB2"),
        Color.parseColor("#FFFFFF")
    )
    val themeBg1 = arrayOf(
        Color.parseColor("#0B0E17"), Color.parseColor("#15161A"), Color.parseColor("#1A0630"),
        Color.parseColor("#1A1F26"), Color.parseColor("#000000")
    )
    val themeBg2 = arrayOf(
        Color.parseColor("#030408"), Color.parseColor("#0A0B0E"), Color.parseColor("#0A0216"),
        Color.parseColor("#0A0D12"), Color.parseColor("#050505")
    )
    val accent get() = themeAccents[themeIdx]
    val accent2 get() = if (themeIdx == 2) Color.parseColor("#00E5FF") else Color.parseColor("#FF2ED6")

    // Settings / modes
    var mode = prefs.getString("mode", "arcade") ?: "arcade"
    var leftType = prefs.getString("leftType", "joystick") ?: "joystick"
    var facingRight = prefs.getBoolean("facingRight", true)
    var vibrationMs = prefs.getInt("vib", 15)
    var editMode = false
    var settingsOpen = false

    // Player / macros
    val CHARS = listOf(
        "K-99", "IOR", "KYO", "RUG", "TER", "MAI", "ATH", "KIM", "BEN", "DAI",
        "RYO", "ROB", "YUR", "LEO", "RAL", "CLK", "CHR", "SHR", "YSH", "VAN",
        "RAM", "ANG", "KUL", "WHP", "MAX", "GEE", "KRA", "MRB", "RYU", "KEN", "AKU"
    )
    var playerIdx = prefs.getInt("player", 0)
    var customDM = prefs.getString("cDM", "") ?: ""
    var customSDM = prefs.getString("cSDM", "") ?: ""
    var customHSDM = prefs.getString("cHSDM", "") ?: ""

    // Button states
    var pressedButtons = mutableSetOf<String>()
    var btnMask = 0
    var hat = 8
    var stickX = 0
    var stickY = 0

    // Stick
    var stickCx = 0f
    var stickCy = 0f
    var stickR = 0f
    var stickKnobX = 0f
    var stickKnobY = 0f
    var stickPtr = -1

    // Pulses
    var pulsePhase = 0f
    var gearRot = 0f
    var gearPulse = 0f

    // Macro
    var macroRunning = false
    var macroSteps: List<MacroStep>? = null
    var macroIdx = 0
    var macroStepStart = 0L
    val handler = android.os.Handler(android.os.Looper.getMainLooper())
    val macroTick = object : Runnable {
        override fun run() {
            if (!macroRunning) return
            val steps = macroSteps ?: return
            if (macroIdx >= steps.size) {
                macroRunning = false
                macroSteps = null
                pressedButtons.clear()
                btnMask = 0
                hat = 8
                stickX = 0; stickY = 0
                sendReport()
                return
            }
            val s = steps[macroIdx]
            val dir = flipDir(s.dir)
            hat = dirToHat(dir)
            if (s.buttons.isNotEmpty()) {
                var m = 0
                for (c in s.buttons) {
                    val bit = charToBit(c)
                    if (bit >= 0) m = m or (1 shl bit)
                }
                btnMask = m
            } else {
                btnMask = 0
            }
            // Compute analog from dir for stick feel
            when (dir) {
                "U" -> { stickX = 0; stickY = -127 }
                "UR" -> { stickX = 90; stickY = -90 }
                "R" -> { stickX = 127; stickY = 0 }
                "DR" -> { stickX = 90; stickY = 90 }
                "D" -> { stickX = 0; stickY = 127 }
                "DL" -> { stickX = -90; stickY = 90 }
                "L" -> { stickX = -127; stickY = 0 }
                "UL" -> { stickX = -90; stickY = -90 }
                else -> { stickX = 0; stickY = 0 }
            }
            sendReport()
            macroIdx++
            handler.postDelayed(this, 60L)
        }
    }

    private fun charToBit(c: Char): Int = when (c) {
        'A' -> 0; 'B' -> 1; 'C' -> 2; 'D' -> 3
        'X' -> 4; 'Y' -> 5
        else -> -1
    }

    private fun flipDir(d: String): String {
        if (facingRight) return d
        return when (d) {
            "R" -> "L"; "L" -> "R"
            "DR" -> "DL"; "DL" -> "DR"
            "UR" -> "UL"; "UL" -> "UR"
            else -> d
        }
    }

    private fun dirToHat(d: String): Int = when (d) {
        "U" -> 0; "UR" -> 1; "R" -> 2; "DR" -> 3
        "D" -> 4; "DL" -> 5; "L" -> 6; "UL" -> 7
        else -> 8
    }

    fun sendReport() {
        val svc = BluetoothHidService.instance ?: return
        val lo = (btnMask and 0xFF).toByte()
        val hi = ((btnMask shr 8) and 0xFF).toByte()
        val hb = hat.toByte()
        val xb = stickX.coerceIn(-127, 127).toByte()
        val yb = stickY.coerceIn(-127, 127).toByte()
        svc.sendReport(byteArrayOf(lo, hi, hb, xb, yb))
    }

    fun setBtn(name: String, pressed: Boolean) {
        if (macroRunning && !editMode) {
            if (pressed) return  // lock out buttons while macro runs
        }
        if (pressed) {
            if (name in pressedButtons) return
            pressedButtons.add(name)
            vibrate()
        } else {
            pressedButtons.remove(name)
        }
        recomputeMask()
        sendReport()
    }

    fun recomputeMask() {
        var m = 0
        for (b in pressedButtons) {
            val bit = when (b) {
                "A" -> 0; "B" -> 1; "C" -> 2; "D" -> 3
                "X" -> 4; "Y" -> 5
                "L1" -> 6; "R1" -> 7; "L2" -> 8; "R2" -> 9
                "SELECT" -> 10; "START" -> 11; "BACK" -> 12
                "AB" -> { m = m or (1 shl 0) or (1 shl 1); continue }
                "BC" -> { m = m or (1 shl 1) or (1 shl 2); continue }
                "CD" -> { m = m or (1 shl 2) or (1 shl 3); continue }
                else -> continue
            }
            m = m or (1 shl bit)
        }
        btnMask = m
    }

    fun vibrate() {
        if (vibrationMs <= 0) return
        try {
            val v = act.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
            if (Build.VERSION.SDK_INT >= 26) {
                v.vibrate(VibrationEffect.createOneShot(vibrationMs.toLong(), VibrationEffect.DEFAULT_AMPLITUDE))
            } else @Suppress("DEPRECATION") v.vibrate(vibrationMs.toLong())
        } catch (_: Exception) {}
    }

    fun runMacro(kind: String) {
        if (macroRunning) return
        val seqStr = when (kind) {
            "DM" -> customDM.ifEmpty { defaultMacro("DM") }
            "SDM" -> customSDM.ifEmpty { defaultMacro("SDM") }
            "HSDM" -> customHSDM.ifEmpty { defaultMacro("HSDM") }
            else -> return
        }
        macroSteps = parseMacro(seqStr)
        macroIdx = 0
        macroRunning = true
        pressedButtons.clear()
        vibrate()
        handler.post(macroTick)
    }

    fun defaultMacro(kind: String): String = when (kind) {
        "DM" -> "D,DR,R,+A"
        "SDM" -> "D,DR,R,D,DR,R,+A"
        "HSDM" -> "D,DR,R,D,DR,R,D,DR,R,+B"
        else -> ""
    }

    fun parseMacro(s: String): List<MacroStep> {
        val steps = mutableListOf<MacroStep>()
        for (tok in s.split(",")) {
            val t = tok.trim()
            if (t.isEmpty()) continue
            if (t.startsWith("+")) {
                val btns = t.substring(1).filter { it in "ABCD" }
                val lastDir = steps.lastOrNull()?.dir ?: "N"
                steps.add(MacroStep(lastDir, btns))
            } else {
                val dir = t.toUpperCase().takeIf { it in listOf("D","DR","R","UR","U","UL","L","DL","N") } ?: "N"
                steps.add(MacroStep(dir, ""))
            }
        }
        return steps
    }

    // -------- Drawing --------
    val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    val paintStroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
    }

    // Touch tracking
    val activePointers = mutableMapOf<Int, String>()  // ptr -> button/ctrl name
    var touchStartX = 0f
    var touchStartY = 0f
    var touchStartPtr = -1
    var editBarPtr = -1
    var editSliderPtr = -1
    var editSizeValue = 1.0f

    // Persisted control positions
    var posSelectX = 0f; var posSelectY = 0f; var posSelectSize = 1f
    var posStartX = 0f; var posStartY = 0f; var posStartSize = 1f
    var posBackX = 0f; var posBackY = 0f; var posBackSize = 1f
    var showSelect = true; var showStart = true; var showBack = true

    // Cached rects
    var btPodRect = RectF()
    var flipPodRect = RectF()
    var settingsPodRect = RectF()

    var stickZone = RectF()
    var dpadRect = RectF()
    var btnRects = mutableMapOf<String, RectF>()
    var superRects = mutableMapOf<String, RectF>()
    var selectRect = RectF()
    var startRect = RectF()
    var backRect = RectF()

    // Settings popup rects
    var popupRect = RectF()
    val popupRects = mutableMapOf<String, RectF>()
    var popupScroll = 0f
    var popupPlayerIdx = -1

    // Edit bar
    var editBarRect = RectF()
    var editSizeRect = RectF()
    var editShowRect = RectF()
    var editDoneRect = RectF()
    var editTarget: String? = null  // which control selected in edit mode

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh)
        layoutControls()
    }

    private fun layoutControls() {
        val w = width.toFloat(); val h = height.toFloat()
        if (w == 0f) return

        // Pods
        val podSize = dp(46)
        val podPad = dp(14)
        btPodRect.set(podPad, podPad, podPad + podSize, podPad + podSize)
        flipPodRect.set(podPad + podSize + dp(8), podPad, podPad + podSize * 2 + dp(8), podPad + podSize)
        settingsPodRect.set(w - podPad - podSize, podPad, w - podPad, podPad + podSize)

        // Load persisted positions
        posSelectX = prefs.getFloat("selX", -1f)
        posSelectY = prefs.getFloat("selY", -1f)
        posSelectSize = prefs.getFloat("selS", 1f)
        posStartX = prefs.getFloat("stX", -1f)
        posStartY = prefs.getFloat("stY", -1f)
        posStartSize = prefs.getFloat("stS", 1f)
        posBackX = prefs.getFloat("bX", -1f)
        posBackY = prefs.getFloat("bY", -1f)
        posBackSize = prefs.getFloat("bS", 1f)
        showSelect = prefs.getBoolean("showSel", true)
        showStart = prefs.getBoolean("showSt", true)
        showBack = prefs.getBoolean("showB", true)

        val baseSys = dp(60)
        if (posSelectX < 0) { posSelectX = w * 0.28f; posSelectY = h * 0.94f }
        if (posStartX < 0)  { posStartX = w * 0.50f; posStartY = h * 0.94f }
        if (posBackX < 0)   { posBackX = w * 0.72f;  posBackY = h * 0.94f }

        // Left stick or dpad zone
        val lzSize = dp(170)
        val lzCx = dp(120)
        val lzCy = h - dp(120) - lzSize / 2
        stickCx = lzCx; stickCy = lzCy
        stickR = lzSize / 2
        stickZone.set(lzCx - stickR, lzCy - stickR, lzCx + stickR, lzCy + stickR)
        dpadRect.set(lzCx - lzSize/2, lzCy - lzSize/2, lzCx + lzSize/2, lzCy + lzSize/2)

        // Right buttons
        btnRects.clear()
        val rCx = w - dp(130)
        val rCy = h - dp(150)

        if (mode == "arcade") {
            // A,B,C,D 2x2 grid
            val bs = dp(62)
            val gap = dp(8)
            btnRects["A"] = RectF(rCx - bs - gap/2, rCy - bs - gap/2, rCx - gap/2, rCy - gap/2)
            btnRects["B"] = RectF(rCx + gap/2, rCy - bs - gap/2, rCx + bs + gap/2, rCy - gap/2)
            btnRects["C"] = RectF(rCx - bs - gap/2, rCy + gap/2, rCx - gap/2, rCy + bs + gap/2)
            btnRects["D"] = RectF(rCx + gap/2, rCy + gap/2, rCx + bs + gap/2, rCy + bs + gap/2)

            // AB, BC, CD above
            val abY = btnRects["A"]!!.top - dp(50)
            val abW = dp(56)
            btnRects["AB"] = RectF(btnRects["A"]!!.left, abY, btnRects["A"]!!.left + abW, abY + dp(38))
            btnRects["BC"] = RectF(btnRects["B"]!!.left, abY, btnRects["B"]!!.left + abW, abY + dp(38))
            btnRects["CD"] = RectF(btnRects["B"]!!.right - abW, abY, btnRects["B"]!!.right, abY + dp(38))

            // DM, SDM, HSDM below
            val supY = btnRects["C"]!!.bottom + dp(12)
            val sw = dp(72)
            superRects.clear()
            superRects["DM"] = RectF(rCx - dp(120), supY, rCx - dp(120) + sw, supY + dp(40))
            superRects["SDM"] = RectF(rCx - dp(120) + sw + dp(6), supY, rCx - dp(120) + sw*2 + dp(6), supY + dp(40))
            superRects["HSDM"] = RectF(rCx - dp(120), supY + dp(46), rCx - dp(120) + sw*2 + dp(6), supY + dp(46) + dp(40))
        } else {
            // Standard: A bottom, B right, X top, Y left
            val bs = dp(58)
            val rCx2 = w - dp(140)
            val rCy2 = h - dp(180)
            btnRects["A"] = RectF(rCx2 - bs/2, rCy2 + bs/2, rCx2 + bs/2, rCy2 + bs*3/2)
            btnRects["B"] = RectF(rCx2 + bs/2, rCy2 - bs/2, rCx2 + bs*3/2, rCy2 + bs/2)
            btnRects["X"] = RectF(rCx2 - bs/2, rCy2 - bs*3/2, rCx2 + bs/2, rCy2 - bs/2)
            btnRects["Y"] = RectF(rCx2 - bs*3/2, rCy2 - bs/2, rCx2 - bs/2, rCy2 + bs/2)

            // L1, R1, L2, R2
            val shW = dp(70); val shH = dp(40)
            btnRects["L1"] = RectF(dp(14), dp(70), dp(14) + shW, dp(70) + shH)
            btnRects["R1"] = RectF(w - dp(14) - shW, dp(70), w - dp(14), dp(70) + shH)
            btnRects["L2"] = RectF(dp(14), dp(70) + shH + dp(6), dp(14) + shW, dp(70) + shH*2 + dp(6))
            btnRects["R2"] = RectF(w - dp(14) - shW, dp(70) + shH + dp(6), w - dp(14), dp(70) + shH*2 + dp(6))
        }

        // System buttons
        val ss = baseSys * posSelectSize
        selectRect.set(posSelectX - ss/2, posSelectY - ss/2, posSelectX + ss/2, posSelectY + ss/2)
        val st = baseSys * posStartSize
        startRect.set(posStartX - st/2, posStartY - st/2, posStartX + st/2, posStartY + st/2)
        val bk = baseSys * posBackSize
        backRect.set(posBackX - bk/2, posBackY - bk/2, posBackX + bk/2, posBackY + bk/2)
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val w = width.toFloat(); val h = height.toFloat()
        if (w == 0f) return

        // Background
        paint.shader = RadialGradient(w/2, h/2, maxOf(w, h),
            intArrayOf(themeBg1[themeIdx], themeBg2[themeIdx]), null, Shader.TileMode.CLAMP)
        paint.style = Paint.Style.FILL
        canvas.drawRect(0f, 0f, w, h, paint)
        paint.shader = null
        drawThemeOverlay(canvas, w, h)

        // Left control
        if (mode == "arcade" || leftType == "joystick") drawStick(canvas)
        else drawDpad(canvas)

        // Right buttons
        if (mode == "arcade") drawArcade(canvas)
        else drawStandard(canvas)

        // System buttons
        if (showSelect) drawSelect(canvas)
        if (showStart) drawStart(canvas)
        if (showBack) drawBack(canvas)

        // Pods
        drawPods(canvas)

        // Settings
        if (settingsOpen) drawSettings(canvas, w, h)

        // Edit bar
        if (editMode) drawEditBar(canvas, w, h)

        // Macro lock indicator
        if (macroRunning) {
            paint.color = Color.argb(80, 255, 46, 214)
            paint.style = Paint.Style.FILL
            canvas.drawRect(0f, 0f, w, dp(4), paint)
        }

        // Animation tick
        pulsePhase = (pulsePhase + 0.04f) % 1f
        gearPulse = (gearPulse + 0.05f) % 1f
        if (settingsOpen || editMode) {
            postInvalidateOnAnimation()
        }
    }

    private fun drawThemeOverlay(canvas: Canvas, w: Float, h: Float) {
        when (themeIdx) {
            0 -> { // Cyber Grid
                paint.color = Color.argb(40, 0, 229, 255)
                paint.style = Paint.Style.STROKE
                paint.strokeWidth = 1f
                val step = dp(40)
                var x = 0f
                while (x < w) { canvas.drawLine(x, 0f, x, h, paint); x += step }
                var y = 0f
                while (y < h) { canvas.drawLine(0f, y, w, y, paint); y += step }
            }
            1 -> { // Carbon Kevlar
                paint.color = Color.argb(30, 120, 120, 120)
                paint.style = Paint.Style.FILL
                val s = dp(6)
                var i = 0
                while (i < w) {
                    canvas.drawRect(i.toFloat(), 0f, i + s/2, h, paint)
                    i += s.toInt() * 2
                }
            }
            2 -> { // Synthwave
                paint.color = Color.argb(60, 255, 46, 214)
                paint.style = Paint.Style.STROKE
                paint.strokeWidth = 1f
                for (i in 1..20) {
                    val yy = h - i * h / 20f
                    canvas.drawLine(0f, yy, w, yy, paint)
                }
            }
            3 -> { // Arcade Steel
                paint.color = Color.argb(20, 200, 200, 200)
                paint.style = Paint.Style.FILL
                canvas.drawRect(0f, 0f, w, h, paint)
            }
            4 -> {} // AMOLED
        }
        paint.style = Paint.Style.FILL
    }

    private fun drawPod(canvas: Canvas, rect: RectF, icon: (Canvas, Float, Float, Float) -> Unit) {
        val cx = rect.centerX(); val cy = rect.centerY(); val r = rect.width()/2

        // Shadow
        paint.style = Paint.Style.FILL
        paint.color = Color.argb(100, 0, 0, 0)
        canvas.drawCircle(cx, cy + dp(2), r, paint)

        // Frosted glass
        val grad = RadialGradient(cx, cy - r*0.3f, r,
            intArrayOf(Color.argb(200, 40, 44, 58), Color.argb(160, 20, 22, 32)), null, Shader.TileMode.CLAMP)
        paint.shader = grad
        canvas.drawCircle(cx, cy, r, paint)
        paint.shader = null

        // Specular top border
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1)
        paint.color = Color.argb(85, 255, 255, 255)
        canvas.drawCircle(cx, cy, r - dp(0.5f), paint)
        paint.style = Paint.Style.FILL

        icon(canvas, cx, cy, r)
    }

    private fun drawPods(canvas: Canvas) {
        // BT pod
        drawPod(canvas, btPodRect) { c, cx, cy, r ->
            val connected = BluetoothHidService.isConnected
            val ringColor = if (connected) Color.parseColor("#00E5FF") else Color.parseColor("#FF3344")
            // Pulse ring
            val pulseR = r + dp(2) + pulsePhase * dp(10)
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(1.5f)
            paint.color = Color.argb((200 * (1 - pulsePhase)).toInt(), Color.red(ringColor), Color.green(ringColor), Color.blue(ringColor))
            canvas.drawCircle(cx, cy, pulseR, paint)
            paint.style = Paint.Style.FILL

            // Bluetooth rune
            val s = r * 0.5f
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(2.5f)
            paint.color = ringColor
            paint.strokeCap = Paint.Cap.ROUND
            paint.strokeJoin = Paint.Join.ROUND
            canvas.drawLine(cx, cy - s, cx, cy + s, paint)
            val p = Path()
            p.moveTo(cx, cy - s); p.lineTo(cx + s*0.65f, cy - s*0.35f)
            p.lineTo(cx, cy); p.lineTo(cx - s*0.65f, cy - s*0.35f)
            canvas.drawPath(p, paint)
            val p2 = Path()
            p2.moveTo(cx, cy + s); p2.lineTo(cx + s*0.65f, cy + s*0.35f)
            p2.lineTo(cx, cy); p2.lineTo(cx - s*0.65f, cy + s*0.35f)
            canvas.drawPath(p2, paint)
            paint.style = Paint.Style.FILL
        }

        // Flip pod (arcade only)
        if (mode == "arcade") {
            drawPod(canvas, flipPodRect) { c, cx, cy, r ->
                paint.style = Paint.Style.STROKE
                paint.strokeWidth = dp(2.5f)
                paint.color = if (facingRight) Color.parseColor("#00E5FF") else Color.parseColor("#FF2ED6")
                paint.strokeCap = Paint.Cap.ROUND
                // ⇄ arrows
                canvas.drawLine(cx - r*0.4f, cy - r*0.15f, cx + r*0.4f, cy - r*0.15f, paint)
                canvas.drawLine(cx + r*0.4f, cy - r*0.15f, cx + r*0.25f, cy - r*0.30f, paint)
                canvas.drawLine(cx + r*0.4f, cy - r*0.15f, cx + r*0.25f, cy - r*0.00f, paint)
                canvas.drawLine(cx + r*0.4f, cy + r*0.15f, cx - r*0.4f, cy + r*0.15f, paint)
                canvas.drawLine(cx - r*0.4f, cy + r*0.15f, cx - r*0.25f, cy + r*0.30f, paint)
                canvas.drawLine(cx - r*0.4f, cy + r*0.15f, cx - r*0.25f, cy + r*0.00f, paint)
                paint.style = Paint.Style.FILL
            }
        }

        // Settings pod (gear)
        drawPod(canvas, settingsPodRect) { c, cx, cy, r ->
            val gearR = r * 0.45f
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(2.5f)
            paint.color = accent
            paint.strokeCap = Paint.Cap.ROUND
            canvas.save()
            canvas.rotate(gearRot, cx, cy)
            // 6 teeth
            for (i in 0..5) {
                val a = i * Math.PI / 3.0
                val x1 = cx + cos(a).toFloat() * gearR * 0.75f
                val y1 = cy + sin(a).toFloat() * gearR * 0.75f
                val x2 = cx + cos(a).toFloat() * gearR
                val y2 = cy + sin(a).toFloat() * gearR
                canvas.drawLine(x1, y1, x2, y2, paint)
            }
            // Ring
            canvas.drawCircle(cx, cy, gearR * 0.6f, paint)
            canvas.drawCircle(cx, cy, gearR * 0.25f, paint)
            canvas.restore()
            paint.style = Paint.Style.FILL
        }
    }

    private fun drawStick(canvas: Canvas) {
        val cx = stickCx; val cy = stickCy; val r = stickR
        // Base ring
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(2)
        paint.color = Color.argb(120, Color.red(accent), Color.green(accent), Color.blue(accent))
        canvas.drawCircle(cx, cy, r, paint)
        // Base fill
        paint.style = Paint.Style.FILL
        val grad = RadialGradient(cx, cy, r,
            intArrayOf(Color.argb(80, 40, 44, 58), Color.argb(180, 10, 12, 18)), null, Shader.TileMode.CLAMP)
        paint.shader = grad
        canvas.drawCircle(cx, cy, r - dp(4), paint)
        paint.shader = null

        // Knob
        val kr = dp(36)
        val kx = if (stickPtr >= 0) stickKnobX else cx
        val ky = if (stickPtr >= 0) stickKnobY else cy
        // Knob shadow
        paint.color = Color.argb(100, 0, 0, 0)
        canvas.drawCircle(kx, ky + dp(2), kr, paint)
        // Knob glass
        val kg = RadialGradient(kx, ky - kr*0.3f, kr,
            intArrayOf(Color.argb(255, 220, 230, 240), Color.argb(255, 100, 110, 125), Color.argb(255, 40, 44, 58)),
            floatArrayOf(0f, 0.6f, 1f), Shader.TileMode.CLAMP)
        paint.shader = kg
        canvas.drawCircle(kx, ky, kr, paint)
        paint.shader = null
        // Neon ring on knob
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(2)
        paint.color = accent
        canvas.drawCircle(kx, ky, kr - dp(1), paint)
        paint.style = Paint.Style.FILL
    }

    private fun drawDpad(canvas: Canvas) {
        val cx = dpadRect.centerX(); val cy = dpadRect.centerY()
        val s = dpadRect.width() / 2
        val arm = s * 0.32f
        val len = s * 0.85f

        // Plus shape
        val p = Path()
        p.moveTo(cx - arm, cy - len); p.lineTo(cx + arm, cy - len)
        p.lineTo(cx + arm, cy - arm); p.lineTo(cx + len, cy - arm)
        p.lineTo(cx + len, cy + arm); p.lineTo(cx + arm, cy + arm)
        p.lineTo(cx + arm, cy + len); p.lineTo(cx - arm, cy + len)
        p.lineTo(cx - arm, cy + arm); p.lineTo(cx - len, cy + arm)
        p.lineTo(cx - len, cy - arm); p.lineTo(cx - arm, cy - arm)
        p.close()

        paint.color = Color.argb(140, 30, 34, 46)
        canvas.drawPath(p, paint)
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(2)
        paint.color = accent
        canvas.drawPath(p, paint)
        paint.style = Paint.Style.FILL

        // Labels
        paint.color = accent
        paint.textSize = dp(14)
        paint.textAlign = Paint.Align.CENTER
        canvas.drawText("▲", cx, cy - len + dp(18), paint)
        canvas.drawText("▼", cx, cy + len - dp(8), paint)
        canvas.drawText("◀", cx - len + dp(12), cy + dp(5), paint)
        canvas.drawText("▶", cx + len - dp(12), cy + dp(5), paint)
    }

    private fun drawCircleBtn(canvas: Canvas, rect: RectF, label: String, pressed: Boolean, color: Int) {
        val cx = rect.centerX(); val cy = rect.centerY(); val r = rect.width()/2
        if (pressed) {
            paint.color = Color.argb(255, Color.red(color), Color.green(color), Color.blue(color))
            paint.style = Paint.Style.FILL
            canvas.drawCircle(cx, cy, r, paint)
            paint.color = Color.BLACK
        } else {
            // shadow
            paint.color = Color.argb(100, 0, 0, 0)
            paint.style = Paint.Style.FILL
            canvas.drawCircle(cx, cy + dp(2), r, paint)
            // glass
            val g = RadialGradient(cx, cy - r*0.4f, r,
                intArrayOf(Color.argb(220, 60, 66, 82), Color.argb(220, 30, 34, 46)),
                null, Shader.TileMode.CLAMP)
            paint.shader = g
            canvas.drawCircle(cx, cy, r, paint)
            paint.shader = null
            // stroke
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(2)
            paint.color = color
            canvas.drawCircle(cx, cy, r - dp(1), paint)
            paint.style = Paint.Style.FILL
            paint.color = color
        }
        paint.textSize = dp(18)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText(label, cx, cy + dp(6), paint)
        paint.isFakeBoldText = false
    }

    private fun drawArcade(canvas: Canvas) {
        val colors = mapOf(
            "A" to Color.parseColor("#00E5FF"),
            "B" to Color.parseColor("#FF2ED6"),
            "C" to Color.parseColor("#7CFFB2"),
            "D" to Color.parseColor("#FFD166")
        )
        for ((name, rect) in btnRects) {
            if (name in setOf("A","B","C","D")) {
                drawCircleBtn(canvas, rect, name, name in pressedButtons, colors[name] ?: accent)
            } else {
                // Multi-press pill
                val pressed = name in pressedButtons
                paint.style = Paint.Style.FILL
                paint.color = if (pressed) accent else Color.argb(180, 40, 44, 58)
                canvas.drawRoundRect(rect, dp(8), dp(8), paint)
                paint.style = Paint.Style.STROKE
                paint.strokeWidth = dp(1.5f)
                paint.color = accent
                canvas.drawRoundRect(rect, dp(8), dp(8), paint)
                paint.style = Paint.Style.FILL
                paint.color = if (pressed) Color.BLACK else accent
                paint.textSize = dp(14)
                paint.textAlign = Paint.Align.CENTER
                paint.isFakeBoldText = true
                canvas.drawText(name, rect.centerX(), rect.centerY() + dp(5), paint)
                paint.isFakeBoldText = false
            }
        }
        // Super buttons
        for ((name, rect) in superRects) {
            val active = macroRunning && macroSteps != null
            paint.style = Paint.Style.FILL
            paint.color = if (active) Color.argb(255, 255, 46, 214) else Color.argb(200, 60, 20, 80)
            canvas.drawRoundRect(rect, dp(10), dp(10), paint)
            paint.style = Paint.Style.STROKE
            paint.strokeWidth = dp(2)
            paint.color = accent2
            canvas.drawRoundRect(rect, dp(10), dp(10), paint)
            paint.style = Paint.Style.FILL
            paint.color = accent2
            paint.textSize = dp(14)
            paint.textAlign = Paint.Align.CENTER
            paint.isFakeBoldText = true
            canvas.drawText(name, rect.centerX(), rect.centerY() + dp(5), paint)
            paint.isFakeBoldText = false
        }
    }

    private fun drawStandard(canvas: Canvas) {
        val colors = mapOf(
            "A" to Color.parseColor("#7CFFB2"),
            "B" to Color.parseColor("#FF5566"),
            "X" to Color.parseColor("#00B4FF"),
            "Y" to Color.parseColor("#FFD166"),
            "L1" to accent, "L2" to accent, "R1" to accent, "R2" to accent
        )
        for ((name, rect) in btnRects) {
            if (name in setOf("A","B","X","Y")) {
                drawCircleBtn(canvas, rect, name, name in pressedButtons, colors[name] ?: accent)
            } else {
                val pressed = name in pressedButtons
                paint.style = Paint.Style.FILL
                paint.color = if (pressed) accent else Color.argb(180, 40, 44, 58)
                canvas.drawRoundRect(rect, dp(8), dp(8), paint)
                paint.style = Paint.Style.STROKE
                paint.strokeWidth = dp(1.5f)
                paint.color = accent
                canvas.drawRoundRect(rect, dp(8), dp(8), paint)
                paint.style = Paint.Style.FILL
                paint.color = if (pressed) Color.BLACK else accent
                paint.textSize = dp(13)
                paint.textAlign = Paint.Align.CENTER
                paint.isFakeBoldText = true
                canvas.drawText(name, rect.centerX(), rect.centerY() + dp(4), paint)
                paint.isFakeBoldText = false
            }
        }
    }

    private fun drawSelect(canvas: Canvas) {
        val rect = selectRect
        val cx = rect.centerX(); val cy = rect.centerY(); val r = rect.width()/2
        val pressed = "SELECT" in pressedButtons
        // Coin shadow
        paint.color = Color.argb(120, 0, 0, 0)
        paint.style = Paint.Style.FILL
        canvas.drawCircle(cx, cy + dp(3), r, paint)
        // Coin body
        val g = RadialGradient(cx, cy - r*0.3f, r,
            intArrayOf(Color.parseColor("#E0E8F0"), Color.parseColor("#8A95A8"), Color.parseColor("#404a5c")),
            floatArrayOf(0f, 0.6f, 1f), Shader.TileMode.CLAMP)
        paint.shader = g
        canvas.drawCircle(cx, cy, r, paint)
        paint.shader = null
        // Outer ridge
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1.5f)
        paint.color = Color.argb(200, 255, 255, 255)
        canvas.drawCircle(cx, cy, r - dp(2), paint)
        // Inner ridge
        paint.strokeWidth = dp(1.5f)
        paint.color = Color.argb(150, 60, 70, 88)
        canvas.drawCircle(cx, cy, r - dp(6), paint)
        paint.style = Paint.Style.FILL
        // Text
        paint.color = Color.parseColor("#20242E")
        paint.textSize = dp(11)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText("SELECT", cx, cy + dp(4), paint)
        paint.isFakeBoldText = false
        if (pressed) {
            paint.color = Color.argb(120, 0, 229, 255)
            canvas.drawCircle(cx, cy, r, paint)
        }
    }

    private fun drawStart(canvas: Canvas) {
        val rect = startRect
        val cx = rect.centerX(); val cy = rect.centerY()
        val w = rect.width(); val h = rect.height()
        val pressed = "START" in pressedButtons
        paint.style = Paint.Style.FILL
        paint.color = Color.argb(120, 0, 0, 0)
        canvas.drawRoundRect(rect.left, rect.top + dp(3), rect.right, rect.bottom + dp(3), h/2, h/2, paint)
        val g = RadialGradient(cx, cy - h*0.3f, w/2,
            intArrayOf(Color.argb(220, 60, 66, 82), Color.argb(220, 30, 34, 46)), null, Shader.TileMode.CLAMP)
        paint.shader = g
        canvas.drawRoundRect(rect, h/2, h/2, paint)
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1.5f)
        paint.color = Color.argb(150, 255, 255, 255)
        canvas.drawRoundRect(rect, h/2, h/2, paint)
        paint.style = Paint.Style.FILL

        // Play triangle
        paint.color = accent
        val p = Path()
        val tr = h * 0.22f
        p.moveTo(cx - tr*0.4f, cy - tr*0.5f)
        p.lineTo(cx - tr*0.4f, cy + tr*0.5f)
        p.lineTo(cx + tr*0.6f, cy)
        p.close()
        canvas.drawPath(p, paint)
        // Text
        paint.color = accent
        paint.textSize = dp(10)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText("START", cx, cy + dp(14), paint)
        paint.isFakeBoldText = false
        if (pressed) {
            paint.color = Color.argb(120, 0, 229, 255)
            canvas.drawRoundRect(rect, h/2, h/2, paint)
        }
    }

    private fun drawBack(canvas: Canvas) {
        val rect = backRect
        val cx = rect.centerX(); val cy = rect.centerY(); val r = rect.width()/2
        val pressed = "BACK" in pressedButtons
        paint.color = Color.argb(120, 0, 0, 0)
        paint.style = Paint.Style.FILL
        canvas.drawCircle(cx, cy + dp(3), r, paint)
        val g = RadialGradient(cx, cy - r*0.3f, r,
            intArrayOf(Color.argb(220, 60, 66, 82), Color.argb(220, 30, 34, 46)), null, Shader.TileMode.CLAMP)
        paint.shader = g
        canvas.drawCircle(cx, cy, r, paint)
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1.5f)
        paint.color = Color.argb(150, 255, 255, 255)
        canvas.drawCircle(cx, cy, r - dp(1), paint)
        paint.style = Paint.Style.FILL

        // Back arrow ←
        paint.color = accent
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(3f)
        paint.strokeCap = Paint.Cap.ROUND
        val arrW = r * 0.5f
        canvas.drawLine(cx + arrW, cy, cx - arrW, cy, paint)
        canvas.drawLine(cx - arrW, cy, cx - arrW*0.4f, cy - arrW*0.5f, paint)
        canvas.drawLine(cx - arrW, cy, cx - arrW*0.4f, cy + arrW*0.5f, paint)
        paint.style = Paint.Style.FILL
        if (pressed) {
            paint.color = Color.argb(120, 0, 229, 255)
            canvas.drawCircle(cx, cy, r, paint)
        }
    }

    private fun drawSettings(canvas: Canvas, w: Float, h: Float) {
        // Dim overlay
        paint.color = Color.argb(160, 0, 0, 0)
        paint.style = Paint.Style.FILL
        canvas.drawRect(0f, 0f, w, h, paint)

        // Popup rect
        val pw = minOf(w * 0.92f, dp(420f))
        val ph = h * 0.85f
        val pl = (w - pw) / 2
        val pt = (h - ph) / 2
        popupRect.set(pl, pt, pl + pw, pt + ph)

        // Popup background
        val rr = dp(24)
        paint.color = Color.parseColor("#D9161822")
        canvas.drawRoundRect(popupRect, rr, rr, paint)
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1)
        paint.color = Color.parseColor("#33FFFFFF")
        canvas.drawRoundRect(popupRect, rr, rr, paint)
        paint.style = Paint.Style.FILL

        // Grabber pill
        paint.color = Color.argb(100, 255, 255, 255)
        canvas.drawRoundRect(pl + pw/2 - dp(20), pt + dp(8), pl + pw/2 + dp(20), pt + dp(13), dp(3), dp(3), paint)

        // Title
        paint.color = Color.WHITE
        paint.textSize = dp(18)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText("Settings", pl + pw/2, pt + dp(40), paint)
        paint.isFakeBoldText = false

        // Content (scrolling simple - just render all)
        popupRects.clear()
        var y = pt + dp(60)
        val pad = dp(16)
        val left = pl + pad
        val right = pl + pw - pad

        // Section: Controller Mode
        y = sectionLabel(canvas, "Controller Mode", left, y)
        y = toggleRow(canvas, "MODE:arcade", "Arcade Fighting", left, y, pw - pad*2, mode == "arcade")
        y = toggleRow(canvas, "MODE:standard", "Standard Gamepad", left, y, pw - pad*2, mode == "standard")

        // Left Control Type
        y = sectionLabel(canvas, "Left Control (Standard Mode)", left, y)
        y = toggleRow(canvas, "LEFT:joystick", "Analog Joystick", left, y, pw - pad*2, leftType == "joystick")
        y = toggleRow(canvas, "LEFT:dpad", "8-Way D-Pad", left, y, pw - pad*2, leftType == "dpad")

        // Character selection
        y = sectionLabel(canvas, "Select Player", left, y)
        y = drawCharGrid(canvas, left, y, pw - pad*2)

        // Custom macro
        y = sectionLabel(canvas, "Custom Macro (DM/SDM/HSDM)", left, y)
        y = macroInputRow(canvas, "DM", customDM, left, y, pw - pad*2)
        y = macroInputRow(canvas, "SDM", customSDM, left, y, pw - pad*2)
        y = macroInputRow(canvas, "HSDM", customHSDM, left, y, pw - pad*2)
        y = chipRow(canvas, left, y, pw - pad*2)

        // Theme
        y = sectionLabel(canvas, "Theme", left, y)
        for (i in themeNames.indices) {
            y = toggleRow(canvas, "THEME:$i", themeNames[i], left, y, pw - pad*2, themeIdx == i, showSwatch = true, swatchColor = themeAccents[i])
        }

        // Edit Layout
        y = sectionLabel(canvas, "Layout", left, y)
        y = toggleRow(canvas, "EDIT", "Edit Layout", left, y, pw - pad*2, editMode)

        // Reset
        y = toggleRow(canvas, "RESET", "Reset Layout", left, y, pw - pad*2, false)

        // Vibration
        y = sectionLabel(canvas, "Vibration (${vibrationMs}ms)", left, y)
        y = vibrationSlider(canvas, left, y, pw - pad*2)

        // Exit
        val exH = dp(48)
        val exR = RectF(left, y, right, y + exH)
        paint.color = Color.parseColor("#B01020")
        canvas.drawRoundRect(exR, dp(12), dp(12), paint)
        paint.color = Color.WHITE
        paint.textSize = dp(15)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText("Exit App", exR.centerX(), exR.centerY() + dp(5), paint)
        paint.isFakeBoldText = false
        popupRects["EXIT"] = exR

        // Bottom close handle
        paint.color = Color.argb(80, 255, 255, 255)
        canvas.drawRoundRect(pl + pw/2 - dp(30), pt + ph - dp(20), pl + pw/2 + dp(30), pt + ph - dp(16), dp(2), dp(2), paint)
    }

    private fun sectionLabel(canvas: Canvas, text: String, left: Float, y: Float): Float {
        paint.color = Color.argb(180, 255, 255, 255)
        paint.textSize = dp(12)
        paint.textAlign = Paint.Align.LEFT
        paint.isFakeBoldText = true
        canvas.drawText(text, left, y + dp(18), paint)
        paint.isFakeBoldText = false
        return y + dp(26)
    }

    private fun toggleRow(canvas: Canvas, id: String, label: String, left: Float, y: Float, totalW: Float,
                          selected: Boolean, showSwatch: Boolean = false, swatchColor: Int = 0): Float {
        val h = dp(40)
        val r = RectF(left, y, left + totalW, y + h)
        paint.color = if (selected) Color.argb(255, Color.red(accent), Color.green(accent), Color.blue(accent))
                      else Color.argb(100, 40, 44, 58)
        canvas.drawRoundRect(r, dp(10), dp(10), paint)
        if (selected) {
            paint.color = Color.BLACK
        } else {
            paint.color = Color.WHITE
        }
        paint.textSize = dp(14)
        paint.textAlign = Paint.Align.LEFT
        var tx = left + dp(16)
        if (showSwatch) {
            paint.style = Paint.Style.FILL
            paint.color = swatchColor
            canvas.drawCircle(left + dp(20), y + h/2, dp(8), paint)
            tx = left + dp(38)
            paint.color = if (selected) Color.BLACK else Color.WHITE
        }
        canvas.drawText(label, tx, y + h/2 + dp(5), paint)
        popupRects[id] = r
        return y + h + dp(6)
    }

    private fun drawCharGrid(canvas: Canvas, left: Float, y: Float, totalW: Float): Float {
        val cols = 5
        val cellW = totalW / cols
        val cellH = dp(34)
        val rows = (CHARS.size + cols - 1) / cols
        for (i in CHARS.indices) {
            val r = i / cols
            val c = i % cols
            val rx = left + c * cellW
            val ry = y + r * (cellH + dp(4))
            val rr = RectF(rx + dp(2), ry, rx + cellW - dp(2), ry + cellH)
            if (i == playerIdx) {
                paint.color = accent
            } else {
                paint.color = Color.argb(120, 40, 44, 58)
            }
            canvas.drawRoundRect(rr, dp(8), dp(8), paint)
            paint.color = if (i == playerIdx) Color.BLACK else Color.WHITE
            paint.textSize = dp(11)
            paint.textAlign = Paint.Align.CENTER
            paint.isFakeBoldText = true
            canvas.drawText(CHARS[i], rr.centerX(), rr.centerY() + dp(4), paint)
            paint.isFakeBoldText = false
            popupRects["CHAR:$i"] = rr
        }
        return y + rows * (cellH + dp(4)) + dp(6)
    }

    private fun macroInputRow(canvas: Canvas, key: String, value: String, left: Float, y: Float, totalW: Float): Float {
        val h = dp(38)
        val r = RectF(left, y, left + totalW, y + h)
        paint.color = Color.argb(120, 30, 34, 46)
        canvas.drawRoundRect(r, dp(10), dp(10), paint)
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1)
        paint.color = Color.argb(60, 255, 255, 255)
        canvas.drawRoundRect(r, dp(10), dp(10), paint)
        paint.style = Paint.Style.FILL
        paint.color = accent
        paint.textSize = dp(12)
        paint.textAlign = Paint.Align.LEFT
        paint.isFakeBoldText = true
        canvas.drawText(key, left + dp(10), y + h/2 + dp(4), paint)
        paint.isFakeBoldText = false
        paint.color = Color.WHITE
        paint.textSize = dp(11)
        val display = value.ifEmpty { "(tap to edit)" }
        canvas.drawText(display, left + dp(50), y + h/2 + dp(4), paint)
        popupRects["MACRO:$key"] = r
        return y + h + dp(4)
    }

    private fun chipRow(canvas: Canvas, left: Float, y: Float, totalW: Float): Float {
        val chips = listOf("D","DR","R","UR","U","UL","L","DL","+","A","B","C","D")
        val perRow = 7
        val cw = totalW / perRow
        val ch = dp(30)
        for ((i, ch2) in chips.withIndex()) {
            val r = i / perRow
            val c = i % perRow
            val rx = left + c * cw
            val ry = y + r * (ch + dp(4))
            val rr = RectF(rx + dp(2), ry, rx + cw - dp(2), ry + ch)
            paint.color = Color.argb(150, 60, 66, 82)
            canvas.drawRoundRect(rr, dp(6), dp(6), paint)
            paint.color = accent
            paint.textSize = dp(11)
            paint.textAlign = Paint.Align.CENTER
            paint.isFakeBoldText = true
            canvas.drawText(ch2, rr.centerX(), rr.centerY() + dp(4), paint)
            paint.isFakeBoldText = false
            popupRects["CHIP:$ch2"] = rr
        }
        return y + 2 * (ch + dp(4)) + dp(6)
    }

    private fun vibrationSlider(canvas: Canvas, left: Float, y: Float, totalW: Float): Float {
        val h = dp(30)
        val r = RectF(left, y, left + totalW, y + h)
        paint.color = Color.argb(120, 40, 44, 58)
        canvas.drawRoundRect(r, dp(15), dp(15), paint)
        val frac = vibrationMs / 50f
        paint.color = accent
        canvas.drawRoundRect(left, y, left + totalW * frac, y + h, dp(15), dp(15), paint)
        paint.color = Color.WHITE
        paint.textSize = dp(11)
        paint.textAlign = Paint.Align.CENTER
        canvas.drawText("${vibrationMs}ms", r.centerX(), r.centerY() + dp(4), paint)
        popupRects["VIB"] = r
        return y + h + dp(6)
    }

    private fun drawEditBar(canvas: Canvas, w: Float, h: Float) {
        // Floating pill bar at bottom
        val barW = minOf(w * 0.9f, dp(420f))
        val barH = dp(64)
        val barL = (w - barW) / 2
        val barT = h - barH - dp(16)
        editBarRect.set(barL, barT, barL + barW, barT + barH)

        paint.color = Color.parseColor("#E6161822")
        canvas.drawRoundRect(editBarRect, dp(32), dp(32), paint)
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = dp(1)
        paint.color = Color.parseColor("#33FFFFFF")
        canvas.drawRoundRect(editBarRect, dp(32), dp(32), paint)
        paint.style = Paint.Style.FILL

        // Size slider
        val sliderL = barL + dp(20)
        val sliderR = barL + barW * 0.55f
        val sliderCy = barT + barH/2
        editSizeRect.set(sliderL, sliderCy - dp(14), sliderR, sliderCy + dp(14))
        paint.color = Color.argb(120, 40, 44, 58)
        canvas.drawRoundRect(sliderL, sliderCy - dp(4), sliderR, sliderCy + dp(4), dp(4), dp(4), paint)
        val frac = (editSizeValue - 0.5f) / 1.5f
        paint.color = accent
        canvas.drawRoundRect(sliderL, sliderCy - dp(4), sliderL + (sliderR - sliderL) * frac, sliderCy + dp(4), dp(4), dp(4), paint)
        paint.color = accent
        canvas.drawCircle(sliderL + (sliderR - sliderL) * frac, sliderCy, dp(12), paint)
        paint.color = Color.WHITE
        paint.textSize = dp(10)
        paint.textAlign = Paint.Align.CENTER
        canvas.drawText("Size", (sliderL + sliderR) / 2, sliderCy - dp(18), paint)

        // Show/Hide toggle
        val showL = barL + barW * 0.60f
        val showR = barL + barW * 0.78f
        val showCy = barT + barH/2
        editShowRect.set(showL, showCy - dp(16), showR, showCy + dp(16))
        paint.color = Color.argb(150, 60, 66, 82)
        canvas.drawRoundRect(editShowRect, dp(10), dp(10), paint)
        paint.color = Color.WHITE
        paint.textSize = dp(11)
        paint.textAlign = Paint.Align.CENTER
        canvas.drawText("Show/Hide", editShowRect.centerX(), editShowRect.centerY() + dp(4), paint)

        // Done
        val doneL = barL + barW * 0.80f
        val doneR = barL + barW * 0.97f
        val doneCy = barT + barH/2
        editDoneRect.set(doneL, doneCy - dp(16), doneR, doneCy + dp(16))
        paint.color = accent
        canvas.drawRoundRect(editDoneRect, dp(10), dp(10), paint)
        paint.color = Color.BLACK
        paint.textSize = dp(12)
        paint.textAlign = Paint.Align.CENTER
        paint.isFakeBoldText = true
        canvas.drawText("Done", editDoneRect.centerX(), editDoneRect.centerY() + dp(4), paint)
        paint.isFakeBoldText = false
    }

    // -------- Touch handling --------
    override fun onTouchEvent(event: MotionEvent): Boolean {
        val x = event.x; val y = event.y
        val action = event.actionMasked
        val ptrId = event.getPointerId(event.actionIndex)

        // Handle settings popup first
        if (settingsOpen) {
            handleSettingsTouch(event)
            return true
        }

        // Edit bar first
        if (editMode) {
            when (action) {
                MotionEvent.ACTION_DOWN -> {
                    if (editSizeRect.contains(x, y)) {
                        editSliderPtr = ptrId
                        updateSizeSlider(x)
                        return true
                    }
                    if (editShowRect.contains(x, y)) {
                        toggleSelectedVisibility()
                        return true
                    }
                    if (editDoneRect.contains(x, y)) {
                        saveLayout()
                        editMode = false
                        editTarget = null
                        return true
                    }
                }
                MotionEvent.ACTION_MOVE -> {
                    if (ptrId == editSliderPtr) {
                        updateSizeSlider(x)
                        return true
                    }
                }
                MotionEvent.ACTION_UP -> {
                    if (ptrId == editSliderPtr) {
                        editSliderPtr = -1
                        return true
                    }
                }
            }
            // If tapping on a system button in edit mode, select it
            if (action == MotionEvent.ACTION_DOWN) {
                if (showSelect && selectRect.contains(x, y)) {
                    editTarget = "SELECT"; editSizeValue = posSelectSize; return true
                }
                if (showStart && startRect.contains(x, y)) {
                    editTarget = "START"; editSizeValue = posStartSize; return true
                }
                if (showBack && backRect.contains(x, y)) {
                    editTarget = "BACK"; editSizeValue = posBackSize; return true
                }
            }
            // Dragging system buttons in edit mode
            when (action) {
                MotionEvent.ACTION_DOWN -> {
                    if (showSelect && selectRect.contains(x, y)) {
                        touchStartPtr = ptrId; editTarget = "SELECT"; touchStartX = x - posSelectX; touchStartY = y - posSelectY; return true
                    }
                    if (showStart && startRect.contains(x, y)) {
                        touchStartPtr = ptrId; editTarget = "START"; touchStartX = x - posStartX; touchStartY = y - posStartY; return true
                    }
                    if (showBack && backRect.contains(x, y)) {
                        touchStartPtr = ptrId; editTarget = "BACK"; touchStartX = x - posBackX; touchStartY = y - posBackY; return true
                    }
                }
                MotionEvent.ACTION_MOVE -> {
                    if (ptrId == touchStartPtr && editTarget != null) {
                        when (editTarget) {
                            "SELECT" -> { posSelectX = x - touchStartX; posSelectY = y - touchStartY }
                            "START" -> { posStartX = x - touchStartX; posStartY = y - touchStartY }
                            "BACK" -> { posBackX = x - touchStartX; posBackY = y - touchStartY }
                        }
                        layoutControls()
                        return true
                    }
                }
                MotionEvent.ACTION_UP -> {
                    if (ptrId == touchStartPtr) {
                        touchStartPtr = -1
                    }
                }
            }
            return true
        }

        // Normal game mode
        // Pods first
        if (action == MotionEvent.ACTION_DOWN) {
            if (btPodRect.contains(x, y)) {
                BluetoothHidService.isConnected.let {
                    android.widget.Toast.makeText(act,
                        if (it) "Connected" else "Pair from TV Bluetooth → TV GAMEPAD",
                        android.widget.Toast.LENGTH_SHORT).show()
                }
                return true
            }
            if (mode == "arcade" && flipPodRect.contains(x, y)) {
                facingRight = !facingRight
                prefs.edit().putBoolean("facingRight", facingRight).apply()
                vibrate()
                return true
            }
            if (settingsPodRect.contains(x, y)) {
                settingsOpen = true
                gearRot += 45f
                vibrate()
                return true
            }
        }

        // Joystick / D-pad left zone
        if (mode == "arcade" || leftType == "joystick") {
            when (action) {
                MotionEvent.ACTION_DOWN -> {
                    if (stickZone.contains(x, y) && stickPtr < 0) {
                        stickPtr = ptrId
                        updateStick(x, y)
                        return true
                    }
                }
                MotionEvent.ACTION_MOVE -> {
                    if (ptrId == stickPtr) {
                        updateStick(x, y)
                        return true
                    }
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    if (ptrId == stickPtr) {
                        stickPtr = -1
                        stickX = 0; stickY = 0; hat = 8
                        sendReport()
                        return true
                    }
                }
            }
        } else {
            // D-pad digital
            handleDpadTouch(event)
        }

        // Right buttons
        for ((name, rect) in btnRects) {
            when (action) {
                MotionEvent.ACTION_DOWN -> {
                    if (rect.contains(x, y)) {
                        activePointers[ptrId] = name
                        setBtn(name, true)
                        return true
                    }
                }
                MotionEvent.ACTION_MOVE -> {
                    val cur = activePointers[ptrId]
                    if (cur == name && !rect.contains(x, y)) {
                        setBtn(name, false)
                        activePointers.remove(ptrId)
                    }
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    val cur = activePointers[ptrId]
                    if (cur == name) {
                        setBtn(name, false)
                        activePointers.remove(ptrId)
                        return true
                    }
                }
            }
        }

        // Super buttons (macro)
        for ((name, rect) in superRects) {
            if (action == MotionEvent.ACTION_DOWN && rect.contains(x, y)) {
                runMacro(name)
                return true
            }
        }

        // System buttons
        if (showSelect) {
            when (action) {
                MotionEvent.ACTION_DOWN -> if (selectRect.contains(x, y)) {
                    activePointers[ptrId] = "SELECT"
                    setBtn("SELECT", true); return true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> if (activePointers[ptrId] == "SELECT") {
                    setBtn("SELECT", false); activePointers.remove(ptrId); return true
                }
            }
        }
        if (showStart) {
            when (action) {
                MotionEvent.ACTION_DOWN -> if (startRect.contains(x, y)) {
                    activePointers[ptrId] = "START"
                    setBtn("START", true); return true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> if (activePointers[ptrId] == "START") {
                    setBtn("START", false); activePointers.remove(ptrId); return true
                }
            }
        }
        if (showBack) {
            when (action) {
                MotionEvent.ACTION_DOWN -> if (backRect.contains(x, y)) {
                    activePointers[ptrId] = "BACK"
                    setBtn("BACK", true); return true
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> if (activePointers[ptrId] == "BACK") {
                    setBtn("BACK", false); activePointers.remove(ptrId); return true
                }
            }
        }

        return true
    }

    private fun updateStick(x: Float, y: Float) {
        val dx = x - stickCx
        val dy = y - stickCy
        val dist = hypot(dx.toDouble(), dy.toDouble()).toFloat()
        val clampedDist = minOf(dist, stickR)
        val nx = if (dist > 0) dx / dist * clampedDist else 0f
        val ny = if (dist > 0) dy / dist * clampedDist else 0f
        stickKnobX = stickCx + nx
        stickKnobY = stickCy + ny
        val mag = clampedDist / stickR
        val fx = if (facingRight) nx / stickR else -nx / stickR
        val fy = ny / stickR
        stickX = (fx * 127).toInt().coerceIn(-127, 127)
        stickY = (fy * 127).toInt().coerceIn(-127, 127)
        if (mag < 0.2f) {
            hat = 8
        } else {
            val angle = atan2(fx, -fy)
            hat = (((angle * 180 / Math.PI + 360) % 360) / 45.0).toInt().coerceIn(0, 7)
        }
        sendReport()
    }

    private fun handleDpadTouch(event: MotionEvent) {
        val x = event.x; val y = event.y
        val action = event.actionMasked
        val cx = dpadRect.centerX(); val cy = dpadRect.centerY()
        val s = dpadRect.width() * 0.42f
        if (action == MotionEvent.ACTION_DOWN || action == MotionEvent.ACTION_MOVE) {
            var d = "N"
            if (x < cx - s*0.3f && y < cy - s*0.3f) d = "UL"
            else if (x > cx + s*0.3f && y < cy - s*0.3f) d = "UR"
            else if (x < cx - s*0.3f && y > cy + s*0.3f) d = "DL"
            else if (x > cx + s*0.3f && y > cy + s*0.3f) d = "DR"
            else if (x < cx - s*0.3f) d = "L"
            else if (x > cx + s*0.3f) d = "R"
            else if (y < cy - s*0.3f) d = "U"
            else if (y > cy + s*0.3f) d = "D"
            hat = dirToHat(flipDir(d))
            sendReport()
        } else if (action == MotionEvent.ACTION_UP || action == MotionEvent.ACTION_CANCEL) {
            hat = 8
            sendReport()
        }
    }

    private fun handleSettingsTouch(event: MotionEvent) {
        val x = event.x; val y = event.y
        val action = event.actionMasked
        if (action != MotionEvent.ACTION_DOWN) {
            // vibration slider drag
            if (action == MotionEvent.ACTION_MOVE && popupRects["VIB"]?.contains(x, y) == true) {
                val r = popupRects["VIB"]!!
                val frac = ((x - r.left) / r.width()).coerceIn(0f, 1f)
                vibrationMs = (frac * 50).toInt().coerceIn(0, 50)
                prefs.edit().putInt("vib", vibrationMs).apply()
            }
            return
        }
        // Outside popup? Close
        if (!popupRect.contains(x, y)) {
            settingsOpen = false
            return
        }
        // Check buttons
        for ((key, rect) in popupRects) {
            if (!rect.contains(x, y)) continue
            when {
                key.startsWith("MODE:") -> {
                    mode = key.substringAfter(":")
                    prefs.edit().putString("mode", mode).apply()
                    layoutControls()
                }
                key.startsWith("LEFT:") -> {
                    leftType = key.substringAfter(":")
                    prefs.edit().putString("leftType", leftType).apply()
                }
                key.startsWith("THEME:") -> {
                    themeIdx = key.substringAfter(":").toInt()
                    prefs.edit().putInt("theme", themeIdx).apply()
                }
                key.startsWith("CHAR:") -> {
                    playerIdx = key.substringAfter(":").toInt()
                    prefs.edit().putInt("player", playerIdx).apply()
                    // Load default macros
                    customDM = defaultMacro("DM")
                    customSDM = defaultMacro("SDM")
                    customHSDM = defaultMacro("HSDM")
                    prefs.edit()
                        .putString("cDM", customDM)
                        .putString("cSDM", customSDM)
                        .putString("cHSDM", customHSDM).apply()
                }
                key.startsWith("MACRO:") -> {
                    // Simple edit: just toggle placeholder - would need keyboard
                    android.widget.Toast.makeText(act, "Use chips below to build macro", android.widget.Toast.LENGTH_SHORT).show()
                }
                key.startsWith("CHIP:") -> {
                    val chip = key.substringAfter(":")
                    val target = editTarget ?: "DM"
                    val cur = when (target) {
                        "DM" -> customDM; "SDM" -> customSDM; else -> customHSDM
                    }
                    val newVal = if (cur.isEmpty()) chip else "$cur,$chip"
                    when (target) {
                        "DM" -> customDM = newVal
                        "SDM" -> customSDM = newVal
                        else -> customHSDM = newVal
                    }
                    prefs.edit()
                        .putString("cDM", customDM)
                        .putString("cSDM", customSDM)
                        .putString("cHSDM", customHSDM).apply()
                }
                key == "EDIT" -> {
                    settingsOpen = false
                    editMode = true
                }
                key == "RESET" -> {
                    resetLayout()
                }
                key == "EXIT" -> {
                    try { act.stopService(Intent(act, BluetoothHidService::class.java)) } catch (_: Exception) {}
                    act.finish()
                    return
                }
                key == "VIB" -> {
                    val frac = ((x - rect.left) / rect.width()).coerceIn(0f, 1f)
                    vibrationMs = (frac * 50).toInt().coerceIn(0, 50)
                    prefs.edit().putInt("vib", vibrationMs).apply()
                }
            }
            return
        }
    }

    private fun updateSizeSlider(x: Float) {
        val frac = ((x - editSizeRect.left) / editSizeRect.width()).coerceIn(0f, 1f)
        editSizeValue = 0.5f + frac * 1.5f
        when (editTarget) {
            "SELECT" -> posSelectSize = editSizeValue
            "START" -> posStartSize = editSizeValue
            "BACK" -> posBackSize = editSizeValue
        }
        layoutControls()
    }

    private fun toggleSelectedVisibility() {
        when (editTarget) {
            "SELECT" -> showSelect = !showSelect
            "START" -> showStart = !showStart
            "BACK" -> showBack = !showBack
        }
        layoutControls()
    }

    private fun saveLayout() {
        prefs.edit()
            .putFloat("selX", posSelectX).putFloat("selY", posSelectY).putFloat("selS", posSelectSize)
            .putFloat("stX", posStartX).putFloat("stY", posStartY).putFloat("stS", posStartSize)
            .putFloat("bX", posBackX).putFloat("bY", posBackY).putFloat("bS", posBackSize)
            .putBoolean("showSel", showSelect).putBoolean("showSt", showStart).putBoolean("showB", showBack)
            .apply()
    }

    private fun resetLayout() {
        posSelectX = -1f; posStartX = -1f; posBackX = -1f
        posSelectSize = 1f; posStartSize = 1f; posBackSize = 1f
        showSelect = true; showStart = true; showBack = true
        prefs.edit()
            .putFloat("selX", -1f).putFloat("selY", -1f).putFloat("selS", 1f)
            .putFloat("stX", -1f).putFloat("stY", -1f).putFloat("stS", 1f)
            .putFloat("bX", -1f).putFloat("bY", -1f).putFloat("bS", 1f)
            .putBoolean("showSel", true).putBoolean("showSt", true).putBoolean("showB", true)
            .apply()
        layoutControls()
    }
}
''')

print("Done: files written under", JAVA, "and", RES)