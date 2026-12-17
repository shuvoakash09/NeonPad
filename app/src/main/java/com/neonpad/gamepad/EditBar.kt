package com.neonpad.gamepad

import android.content.Context
import android.graphics.Color
import android.graphics.drawable.GradientDrawable
import android.view.Gravity
import android.view.View
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.LinearLayout

/**
 * Compact floating iOS-glass bar for Edit Layout: Size slider, Neon colour swatches, Show/Hide toggle, Done.
 * It always docks to the half of the screen opposite to the selected control so it never covers it.
 */
class EditBar(private val ctx: Context, private val gv: GamepadView, private val host: Host) : FrameLayout(ctx) {

    interface Host {
        fun onEditChanged()
        fun onEditDone()
    }

    private val accent = Neon.CYAN
    private val nameLabel = Ui.label(ctx, "Tap a control", 12f, Color.WHITE, true)
    private val sizeSlider = Slider(ctx, "Size", 0.5f, 2.0f, accent, { String.format("%.2fx", it) }, {
        gv.selectedSpec()?.let { s -> s.scale = it }
        gv.refreshSelected()
    }, { host.onEditChanged() })
    private val showRow = SwitchRow(ctx, "Show", accent) {
        gv.selectedSpec()?.visible = it
        gv.refreshSelected()
        host.onEditChanged()
    }
    private val swatches = ArrayList<View>()
    private var curColor = -2
    private var hasSelection = false
    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0

    init {
        background = Ui.box(ctx, 0xD9161822.toInt(), 0x33FFFFFF, 22f, 1f)
        val hs = HorizontalScrollView(ctx)
        hs.isHorizontalScrollBarEnabled = false
        val row = LinearLayout(ctx)
        row.orientation = LinearLayout.HORIZONTAL
        row.gravity = Gravity.CENTER_VERTICAL
        row.setPadding(Ui.dp(ctx, 14f), Ui.dp(ctx, 8f), Ui.dp(ctx, 10f), Ui.dp(ctx, 8f))

        row.addView(nameLabel, LinearLayout.LayoutParams(Ui.dp(ctx, 78f), Ui.WRAP))
        row.addView(sizeSlider.view, LinearLayout.LayoutParams(Ui.dp(ctx, 150f), Ui.WRAP))

        val sp = View(ctx)
        row.addView(sp, LinearLayout.LayoutParams(Ui.dp(ctx, 12f), 1))

        for (i in Neon.SWATCHES.indices) {
            val v = View(ctx)
            val lp = LinearLayout.LayoutParams(Ui.dp(ctx, 24f), Ui.dp(ctx, 24f))
            lp.setMargins(Ui.dp(ctx, 3f), 0, Ui.dp(ctx, 3f), 0)
            v.setOnClickListener { pickColor(i) }
            swatches.add(v)
            row.addView(v, lp)
        }

        val sp2 = View(ctx)
        row.addView(sp2, LinearLayout.LayoutParams(Ui.dp(ctx, 10f), 1))
        row.addView(showRow.view, LinearLayout.LayoutParams(Ui.dp(ctx, 96f), Ui.WRAP))

        val done = Ui.label(ctx, "Done", 13f, Color.BLACK, true)
        done.gravity = Gravity.CENTER
        done.setPadding(Ui.dp(ctx, 16f), Ui.dp(ctx, 9f), Ui.dp(ctx, 16f), Ui.dp(ctx, 9f))
        done.background = Ui.box(ctx, Neon.GREEN, 0x00000000, 14f, 0f)
        done.isClickable = true
        done.setOnClickListener { host.onEditDone() }
        val dlp = LinearLayout.LayoutParams(Ui.WRAP, Ui.WRAP)
        dlp.leftMargin = Ui.dp(ctx, 8f)
        row.addView(done, dlp)

        hs.addView(row, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        addView(hs, FrameLayout.LayoutParams(Ui.WRAP, Ui.WRAP))
        bind(null, null)
    }

    private fun pickColor(i: Int) {
        val s = gv.selectedSpec() ?: return
        s.color = i
        curColor = i
        paintSwatches()
        gv.refreshSelected()
        host.onEditChanged()
    }

    private fun paintSwatches() {
        for (i in swatches.indices) {
            val g = GradientDrawable()
            g.shape = GradientDrawable.OVAL
            g.setColor(Neon.SWATCHES[i])
            val sel = hasSelection && curColor == i
            g.setStroke(Ui.dp(ctx, if (sel) 3f else 1f), if (sel) Color.WHITE else 0x55FFFFFF)
            swatches[i].background = g
            swatches[i].alpha = if (hasSelection) 1f else 0.35f
        }
    }

    /** Called when the selected control changes (null = nothing selected). */
    fun bind(def: ControlDef?, spec: ControlSpec?) {
        hasSelection = def != null && spec != null
        if (def == null || spec == null) {
            nameLabel.text = "Tap a control"
            curColor = -2
            sizeSlider.view.alpha = 0.35f
            showRow.view.alpha = 0.35f
        } else {
            nameLabel.text = def.label
            curColor = spec.color
            sizeSlider.set(spec.scale)
            showRow.set(spec.visible)
            sizeSlider.view.alpha = 1f
            showRow.view.alpha = 1f
        }
        paintSwatches()
    }

    fun applyInsets(l: Int, t: Int, r: Int, b: Int) {
        insL = l
        insT = t
        insR = r
        insB = b
        dock(lastY)
    }

    private var lastY = 1f

    /** Docks to the bottom when the selected control is in the upper half, otherwise to the top. */
    fun dock(yNorm: Float) {
        lastY = yNorm
        val lp = layoutParams as? FrameLayout.LayoutParams ?: return
        val g = Gravity.CENTER_HORIZONTAL or (if (yNorm < 0.5f) Gravity.BOTTOM else Gravity.TOP)
        lp.gravity = g
        lp.setMargins(insL + Ui.dp(ctx, 8f), insT + Ui.dp(ctx, 8f), insR + Ui.dp(ctx, 8f), insB + Ui.dp(ctx, 8f))
        layoutParams = lp
    }

    fun show() {
        visibility = View.VISIBLE
    }

    fun hide() {
        visibility = View.GONE
    }
}
