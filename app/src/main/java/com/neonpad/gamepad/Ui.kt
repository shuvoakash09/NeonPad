package com.neonpad.gamepad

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
