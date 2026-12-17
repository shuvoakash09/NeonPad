package com.neonpad.gamepad

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.bluetooth.BluetoothAdapter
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
import android.view.View
import android.view.Window
import android.view.WindowManager
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Toast
import androidx.core.content.ContextCompat
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat

class MainActivity : Activity() {

    private lateinit var prefs: Prefs
    private lateinit var haptics: Haptics
    private lateinit var gamepad: GamepadView
    private lateinit var editBar: EditBar
    private lateinit var settings: GlassSettings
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
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

        gamepad = GamepadView(this)
        gamepad.haptics = haptics
        gamepad.profile = prefs.loadProfile()
        gamepad.mode = prefs.mode
        gamepad.facingLeft = prefs.facingLeft
        haptics.setIntensity(profile.haptic)
        applyPlayerLabel()

        root = FrameLayout(this)
        root.keepScreenOn = true
        root.setBackgroundColor(Color.BLACK)
        root.addView(gamepad, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        editBar = EditBar(this, gamepad, editHost)
        editBar.visibility = View.GONE
        root.addView(editBar, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL))

        settings = GlassSettings(this, settingsHost)
        settings.blurTarget = gamepad
        root.addView(settings, FrameLayout.LayoutParams(Ui.MATCH, Ui.MATCH))

        gamepad.host = gamepadHost
        setContentView(root)

        ViewCompat.setOnApplyWindowInsetsListener(root) { _, insets ->
            val i = insets.getInsets(WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout())
            gamepad.setSafeInsets(i.left, i.top, i.right, i.bottom)
            editBar.applyInsets(i.left, i.top, i.right, i.bottom)
            settings.applyInsets(i.left, i.top, i.right, i.bottom)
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
        editBar.hide()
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
            settings.isOpen -> settings.hide()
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
        gamepad.setStatus(HidStatus.isConnected)
        if (settings.isOpen) settings.refresh()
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
                val s = BluetoothHidService.instance
                if (s != null) s.resetHid() else startHidService()
                return
            }
            HidState.UNSUPPORTED -> {
                showDlg(
                    builder().setTitle("Bluetooth HID not available")
                        .setMessage(HidStatus.message + "\n\nSome Android Go / custom firmwares disable the Bluetooth HID Device profile. NeonPad cannot work on those devices.")
                        .setPositiveButton("OK", null)
                        .setNeutralButton("Retry") { _, _ ->
                            val s = BluetoothHidService.instance
                            if (s != null) s.resetHid() else startHidService()
                        }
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

    // ------------------------------------------------------------------ macros (DM / SDM / HSDM)

    private fun applyPlayerLabel() {
        gamepad.playerLabel = if (prefs.player == MacroLibrary.CUSTOM) "CUSTOM" else prefs.player
    }

    private fun runMacro(tier: Int) {
        val steps = MacroLibrary.stepsFor(prefs.player, tier, prefs.customSeqs())
        if (steps == null) {
            toast(MacroLibrary.TIER_NAMES[tier] + " is not set - open Settings > Select Player")
            return
        }
        GamepadEngine.runMacro(steps, gamepad.facingLeft)
    }

    private fun sequencesText(): String {
        val code = prefs.player
        val custom = prefs.customSeqs()
        val sb = StringBuilder()
        for (t in 0 until 3) {
            val s = MacroLibrary.sequenceFor(code, t, custom)
            sb.append(MacroLibrary.TIER_NAMES[t]).append("    ")
            sb.append(if (s.isBlank()) "(not set)" else MacroLibrary.pretty(s))
            if (t < 2) sb.append('\n')
        }
        return sb.toString()
    }

    private fun styledEdit(hint: String, text: String): EditText {
        val et = EditText(this)
        et.setHintTextColor(0xFF777777.toInt())
        et.hint = hint
        et.setText(text)
        et.setTextColor(Color.WHITE)
        et.textSize = 13f
        et.inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS
        et.setSingleLine()
        return et
    }

    private fun customMacroDialog() {
        val box = LinearLayout(this)
        box.orientation = LinearLayout.VERTICAL
        box.setPadding(Ui.dp(this, 20f), Ui.dp(this, 4f), Ui.dp(this, 20f), Ui.dp(this, 4f))
        val ets = Array(3) { i -> styledEdit("e.g. " + MacroLibrary.CUSTOM_EXAMPLE, prefs.customSeq(i)) }
        for (i in 0 until 3) {
            box.addView(Ui.label(this, MacroLibrary.TIER_NAMES[i], 12f, Ui.GRAY, true))
            box.addView(ets[i])
        }
        val sv = ScrollView(this)
        sv.addView(box)
        showDlg(
            builder().setTitle("Custom macro")
                .setMessage(
                    "Write it facing right. Directions: U D L R UL UR DL DR (or arrows), motions QCF QCB HCF HCB DP, " +
                        "repeat with x2. Buttons after '+': A B C D. Leave a tier empty to disable it."
                )
                .setView(sv)
                .setPositiveButton("Save") { _, _ ->
                    var ok = true
                    for (i in 0 until 3) {
                        val s = ets[i].text.toString().trim()
                        if (s.isNotEmpty() && MacroLibrary.parse(s) == null) {
                            toast("Invalid " + MacroLibrary.TIER_NAMES[i] + " sequence")
                            ok = false
                        }
                    }
                    if (ok) {
                        for (i in 0 until 3) prefs.setCustomSeq(i, ets[i].text.toString().trim())
                        prefs.player = MacroLibrary.CUSTOM
                        applyPlayerLabel()
                        settings.refresh()
                        toast("Custom macro saved")
                    }
                }
                .setNegativeButton("Cancel", null)
        )
    }

    // ------------------------------------------------------------------ edit mode

    private fun enterEdit(on: Boolean) {
        if (on) {
            settings.hide()
            gamepad.editMode = true
            editBar.bind(null, null)
            editBar.dock(1f)
            editBar.show()
        } else {
            gamepad.editMode = false
            editBar.hide()
            prefs.saveProfile(profile)
        }
    }

    private fun resetLayoutDialog() {
        showDlg(
            builder().setTitle("Reset layout?")
                .setMessage("Resets the positions, sizes and colours of the current controller mode.")
                .setPositiveButton("Reset") { _, _ ->
                    val p = profile
                    if (gamepad.mode == Mode.STANDARD) p.standard = Controls.defaults(Mode.STANDARD)
                    else p.kof = Controls.defaults(Mode.KOF)
                    p.resetGlobals()
                    gamepad.profile = p
                    haptics.setIntensity(p.haptic)
                    prefs.saveProfile(p)
                    settings.refresh()
                    toast("Layout reset")
                }
                .setNegativeButton("Cancel", null)
        )
    }

    // ------------------------------------------------------------------ hosts

    private val gamepadHost = object : GamepadView.Host {
        override fun onLedTap() = onLed()

        override fun onSettingsTap() {
            if (gamepad.editMode) enterEdit(false)
            if (settings.isOpen) settings.hide() else settings.show()
        }

        override fun onMacroPress(tier: Int) = runMacro(tier)

        override fun onFlipPress() {
            prefs.facingLeft = !prefs.facingLeft
            gamepad.facingLeft = prefs.facingLeft
        }

        override fun onSelectionChanged(def: ControlDef?, spec: ControlSpec?) {
            editBar.bind(def, spec)
            if (gamepad.editMode) editBar.dock(spec?.y ?: 1f)
        }

        override fun onLayoutEdited() {
            prefs.saveProfile(profile)
            if (gamepad.editMode) editBar.dock(gamepad.selectedSpec()?.y ?: 1f)
        }
    }

    private val editHost = object : EditBar.Host {
        override fun onEditChanged() {
            prefs.saveProfile(profile)
        }

        override fun onEditDone() {
            enterEdit(false)
        }
    }

    private val settingsHost = object : GlassSettings.Host {
        override fun mode(): Mode = gamepad.mode
        override fun player(): String = prefs.player
        override fun theme(): Int = profile.theme
        override fun haptic(): Int = profile.haptic
        override fun autoConnect(): Boolean = prefs.autoConnect
        override fun inputTester(): Boolean = gamepad.inputTester
        override fun sequencesText(): String = this@MainActivity.sequencesText()

        override fun setMode(m: Mode) {
            prefs.mode = m
            gamepad.mode = m
            GamepadEngine.releaseAll()
        }

        override fun setPlayer(code: String) {
            prefs.player = code
            applyPlayerLabel()
        }

        override fun editCustom() = customMacroDialog()

        override fun setTheme(i: Int) {
            profile.theme = i
            gamepad.applyTheme()
            prefs.saveProfile(profile)
        }

        override fun startEdit() = enterEdit(true)

        override fun setHaptic(v: Int) {
            profile.haptic = v
            haptics.setIntensity(v)
        }

        override fun hapticTest() {
            haptics.setIntensity(profile.haptic)
            haptics.tick()
            prefs.saveProfile(profile)
        }

        override fun resetLayout() = resetLayoutDialog()

        override fun setAutoConnect(b: Boolean) {
            prefs.autoConnect = b
        }

        override fun setInputTester(b: Boolean) {
            gamepad.inputTester = b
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

        override fun exitApp() = confirmExit()
    }
}
