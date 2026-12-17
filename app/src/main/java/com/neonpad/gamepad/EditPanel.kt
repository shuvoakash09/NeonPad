package com.neonpad.gamepad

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
