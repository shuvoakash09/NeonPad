package com.neonpad.gamepad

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
