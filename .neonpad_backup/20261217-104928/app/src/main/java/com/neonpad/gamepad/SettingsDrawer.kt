package com.neonpad.gamepad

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
