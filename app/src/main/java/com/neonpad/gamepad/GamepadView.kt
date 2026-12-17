package com.neonpad.gamepad

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapShader
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.CornerPathEffect
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import android.view.MotionEvent
import android.view.View
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.max

/**
 * One custom view draws and handles every control (cheap on RAM, no allocations while drawing).
 * Visual style: iOS frosted glass (translucent multi-stop fill, top specular highlight, neon glow on touch).
 * Touch: true multi-touch, historical samples are replayed so fast diagonal slides are never skipped.
 */
class GamepadView(context: Context) : View(context) {

    interface Host {
        fun onLedTap()
        fun onSettingsTap()
        fun onMacroPress(tier: Int)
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
        var body: Shader? = null
        var gloss: Shader? = null
        var knob: Shader? = null
        val glossRect = RectF()
    }

    // ------------------------------------------------------------------ public state

    var host: Host? = null
    var haptics: Haptics? = null

    var profile: Profile = Profile()
        set(value) {
            field = value
            selectedId = null
            rebuild()
            buildBackground()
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

    /** Codename of the selected player, shown under DM / SDM / HSDM. */
    var playerLabel: String = "K-99"
        set(value) {
            field = value
            invalidate()
        }

    private var ledOn = false

    fun setStatus(connected: Boolean) {
        ledOn = connected
        invalidate()
    }

    /** Call after the background theme (or colours) changed. */
    fun applyTheme() {
        buildBackground()
        for (c in ctls) shade(c)
        buildFixed()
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

    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0
    private var sl = 0f
    private var st = 0f
    private var sw = 1f
    private var sh = 1f

    private val gearRect = RectF()
    private val ledRect = RectF()
    private var gearBody: Shader? = null
    private var gearGloss: Shader? = null
    private var bgBitmap: Bitmap? = null

    private val bgPaint = Paint()
    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val hi = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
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

    init {
        keepScreenOn = true
    }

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
        buildBackground()
    }

    private fun relayout() {
        sl = insL.toFloat()
        st = insT.toFloat()
        sw = max(1f, (width - insL - insR).toFloat())
        sh = max(1f, (height - insT - insB).toFloat())
        for (c in ctls) place(c)
        val m = 12f * dens
        val gs = 34f * dens
        val top = st + m * 0.6f
        gearRect.set(sl + sw - m - gs, top, sl + sw - m, top + gs)
        val ls = 10f * dens
        val gy = gearRect.centerY()
        ledRect.set(gearRect.left - 14f * dens - ls, gy - ls / 2f, gearRect.left - 14f * dens, gy + ls / 2f)
        buildFixed()
    }

    private fun place(c: Ctl) {
        val base = sh * c.def.size * c.spec.scale
        c.h = base
        c.w = base * c.def.aspect
        c.cx = sl + c.spec.x * sw
        c.cy = st + c.spec.y * sh
        if (c.def.kind == Kind.DPAD) buildCross(c)
        shade(c)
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

    /** Builds the cached glass shaders of one control (position / colour dependent). */
    private fun shade(c: Ctl) {
        val base = colorFor(c)
        val top = c.cy - c.h / 2f
        val bot = c.cy + c.h / 2f
        c.body = LinearGradient(
            0f, top, 0f, bot,
            intArrayOf(argb(Color.WHITE, 0.22f), argb(base, 0.10f), argb(base, 0.24f)),
            floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        val r = c.h / 2f
        if (c.def.kind == Kind.DPAD) {
            c.glossRect.set(c.cx - c.w / 2f, c.cy - c.w / 2f, c.cx + c.w / 2f, c.cy - c.w * 0.08f)
        } else if (c.def.aspect == 1f) {
            c.glossRect.set(c.cx - r * 0.76f, c.cy - r * 0.93f, c.cx + r * 0.76f, c.cy - r * 0.12f)
        } else {
            c.glossRect.set(c.cx - c.w / 2f + c.h * 0.14f, top + c.h * 0.07f, c.cx + c.w / 2f - c.h * 0.14f, c.cy - c.h * 0.02f)
        }
        c.gloss = LinearGradient(0f, c.glossRect.top, 0f, c.glossRect.bottom, 0x55FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP)
        if (c.def.kind == Kind.JOY) {
            val kr = r * 0.30f
            c.knob = RadialGradient(
                -kr * 0.3f, -kr * 0.35f, kr * 1.25f,
                intArrayOf(0xA0FFFFFF.toInt(), argb(base, 0.40f), argb(base, 0.14f)),
                floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
            )
        }
    }

    private fun buildFixed() {
        val g = gearRect
        gearBody = LinearGradient(
            0f, g.top, 0f, g.bottom,
            intArrayOf(0x40FFFFFF, 0x14FFFFFF, 0x26FFFFFF), floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        gearGloss = LinearGradient(0f, g.top, 0f, g.centerY(), 0x55FFFFFF, 0x00FFFFFF, Shader.TileMode.CLAMP)
    }

    // ------------------------------------------------------------------ selection API (edit bar)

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

    private fun lighten(color: Int): Int {
        val r = (color shr 16) and 0xFF
        val g = (color shr 8) and 0xFF
        val b = color and 0xFF
        val nr = r + ((255 - r) * 0.45f).toInt()
        val ng = g + ((255 - g) * 0.45f).toInt()
        val nb = b + ((255 - b) * 0.45f).toInt()
        return (0xFF shl 24) or (nr shl 16) or (ng shl 8) or nb
    }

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

    // ------------------------------------------------------------------ procedural backgrounds

    private fun buildBackground() {
        bgBitmap?.recycle()
        bgBitmap = null
        val w = width
        val h = height
        if (w <= 0 || h <= 0 || profile.theme == 4) return
        val bm = try {
            Bitmap.createBitmap(w, h, Bitmap.Config.RGB_565)
        } catch (t: Throwable) {
            return
        }
        try {
            val c = Canvas(bm)
            when (profile.theme) {
                0 -> bgGrid(c, w.toFloat(), h.toFloat())
                1 -> bgKevlar(c, w.toFloat(), h.toFloat())
                2 -> bgSynth(c, w.toFloat(), h.toFloat())
                else -> bgSteel(c, w.toFloat(), h.toFloat())
            }
            bgBitmap = bm
        } catch (t: Throwable) {
            bm.recycle()
        }
    }

    private fun bgGrid(c: Canvas, w: Float, h: Float) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(0f, 0f, 0f, h, 0xFF02040A.toInt(), 0xFF0B1226.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
        p.shader = null
        p.style = Paint.Style.STROKE
        p.strokeWidth = max(1f, dens * 0.8f)
        val step = 34f * dens
        var i = 0
        var x = 0f
        while (x <= w) {
            p.color = if (i % 4 == 0) 0x3300F0FF else 0x1500F0FF
            c.drawLine(x, 0f, x, h, p)
            x += step
            i++
        }
        i = 0
        var y = 0f
        while (y <= h) {
            p.color = if (i % 4 == 0) 0x3300F0FF else 0x1500F0FF
            c.drawLine(0f, y, w, y, p)
            y += step
            i++
        }
        p.style = Paint.Style.FILL
        p.shader = RadialGradient(w / 2f, h * 1.05f, h * 0.95f, 0x40FF2BD6, 0x00FF2BD6, Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
    }

    private fun bgKevlar(c: Canvas, w: Float, h: Float) {
        val t = max(4, (3f * dens).toInt()) * 2
        val tile = Bitmap.createBitmap(t, t, Bitmap.Config.RGB_565)
        val tc = Canvas(tile)
        val b = t / 2f
        val tp = Paint(Paint.ANTI_ALIAS_FLAG)
        tp.color = 0xFF0B0C0F.toInt()
        tc.drawRect(0f, 0f, t.toFloat(), t.toFloat(), tp)
        val light = intArrayOf(0xFF23262D.toInt(), 0xFF0F1013.toInt())
        val dark = intArrayOf(0xFF0F1013.toInt(), 0xFF1A1C21.toInt())
        for (k in 0 until 4) {
            val bx = (k % 2) * b
            val by = (k / 2) * b
            val diag = (k % 2) == (k / 2)
            val cols = if (diag) light else dark
            tp.shader = LinearGradient(0f, by, 0f, by + b, cols[0], cols[1], Shader.TileMode.CLAMP)
            tc.drawRect(bx, by, bx + b, by + b, tp)
        }
        tp.shader = null
        val p = Paint()
        p.shader = BitmapShader(tile, Shader.TileMode.REPEAT, Shader.TileMode.REPEAT)
        c.drawRect(0f, 0f, w, h, p)
        tile.recycle()
        val v = Paint(Paint.ANTI_ALIAS_FLAG)
        v.shader = RadialGradient(
            w / 2f, h / 2f, max(w, h) * 0.75f, 0x00000000, 0xB0000000.toInt(), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, h, v)
    }

    private fun bgSynth(c: Canvas, w: Float, h: Float) {
        val hz = h * 0.58f
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(
            0f, 0f, 0f, hz,
            intArrayOf(0xFF07000F.toInt(), 0xFF240A45.toInt(), 0xFF8A1E8F.toInt()),
            floatArrayOf(0f, 0.65f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, hz, p)
        p.shader = LinearGradient(0f, hz, 0f, h, 0xFF14002A.toInt(), 0xFF05000A.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, hz, w, h, p)

        // sun with scan-line cuts
        val sr = h * 0.26f
        val scy = hz - sr * 0.35f
        c.save()
        c.clipRect(0f, 0f, w, hz)
        p.shader = LinearGradient(0f, scy - sr, 0f, scy + sr, 0xFFFFC400.toInt(), 0xFFFF2BD6.toInt(), Shader.TileMode.CLAMP)
        c.drawCircle(w / 2f, scy, sr, p)
        p.shader = null
        p.color = 0xFF2A0A4A.toInt()
        for (k in 1..4) {
            val yy = scy + k * sr * 0.17f
            c.drawRect(w / 2f - sr, yy, w / 2f + sr, yy + k * dens * 1.3f, p)
        }
        c.restore()

        // horizon glow
        p.shader = LinearGradient(
            0f, hz - h * 0.05f, 0f, hz + h * 0.03f,
            intArrayOf(0x00FF2BD6, 0x66FF2BD6, 0x00FF2BD6), floatArrayOf(0f, 0.6f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, hz - h * 0.05f, w, hz + h * 0.03f, p)
        p.shader = null

        // perspective grid
        c.save()
        c.clipRect(0f, hz, w, h)
        p.style = Paint.Style.STROKE
        p.strokeWidth = max(1f, dens * 1.1f)
        p.color = 0x99FF2BD6.toInt()
        for (k in 1..10) {
            val f = k / 10f
            val y = hz + (h - hz) * f * f
            c.drawLine(0f, y, w, y, p)
        }
        for (i in -12..12) {
            c.drawLine(w / 2f + i * w * 0.012f, hz, w / 2f + i * w * 0.14f, h, p)
        }
        c.restore()
    }

    private fun bgSteel(c: Canvas, w: Float, h: Float) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(
            0f, 0f, 0f, h,
            intArrayOf(0xFF2B3039.toInt(), 0xFF14181E.toInt(), 0xFF1D222A.toInt()),
            floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP
        )
        c.drawRect(0f, 0f, w, h, p)
        p.shader = null
        p.style = Paint.Style.STROKE
        p.strokeWidth = 1f
        val rnd = java.util.Random(7)
        var y = 0f
        while (y < h) {
            p.color = if (rnd.nextInt(3) == 0) 0x18FFFFFF else 0x12000000
            c.drawLine(0f, y, w, y, p)
            y += 2f
        }
        p.style = Paint.Style.FILL
        val m = 18f * dens
        val rs = 5f * dens
        for (k in 0 until 4) {
            val x = if (k % 2 == 0) m else w - m
            val yy = if (k < 2) m else h - m
            p.shader = RadialGradient(x - rs * 0.3f, yy - rs * 0.3f, rs * 1.3f, 0xFFC9CED6.toInt(), 0xFF3A4048.toInt(), Shader.TileMode.CLAMP)
            c.drawCircle(x, yy, rs, p)
            p.shader = null
            p.style = Paint.Style.STROKE
            p.strokeWidth = max(1f, dens)
            p.color = 0xAA1A1D22.toInt()
            c.drawLine(x - rs * 0.6f, yy + rs * 0.3f, x + rs * 0.6f, yy - rs * 0.3f, p)
            p.style = Paint.Style.FILL
        }
        p.shader = RadialGradient(w / 2f, h / 2f, max(w, h) * 0.8f, 0x00000000, 0x99000000.toInt(), Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, p)
    }

    // ------------------------------------------------------------------ drawing

    override fun onDraw(canvas: Canvas) {
        val bg = bgBitmap
        if (bg != null) canvas.drawBitmap(bg, 0f, 0f, bgPaint) else canvas.drawColor(Color.BLACK)
        for (c in ctls) {
            if (!c.spec.visible && !editMode) continue
            drawControl(canvas, c)
        }
        drawFixed(canvas)
        if (inputTester) drawTester(canvas)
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

    private fun strokeShape(cv: Canvas, circle: Boolean, c: Ctl) {
        val r = c.h / 2f
        if (circle) cv.drawCircle(c.cx, c.cy, r, stroke) else cv.drawRoundRect(rect, r, r, stroke)
    }

    /** Frosted glass body shared by round keys, pills, macro and flip buttons. */
    private fun drawGlassBody(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val circle = c.def.aspect == 1f
        val r = c.h / 2f
        rect.set(c.cx - c.w / 2f, c.cy - c.h / 2f, c.cx + c.w / 2f, c.cy + c.h / 2f)

        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        if (circle) cv.drawCircle(c.cx, c.cy, r, fill) else cv.drawRoundRect(rect, r, r, fill)
        fill.shader = null

        if (c.pressed) {
            fill.color = argb(base, 0.38f * a)
            if (circle) cv.drawCircle(c.cx, c.cy, r, fill) else cv.drawRoundRect(rect, r, r, fill)
        }

        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        if (circle) cv.drawOval(c.glossRect, hi) else cv.drawRoundRect(c.glossRect, c.h * 0.35f, c.h * 0.35f, hi)

        stroke.pathEffect = null
        if (c.pressed) {
            if (circle) glowCircle(cv, c.cx, c.cy, r, base, 1f, 2.2f * dens) else glowRect(cv, rect, r, base, 1f, 2.2f * dens)
        } else {
            stroke.strokeWidth = 5f * dens
            stroke.color = argb(base, 0.07f * a)
            strokeShape(cv, circle, c)
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            strokeShape(cv, circle, c)
        }

        val inset = 1.8f * dens
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.28f * a)
        if (circle) {
            cv.drawCircle(c.cx, c.cy, r - inset, stroke)
        } else {
            rect.inset(inset, inset)
            cv.drawRoundRect(rect, r - inset, r - inset, stroke)
        }
    }

    private fun drawKey(cv: Canvas, c: Ctl, base: Int, a: Float) {
        drawGlassBody(cv, c, base, a)
        val circle = c.def.aspect == 1f
        val textColor = if (c.pressed) Color.WHITE else argb(lighten(base), max(a, 0.85f))
        if (c.def.kind == Kind.MACRO) {
            val len = c.def.label.length
            val size = if (len <= 2) c.h * 0.30f else if (len == 3) c.h * 0.26f else c.h * 0.22f
            drawLabel(cv, c.def.label, c.cx, c.cy - c.h * 0.07f, size, textColor)
            val sub = playerLabel
            val ss = if (sub.length > 4) c.h * 0.11f else c.h * 0.14f
            drawLabel(cv, sub, c.cx, c.cy + c.h * 0.24f, ss, argb(Color.WHITE, 0.60f * max(a, 0.6f)))
        } else {
            val len = c.def.label.length
            val size = if (!circle) c.h * 0.38f else if (len <= 1) c.h * 0.46f else if (len == 2) c.h * 0.36f else c.h * 0.28f
            drawLabel(cv, c.def.label, c.cx, c.cy, size, textColor)
        }
        if (c.spec.turbo && c.def.kind == Kind.BUTTON) {
            drawLabel(cv, "T", c.cx + c.w * 0.32f, c.cy - c.h * 0.30f, c.h * 0.20f, Color.WHITE)
        }
    }

    private fun drawFlip(cv: Canvas, c: Ctl, base: Int, a: Float) {
        drawGlassBody(cv, c, base, a)
        val ax = c.w * 0.24f
        val dy = c.h * 0.13f
        val hd = c.w * 0.09f
        stroke.pathEffect = null
        stroke.strokeWidth = 2f * dens
        val lb = lighten(base)
        stroke.color = argb(lb, if (!facingLeft) 1f else 0.40f * a)
        cv.drawLine(c.cx - ax, c.cy - dy, c.cx + ax, c.cy - dy, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy - hd, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy + hd, stroke)
        stroke.color = argb(lb, if (facingLeft) 1f else 0.40f * a)
        cv.drawLine(c.cx + ax, c.cy + dy, c.cx - ax, c.cy + dy, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy - hd, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy + hd, stroke)
    }

    private fun drawDpad(cv: Canvas, c: Ctl, base: Int, a: Float) {
        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        fill.pathEffect = c.effect
        cv.drawPath(c.path, fill)
        fill.pathEffect = null
        fill.shader = null

        cv.save()
        cv.clipPath(c.path)
        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        cv.drawRect(c.glossRect, hi)
        cv.restore()

        val active = c.dir != 0
        if (active) {
            glowPath(cv, c.path, base, 1f, 2.2f * dens, c.effect)
        } else {
            stroke.pathEffect = c.effect
            stroke.strokeWidth = 5f * dens
            stroke.color = argb(base, 0.07f * a)
            cv.drawPath(c.path, stroke)
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawPath(c.path, stroke)
            stroke.pathEffect = null
        }
        val l = c.w / 2f
        val d = l * 0.68f
        val s = l * 0.16f
        val lb = lighten(base)
        for (i in 0 until 4) {
            val on = (c.dir and DIR4[i]) != 0
            fill.color = argb(lb, if (on) 1f else 0.40f * a)
            tri(cv, c.cx + DX4[i] * d, c.cy + DY4[i] * d, DX4[i], DY4[i], s)
        }
        fill.color = argb(Color.WHITE, 0.22f * a)
        cv.drawCircle(c.cx, c.cy, l * 0.09f, fill)
    }

    private fun drawJoy(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.w / 2f
        fill.shader = c.body
        fill.alpha = (a * 255f).toInt()
        cv.drawCircle(c.cx, c.cy, r, fill)
        fill.shader = null
        hi.shader = c.gloss
        hi.alpha = (a * 255f).toInt()
        cv.drawOval(c.glossRect, hi)

        val touched = c.pointer != -1
        if (touched) {
            glowCircle(cv, c.cx, c.cy, r, base, 1f, 2.4f * dens)
        } else {
            stroke.pathEffect = null
            stroke.strokeWidth = 6f * dens
            stroke.color = argb(base, 0.07f * a)
            cv.drawCircle(c.cx, c.cy, r, stroke)
            stroke.strokeWidth = 1.4f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawCircle(c.cx, c.cy, r, stroke)
        }
        stroke.pathEffect = null
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.24f * a)
        cv.drawCircle(c.cx, c.cy, r - 2f * dens, stroke)
        stroke.color = argb(base, 0.30f * a)
        cv.drawCircle(c.cx, c.cy, r * 0.62f, stroke)
        val dz = (profile.deadzone / max(0.5f, profile.sensitivity)) * r
        stroke.color = argb(Color.WHITE, 0.14f * a)
        cv.drawCircle(c.cx, c.cy, max(dz, 3f * dens), stroke)

        val lb = lighten(base)
        for (i in 0 until 8) {
            val on = c.dir == JBIT[i]
            fill.color = argb(lb, if (on) 1f else 0.40f * a)
            cv.drawCircle(c.cx + JX[i] * r * 0.82f, c.cy + JY[i] * r * 0.82f, r * (if (on) 0.06f else 0.035f), fill)
        }

        // glass knob (drawn in local coordinates around the finger position)
        val kr = r * 0.30f
        cv.save()
        cv.translate(c.cx + c.kx, c.cy + c.ky)
        fill.shader = c.knob
        fill.alpha = (max(a, 0.5f) * 255f).toInt()
        cv.drawCircle(0f, 0f, kr, fill)
        fill.shader = null
        if (touched) {
            glowCircle(cv, 0f, 0f, kr, base, 1f, 2f * dens)
        } else {
            stroke.strokeWidth = 1.3f * dens
            stroke.color = argb(base, 0.60f * a)
            cv.drawCircle(0f, 0f, kr, stroke)
        }
        stroke.strokeWidth = dens
        stroke.color = argb(Color.WHITE, 0.30f * a)
        cv.drawCircle(0f, 0f, kr - 1.6f * dens, stroke)
        rect.set(-kr * 0.55f, -kr * 0.92f, kr * 0.55f, -kr * 0.28f)
        fill.color = 0x55FFFFFF
        cv.drawOval(rect, fill)
        cv.restore()
    }

    private fun drawFixed(cv: Canvas) {
        val col = Neon.themePrimary(profile.theme)

        // glass settings chip with a gear icon
        val gx = gearRect.centerX()
        val gy = gearRect.centerY()
        val gr = gearRect.width() / 2f
        fill.shader = gearBody
        fill.alpha = 255
        cv.drawCircle(gx, gy, gr, fill)
        fill.shader = null
        hi.shader = gearGloss
        hi.alpha = 255
        rect.set(gx - gr * 0.76f, gy - gr * 0.93f, gx + gr * 0.76f, gy - gr * 0.12f)
        cv.drawOval(rect, hi)
        stroke.pathEffect = null
        stroke.strokeWidth = dens
        stroke.color = 0x4DFFFFFF
        cv.drawCircle(gx, gy, gr - dens * 0.5f, stroke)
        stroke.color = argb(col, 0.55f)
        stroke.strokeWidth = dens * 0.8f
        cv.drawCircle(gx, gy, gr - dens * 2.2f, stroke)
        stroke.color = 0xEEFFFFFF.toInt()
        stroke.strokeWidth = 1.8f * dens
        cv.drawCircle(gx, gy, gr * 0.30f, stroke)
        stroke.strokeWidth = 3.2f * dens
        for (i in 0 until 8) {
            cv.drawLine(
                gx + JX[i] * gr * 0.44f, gy + JY[i] * gr * 0.44f,
                gx + JX[i] * gr * 0.60f, gy + JY[i] * gr * 0.60f, stroke
            )
        }

        // tiny Bluetooth status LED
        val lc = if (ledOn) 0xFF00FF66.toInt() else 0xFFFF2255.toInt()
        val lx = ledRect.centerX()
        val ly = ledRect.centerY()
        val lr = ledRect.width() / 2f
        fill.color = lc
        cv.drawCircle(lx, ly, lr, fill)
        glowCircle(cv, lx, ly, lr, lc, 0.9f, 0.8f * dens)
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
        val y = st + sh * 0.30f
        rect.set(x - pw / 2f, y - ph / 2f, x + pw / 2f, y + ph / 2f)
        fill.shader = null
        fill.color = 0xD9161822.toInt()
        cv.drawRoundRect(rect, 14f * dens, 14f * dens, fill)
        stroke.pathEffect = null
        stroke.color = 0x33FFFFFF
        stroke.strokeWidth = dens
        cv.drawRoundRect(rect, 14f * dens, 14f * dens, stroke)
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
        if (inRect(gearRect, x, y, 8f * dens)) return FIX_GEAR
        if (inRect(ledRect, x, y, 10f * dens)) return FIX_LED
        return 0
    }

    private fun fire(f: Int) {
        when (f) {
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
            Kind.MACRO -> {
                c.pressed = true
                haptics?.tick()
                host?.onMacroPress(c.def.mask)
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
            Kind.MACRO, Kind.FLIP -> c.pressed = false
        }
        invalidate()
    }

    private fun cancelAll() {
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
        bgBitmap?.recycle()
        bgBitmap = null
        super.onDetachedFromWindow()
    }

    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        if (bgBitmap == null) buildBackground()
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
