package com.neonpad.gamepad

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

    private var editBar: LinearLayout? = null
    private var editSizeSeek: SeekBar? = null
    private var editSizeTxt: TextView? = null
    private var editAlphaSeek: SeekBar? = null
    private var editAlphaTxt: TextView? = null
    private var editHideBtn: TextView? = null
    private var skipSeek = false
    private var modal: FrameLayout? = null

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
                    val dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                        intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    } else {
                        @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE)
                    } ?: return
                    val bonded = try { dev.bondState == BluetoothDevice.BOND_BONDED } catch (_: SecurityException) { false }
                    if (!bonded) { discoveredDevices[dev.address] = dev; refreshBtModalLists() }
                }
                BluetoothDevice.ACTION_BOND_STATE_CHANGED -> {
                    val dev = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
                        intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE, BluetoothDevice::class.java)
                    } else {
                        @Suppress("DEPRECATION") intent.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE)
                    } ?: return
                    val st = intent.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE, BluetoothDevice.BOND_NONE)
                    if (st == BluetoothDevice.BOND_BONDED && dev.address == pendingBondAddr) {
                        pendingBondAddr = null
                        discoveredDevices.remove(dev.address)
                        hid?.connectToDevice(dev)
                        closeModal()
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
        setContentView(root)

        root.setOnApplyWindowInsetsListener { _, ins ->
            var l = 0; var t = 0; var r = 0; var b = 0
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) ins.displayCutout?.let { dc -> l = dc.safeInsetLeft; t = dc.safeInsetTop; r = dc.safeInsetRight; b = dc.safeInsetBottom }
            canvas.setSafeInsets(l, t, r, b); ins
        }
        immersive()
        loadPrefs()
        macro = MacroEngine({ b, h, x, y -> hid?.sendGamepadReport(b, h, x, y, 0) }, { run -> canvas.macroLocked = run })
        checkPermsAndStart()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) { super.onWindowFocusChanged(hasFocus); if (hasFocus) immersive() }
    override fun onDestroy() { unregisterBtReceiver(); macro.stop(); if (bound) { unbindService(conn); bound = false }; super.onDestroy() }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (modal != null) { closeModal(); return }
        if (canvas.editMode) { canvas.cancelEditChanges(); hideEditBar(); return }
        hid?.sendConsumerBack(true)
        canvas.macroHandler.postDelayed({ hid?.sendConsumerBack(false) }, 45L)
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
        canvas.deadzonePct = prefs.getInt("deadzone", 15).coerceIn(5, 35)
        canvas.sensitivityPct = prefs.getInt("sensitivity", 100).coerceIn(50, 150)
        vibPct = prefs.getInt("vibration", 60).coerceIn(0, 100)
        canvas.facingLeft = prefs.getBoolean("facing_left", false)
        gameId = ""
        activeSlot = 0
        syncFighter()
    }

    private fun syncFighter() {
        val spec = MoveCatalog.getGame(gameId)
        val nid = spec?.id ?: ""; canvas.selectedEdition = if (canvas.selectedEdition == nid) "" else nid
        if (spec == null) {
            canvas.activeFighterCode = ""; canvas.showAbcButton = false; canvas.superLabels = listOf(null, null, null); return
        }
        val f = team[activeSlot]
        canvas.activeFighterCode = f; canvas.showAbcButton = spec.hasAbc
        canvas.superLabels = (0..2).map { i -> val lbl = spec.supers.getOrNull(i); if (lbl != null && getMacro(gameId, f, i).isNotBlank()) lbl else null }
    }

    private fun getMacro(gid: String, f: String, slot: Int) = prefs.getString("cm_${gid}_${f}_$slot", null) ?: MoveCatalog.getDefaultMoves(gid, f).getOrElse(slot) { "" }

    override fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int) { hid?.sendGamepadReport(buttons, hat, x, y, 0) }
    override fun onBackButtonChanged(pressed: Boolean) { hid?.sendConsumerBack(pressed); hid?.sendButtons(if (pressed) 0x1002 else 0, 8, 0, 0) }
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
        closeModal()
        discoveredDevices.clear()
        registerBtReceiver()
        hid?.startDiscovery()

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
        val near = btModalNearbyCol ?: return
        val pair = btModalPairedCol ?: return
        near.removeAllViews(); pair.removeAllViews()
        if (discoveredDevices.isEmpty()) {
            near.addView(TextView(this).apply { text = "Scanning for nearby Bluetooth TVs..."; setTextColor(0xFF90A4AE.toInt()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        } else {
            for (d in discoveredDevices.values) {
                val dn = try { d.name ?: "Bluetooth TV" } catch (_: SecurityException) { d.address }
                near.addView(TextView(this).apply {
                    text = "$dn  (${d.address})  • Tap to Pair & Connect"; setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                    background = bg(0x227AD7FF, 0x447AD7FF, 10f)
                    setOnClickListener {
                        pendingBondAddr = d.address
                        try { d.createBond() } catch (_: SecurityException) {}
                    }
                }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
            }
        }
        val paired = hid?.getPairedDevices() ?: emptyList()
        if (paired.isEmpty()) {
            pair.addView(TextView(this).apply { text = "No paired devices yet."; setTextColor(0xFF90A4AE.toInt()); textSize = 12f; setPadding(0, dp(4), 0, dp(6)) })
        } else {
            for (d in paired) {
                val dn = try { d.name ?: d.address } catch (_: SecurityException) { d.address }
                pair.addView(TextView(this).apply {
                    text = "$dn  (${d.address})"; setTextColor(Color.WHITE); textSize = 13f; setPadding(dp(12), dp(9), dp(12), dp(9))
                    background = bg(0x22FFFFFF, 0x33FFFFFF, 10f)
                    setOnClickListener { hid?.connectToDevice(d); closeModal() }
                }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(6) })
            }
        }
    }

    override fun onOpenSettingsModal() {
        closeModal(); val bd = backdrop(); val card = glassCard(540); val sc = ScrollView(this); val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }; sc.addView(col); card.addView(sc)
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
        lateinit var anC: TextView; lateinit var dpC: TextView
        fun refLeft() { val a = canvas.standardLeftType == StandardLeftType.ANALOG; styleChip(anC, a); styleChip(dpC, !a) }
        anC = chip("Analog Joystick") { canvas.standardLeftType = StandardLeftType.ANALOG; prefs.edit().putInt("std_left", 0).apply(); refLeft() }
        dpC = chip("8-Way D-Pad") { canvas.standardLeftType = StandardLeftType.DPAD; prefs.edit().putInt("std_left", 1).apply(); refLeft() }
        lr.addView(anC); lr.addView(dpC); stdSec.addView(lr); refLeft(); col.addView(stdSec)

        buildArcadeUi(arcSec); col.addView(arcSec); refMode()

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

    private fun buildArcadeUi(p: LinearLayout) {
        p.addView(title("Arcade Game / Edition (14)", 14f))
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
            val uq = q.trim().uppercase()
            val spec = MoveCatalog.getGame(gameId)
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
                gameId = g.id
                teamBox.visibility = View.VISIBLE
                for (i in 0..2) { val s = prefs.getString("team_${g.id}_$i", null); team[i] = if (s != null && g.roster.contains(s)) s else g.roster.getOrElse(i % g.roster.size) { g.roster[0] } }
                activeSlot = 0; editTeamSlot = 0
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
        val bar = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; setPadding(dp(12), dp(8), dp(12), dp(8)); background = bg(0xD9161822.toInt(), 0x44FFFFFF, 22f) }
        bar.addView(TextView(this).apply {
            text = "⊞"; textSize = 18f; setPadding(dp(8), dp(4), dp(8), dp(4))
            setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt())
            setOnClickListener { canvas.gridEnabled = !canvas.gridEnabled; setTextColor(if (canvas.gridEnabled) canvas.theme.acc else 0xFF8A96A8.toInt()) }
        })
        val sTxt = TextView(this).apply { text = "100%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(4), 0, dp(6), 0) }
        val sSk = SeekBar(this).apply {
            max = 130; progress = 50
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 50; sTxt.text = "$pct%"; canvas.updateSelectedScale(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editSizeSeek = sSk; editSizeTxt = sTxt
        bar.addView(TextView(this).apply { text = "Size"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(sSk, LinearLayout.LayoutParams(dp(90), -2)); bar.addView(sTxt)

        val aTxt = TextView(this).apply { text = "92%"; setTextColor(Color.WHITE); textSize = 11f; setPadding(dp(4), 0, dp(6), 0) }
        val aSk = SeekBar(this).apply {
            max = 80; progress = 72
            setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
                override fun onProgressChanged(sb: SeekBar?, p: Int, u: Boolean) { if (!skipSeek) { val pct = p + 20; aTxt.text = "$pct%"; canvas.updateSelectedAlpha(pct / 100f) } }
                override fun onStartTrackingTouch(sb: SeekBar?) = Unit; override fun onStopTrackingTouch(sb: SeekBar?) = Unit
            })
        }
        editAlphaSeek = aSk; editAlphaTxt = aTxt
        bar.addView(TextView(this).apply { text = "Alpha"; setTextColor(0xFFB0BEC5.toInt()); textSize = 11f })
        bar.addView(aSk, LinearLayout.LayoutParams(dp(80), -2)); bar.addView(aTxt)

        val hBtn = TextView(this).apply {
            text = "Hide"; setTextColor(Color.WHITE); textSize = 12f; typeface = Typeface.DEFAULT_BOLD
            setPadding(dp(10), dp(6), dp(10), dp(6)); background = bg(0x28FFFFFF, 0x44FFFFFF, 10f)
            setOnClickListener { text = if (canvas.toggleSelectedVisibility()) "Hide" else "Show" }
        }
        editHideBtn = hBtn; bar.addView(hBtn, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = dp(4) })
        bar.addView(iconBtn("↺", 0xFFFFB300.toInt()) { canvas.resetCurrentLayoutDefaults() })
        bar.addView(iconBtn("✕", 0xFFFF3B30.toInt()) { canvas.cancelEditChanges(); hideEditBar() })
        bar.addView(iconBtn("✓", 0xFF00E676.toInt()) { canvas.saveEditChanges(); hideEditBar() })

        root.addView(bar, FrameLayout.LayoutParams(-2, -2).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; topMargin = dp(12) })
        editBar = bar; canvas.getSelectedControl()?.let { onEditSelectionChanged(it) }
    }

    private fun hideEditBar() { editBar?.let { root.removeView(it) }; editBar = null }
    private fun closeModal() {
        hid?.cancelDiscovery()
        unregisterBtReceiver()
        btModalNearbyCol = null; btModalPairedCol = null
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
    private fun iconBtn(s: String, col: Int, oc: () -> Unit) = TextView(this).apply { text = s; setTextColor(col); textSize = 16f; typeface = Typeface.DEFAULT_BOLD; gravity = Gravity.CENTER; setPadding(dp(10), dp(4), dp(10), dp(4)); background = bg(0x22FFFFFF, 0x44FFFFFF, 10f); setOnClickListener { oc() }; layoutParams = LinearLayout.LayoutParams(-2, -2).apply { leftMargin = dp(4) } }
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
