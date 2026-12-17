package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.graphics.RenderEffect
import android.graphics.Shader
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.view.Gravity
import android.view.View
import android.view.animation.OvershootInterpolator
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import kotlin.math.min

/**
 * iPhone-style frosted glass settings modal: 24dp corners, translucent #D9161822 surface,
 * 1dp #33FFFFFF hairline, grabber pill and a spring scale + fade animation.
 */
class GlassSettings(private val ctx: Context, private val host: Host) : FrameLayout(ctx) {

    interface Host {
        fun mode(): Mode
        fun player(): String
        fun theme(): Int
        fun haptic(): Int
        fun autoConnect(): Boolean
        fun inputTester(): Boolean
        fun sequencesText(): String
        fun setMode(m: Mode)
        fun setPlayer(code: String)
        fun editCustom()
        fun setTheme(i: Int)
        fun startEdit()
        fun setHaptic(v: Int)
        fun hapticTest()
        fun resetLayout()
        fun setAutoConnect(b: Boolean)
        fun setInputTester(b: Boolean)
        fun resetHid()
        fun exitApp()
    }

    /** View that gets a real blur while the modal is open (Android 12+). */
    var blurTarget: View? = null

    private val accent = Neon.CYAN
    private val card = LinearLayout(ctx)
    private val scroll = ScrollView(ctx)
    private val col = LinearLayout(ctx)

    private val modeChips = ArrayList<TextView>()
    private val playerChips = ArrayList<TextView>()
    private val themeChips = ArrayList<TextView>()
    private val statusLabel = Ui.label(ctx, "", 11f, MUTED)
    private val seqLabel = Ui.label(ctx, "", 11.5f, 0xCCFFFFFF.toInt())
    private val customChip: TextView
    private val hapticSlider = Slider(ctx, "Vibration", 0f, 100f, accent, {
        if (it < 1f) "Off" else "${it.toInt()}%"
    }, { host.setHaptic(it.toInt()) }, { host.hapticTest() })
    private val autoRow = SwitchRow(ctx, "Auto-Connect on Startup", accent) { host.setAutoConnect(it) }
    private val testerRow = SwitchRow(ctx, "Input Tester", accent) { host.setInputTester(it) }

    init {
        setBackgroundColor(0x99000000.toInt())
        isClickable = true
        setOnClickListener { hide() }
        visibility = View.GONE

        card.orientation = LinearLayout.VERTICAL
        card.background = glass(0xD9161822.toInt(), 0x33FFFFFF, 24f)
        card.isClickable = true
        addView(card, FrameLayout.LayoutParams(Ui.dp(ctx, 480f), Ui.dp(ctx, 300f), Gravity.CENTER))

        // grabber pill
        val grab = View(ctx)
        grab.background = glass(0x55FFFFFF, 0x00000000, 3f)
        val glp = LinearLayout.LayoutParams(Ui.dp(ctx, 40f), Ui.dp(ctx, 5f))
        glp.gravity = Gravity.CENTER_HORIZONTAL
        glp.topMargin = Ui.dp(ctx, 9f)
        glp.bottomMargin = Ui.dp(ctx, 2f)
        card.addView(grab, glp)

        // title row
        val head = LinearLayout(ctx)
        head.orientation = LinearLayout.HORIZONTAL
        head.gravity = Gravity.CENTER_VERTICAL
        head.setPadding(Ui.dp(ctx, 20f), Ui.dp(ctx, 4f), Ui.dp(ctx, 16f), Ui.dp(ctx, 4f))
        head.addView(Ui.label(ctx, "Settings", 19f, Color.WHITE, true), LinearLayout.LayoutParams(0, Ui.WRAP, 1f))
        val done = chip("Done", 13f) { hide() }
        styleChip(done, true, accent)
        head.addView(done, LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        card.addView(head, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        scroll.isVerticalScrollBarEnabled = false
        card.addView(scroll, LinearLayout.LayoutParams(Ui.MATCH, 0, 1f))
        col.orientation = LinearLayout.VERTICAL
        col.setPadding(Ui.dp(ctx, 20f), 0, Ui.dp(ctx, 20f), Ui.dp(ctx, 20f))
        scroll.addView(col, FrameLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        col.addView(statusLabel)

        // 1) Controller mode
        col.addView(section("CONTROLLER MODE"))
        val modeRow = LinearLayout(ctx)
        modeRow.orientation = LinearLayout.HORIZONTAL
        val modeNames = arrayOf("Arcade Fighting", "Standard Gamepad")
        val modes = arrayOf(Mode.KOF, Mode.STANDARD)
        for (i in 0 until 2) {
            val m = modes[i]
            val c = chip(modeNames[i], 13f) {
                host.setMode(m)
                refresh()
            }
            modeChips.add(c)
            modeRow.addView(c, cellParams(1f))
        }
        col.addView(modeRow)

        // 2) Player + custom macro
        col.addView(section("SELECT PLAYER  (loads DM / SDM / HSDM)"))
        val players = MacroLibrary.PLAYERS
        val perRow = 5
        var idx = 0
        while (idx < players.size) {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            for (k in 0 until perRow) {
                if (idx < players.size) {
                    val code = players[idx].code
                    val c = chip(code, 12f) {
                        host.setPlayer(code)
                        refresh()
                    }
                    playerChips.add(c)
                    row.addView(c, cellParams(1f))
                } else {
                    row.addView(View(ctx), LinearLayout.LayoutParams(0, 1, 1f))
                }
                idx++
            }
            col.addView(row)
        }
        customChip = chip("+ Create / Edit Custom Macro", 13f) { host.editCustom() }
        val clp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        clp.topMargin = Ui.dp(ctx, 6f)
        col.addView(customChip, clp)
        seqLabel.setPadding(Ui.dp(ctx, 2f), Ui.dp(ctx, 8f), 0, 0)
        col.addView(seqLabel)

        // 3) Background theme
        col.addView(section("BACKGROUND THEME"))
        var ti = 0
        while (ti < Neon.THEME_NAMES.size) {
            val row = LinearLayout(ctx)
            row.orientation = LinearLayout.HORIZONTAL
            for (k in 0 until 3) {
                if (ti < Neon.THEME_NAMES.size) {
                    val t = ti
                    val c = chip(Neon.THEME_NAMES[t], 12f) {
                        host.setTheme(t)
                        refresh()
                    }
                    themeChips.add(c)
                    row.addView(c, cellParams(1f))
                } else {
                    row.addView(View(ctx), LinearLayout.LayoutParams(0, 1, 1f))
                }
                ti++
            }
            col.addView(row)
        }

        // 4) Edit layout
        col.addView(section("LAYOUT"))
        val edit = chip("Edit Layout", 14f) { host.startEdit() }
        styleChip(edit, false, accent)
        col.addView(edit, LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP))

        // 5) Vibration, reset
        col.addView(section("FEEDBACK"))
        col.addView(hapticSlider.view)
        val reset = chip("Reset Layout", 14f) { host.resetLayout() }
        reset.setTextColor(Neon.GOLD)
        reset.background = glass(0x1AFFA800, 0x66FFA800, 12f)
        val rlp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        rlp.topMargin = Ui.dp(ctx, 12f)
        col.addView(reset, rlp)

        // connection tools
        col.addView(section("BLUETOOTH & TOOLS"))
        col.addView(autoRow.view)
        col.addView(testerRow.view)
        val hid = chip("Reset Bluetooth HID", 13f) { host.resetHid() }
        val hlp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        hlp.topMargin = Ui.dp(ctx, 8f)
        col.addView(hid, hlp)

        // Exit
        val exit = chip("Exit App", 15f) { host.exitApp() }
        exit.setTextColor(Color.WHITE)
        exit.background = glass(0xE6FF2A2A.toInt(), 0x55FFFFFF, 14f)
        val elp = LinearLayout.LayoutParams(Ui.MATCH, Ui.WRAP)
        elp.topMargin = Ui.dp(ctx, 22f)
        col.addView(exit, elp)
    }

    // ------------------------------------------------------------------ helpers

    private fun glass(fill: Int, stroke: Int, radiusDp: Float): GradientDrawable =
        Ui.box(ctx, fill, stroke, radiusDp, 1f)

    private fun section(text: String): TextView {
        val t = Ui.label(ctx, text, 10.5f, MUTED, true)
        t.letterSpacing = 0.06f
        t.setPadding(Ui.dp(ctx, 2f), Ui.dp(ctx, 18f), 0, Ui.dp(ctx, 6f))
        return t
    }

    private fun cellParams(weight: Float): LinearLayout.LayoutParams {
        val lp = LinearLayout.LayoutParams(0, Ui.WRAP, weight)
        lp.setMargins(Ui.dp(ctx, 3f), Ui.dp(ctx, 3f), Ui.dp(ctx, 3f), Ui.dp(ctx, 3f))
        return lp
    }

    private fun chip(text: String, sp: Float, onClick: () -> Unit): TextView {
        val t = Ui.label(ctx, text, sp, 0xF2FFFFFF.toInt(), true)
        t.gravity = Gravity.CENTER
        t.maxLines = 1
        t.setPadding(Ui.dp(ctx, 8f), Ui.dp(ctx, 10f), Ui.dp(ctx, 8f), Ui.dp(ctx, 10f))
        t.background = glass(0x1AFFFFFF, 0x33FFFFFF, 12f)
        t.isClickable = true
        t.setOnClickListener { onClick() }
        return t
    }

    private fun argb(color: Int, a: Float): Int =
        (color and 0x00FFFFFF) or ((a.coerceIn(0f, 1f) * 255f).toInt() shl 24)

    private fun styleChip(t: TextView, on: Boolean, color: Int) {
        if (on) {
            t.setTextColor(Color.BLACK)
            t.background = glass(argb(color, 0.92f), 0x00000000, 12f)
        } else {
            t.setTextColor(0xF2FFFFFF.toInt())
            t.background = glass(0x1AFFFFFF, 0x33FFFFFF, 12f)
        }
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        setPadding(l, t, r, b)
        fitCard()
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        post { fitCard() }
    }

    private fun fitCard() {
        val aw = width - paddingLeft - paddingRight
        val ah = height - paddingTop - paddingBottom
        if (aw <= 0 || ah <= 0) return
        val lp = card.layoutParams as? FrameLayout.LayoutParams ?: return
        val nw = min(Ui.dp(ctx, 520f), (aw * 0.90f).toInt())
        val nh = (ah * 0.92f).toInt()
        if (lp.width != nw || lp.height != nh) {
            lp.width = nw
            lp.height = nh
            card.layoutParams = lp
        }
    }

    /** Re-reads every control from the host. */
    fun refresh() {
        val modes = arrayOf(Mode.KOF, Mode.STANDARD)
        for (i in modeChips.indices) styleChip(modeChips[i], host.mode() == modes[i], accent)
        val cur = host.player()
        for (i in playerChips.indices) styleChip(playerChips[i], MacroLibrary.PLAYERS[i].code == cur, Neon.GOLD)
        styleChip(customChip, cur == MacroLibrary.CUSTOM, Neon.GOLD)
        for (i in themeChips.indices) styleChip(themeChips[i], host.theme() == i, Neon.themePreview(i))
        seqLabel.text = host.sequencesText()
        statusLabel.text = "Bluetooth: " + HidStatus.message
        hapticSlider.set(host.haptic().toFloat())
        autoRow.set(host.autoConnect())
        testerRow.set(host.inputTester())
    }

    // ------------------------------------------------------------------ show / hide (spring animation)

    fun show() {
        refresh()
        fitCard()
        animate().cancel()
        card.animate().cancel()
        visibility = View.VISIBLE
        alpha = 0f
        card.alpha = 0f
        card.scaleX = 0.88f
        card.scaleY = 0.88f
        card.translationY = Ui.dp(ctx, 16f).toFloat()
        animate().alpha(1f).setDuration(200).start()
        card.animate().alpha(1f).scaleX(1f).scaleY(1f).translationY(0f)
            .setDuration(380).setInterpolator(OvershootInterpolator(1.15f)).start()
        blur(true)
    }

    fun hide() {
        if (visibility != View.VISIBLE) return
        blur(false)
        card.animate().cancel()
        card.animate().alpha(0f).scaleX(0.94f).scaleY(0.94f).setDuration(170).start()
        animate().cancel()
        animate().alpha(0f).setDuration(190).withEndAction {
            visibility = View.GONE
            alpha = 1f
        }.start()
    }

    val isOpen: Boolean get() = visibility == View.VISIBLE

    private fun blur(on: Boolean) {
        if (Build.VERSION.SDK_INT < 31) return
        try {
            blurTarget?.setRenderEffect(
                if (on) RenderEffect.createBlurEffect(18f, 18f, Shader.TileMode.CLAMP) else null
            )
        } catch (e: Throwable) {
            // blur is cosmetic only
        }
    }

    companion object {
        private const val MUTED = 0x99FFFFFF.toInt()
    }
}
