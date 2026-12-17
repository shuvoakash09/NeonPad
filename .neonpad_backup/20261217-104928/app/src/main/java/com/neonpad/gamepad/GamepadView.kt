package com.neonpad.gamepad

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.CornerPathEffect
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.view.MotionEvent
import android.view.View
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.max

/**
 * One custom view draws and handles every control (cheap on RAM, zero allocations while drawing).
 * Touch handling: true multi-touch, historical samples are replayed so fast diagonal slides are never
 * skipped, and buttons/joystick react on ACTION_DOWN / ACTION_UP with no gesture delay.
 */
class GamepadView(context: Context) : View(context) {

    interface Host {
        fun onBackTap()
        fun onLedTap()
        fun onSettingsTap()
        fun onHsdmPress()
        fun onHsdmLongPress()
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
    }

    // ------------------------------------------------------------------ public state

    var host: Host? = null
    var haptics: Haptics? = null

    var profile: Profile = Profile()
        set(value) {
            field = value
            selectedId = null
            rebuild()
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

    var hsdmLabel: String = "K9999"
        set(value) {
            field = value
            invalidate()
        }

    private var ledOn = false
    private var statusText = ""

    fun setStatus(connected: Boolean, text: String) {
        ledOn = connected
        statusText = text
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

    private var longCtl: Ctl? = null
    private val longPress = Runnable {
        val c = longCtl
        if (c != null && c.pointer != -1) {
            longCtl = null
            host?.onHsdmLongPress()
        }
    }

    private var insL = 0
    private var insT = 0
    private var insR = 0
    private var insB = 0
    private var sl = 0f
    private var st = 0f
    private var sw = 1f
    private var sh = 1f

    private val backRect = RectF()
    private val gearRect = RectF()
    private val ledRect = RectF()

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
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
    }

    private fun relayout() {
        sl = insL.toFloat()
        st = insT.toFloat()
        sw = max(1f, (width - insL - insR).toFloat())
        sh = max(1f, (height - insT - insB).toFloat())
        for (c in ctls) place(c)
        val m = 8f * dens
        val top = st + 5f * dens
        backRect.set(sl + m, top + dens, sl + m + 64f * dens, top + dens + 34f * dens)
        val gs = 38f * dens
        gearRect.set(sl + sw - m - gs, top, sl + sw - m, top + gs)
        val ls = 26f * dens
        ledRect.set(gearRect.left - 10f * dens - ls, top + (gs - ls) / 2f, gearRect.left - 10f * dens, top + (gs + ls) / 2f)
    }

    private fun place(c: Ctl) {
        val base = sh * c.def.size * c.spec.scale
        c.h = base
        c.w = base * c.def.aspect
        c.cx = sl + c.spec.x * sw
        c.cy = st + c.spec.y * sh
        if (c.def.kind == Kind.DPAD) buildCross(c)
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

    // ------------------------------------------------------------------ selection API (edit panel)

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

    // ------------------------------------------------------------------ drawing

    override fun onDraw(canvas: Canvas) {
        canvas.drawColor(Color.BLACK)
        for (c in ctls) {
            if (!c.spec.visible && !editMode) continue
            drawControl(canvas, c)
        }
        drawFixed(canvas)
        if (inputTester) drawTester(canvas)
        if (editMode) {
            txt.textSize = 11f * dens
            txt.color = 0xFF888888.toInt()
            canvas.drawText("EDIT MODE  -  drag to move, tap to select (dashed = hidden)", sl + sw / 2f, st + sh - 10f * dens, txt)
        }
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

    private fun drawKey(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val circle = c.def.aspect == 1f
        val r = c.h / 2f
        fill.pathEffect = null
        fill.color = argb(base, if (c.pressed) a * 0.55f else a * 0.10f)
        if (circle) {
            cv.drawCircle(c.cx, c.cy, r, fill)
            glowCircle(cv, c.cx, c.cy, r, base, a, 2.2f * dens)
        } else {
            rect.set(c.cx - c.w / 2f, c.cy - c.h / 2f, c.cx + c.w / 2f, c.cy + c.h / 2f)
            cv.drawRoundRect(rect, r, r, fill)
            glowRect(cv, rect, r, base, a, 2.2f * dens)
        }
        val textColor = if (c.pressed) Color.WHITE else argb(base, max(a, 0.75f))
        if (c.def.kind == Kind.HSDM) {
            drawLabel(cv, "HSDM", c.cx, c.cy - c.h * 0.08f, c.h * 0.26f, textColor)
            val sub = hsdmLabel
            val size = if (sub.length > 8) c.h * 0.11f else c.h * 0.14f
            drawLabel(cv, sub, c.cx, c.cy + c.h * 0.23f, size, argb(base, max(a, 0.6f)))
        } else {
            val len = c.def.label.length
            val size = if (!circle) c.h * 0.38f else if (len <= 1) c.h * 0.46f else if (len == 2) c.h * 0.36f else c.h * 0.28f
            drawLabel(cv, c.def.label, c.cx, c.cy, size, textColor)
        }
        if (c.spec.turbo && c.def.kind == Kind.BUTTON) {
            drawLabel(cv, "T", c.cx + c.w * 0.32f, c.cy - c.h * 0.30f, c.h * 0.20f, Color.WHITE)
        }
    }

    private fun drawDpad(cv: Canvas, c: Ctl, base: Int, a: Float) {
        fill.color = argb(base, a * 0.08f)
        fill.pathEffect = c.effect
        cv.drawPath(c.path, fill)
        fill.pathEffect = null
        glowPath(cv, c.path, base, a, 2.2f * dens, c.effect)
        val l = c.w / 2f
        val d = l * 0.68f
        val s = l * 0.16f
        for (i in 0 until 4) {
            val on = (c.dir and DIR4[i]) != 0
            fill.color = argb(base, if (on) 1f else a * 0.45f)
            tri(cv, c.cx + DX4[i] * d, c.cy + DY4[i] * d, DX4[i], DY4[i], s)
        }
        fill.color = argb(base, a * 0.30f)
        cv.drawCircle(c.cx, c.cy, l * 0.09f, fill)
    }

    private fun drawJoy(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.w / 2f
        fill.pathEffect = null
        fill.color = argb(base, a * 0.05f)
        cv.drawCircle(c.cx, c.cy, r, fill)
        glowCircle(cv, c.cx, c.cy, r, base, a, 2.4f * dens)
        stroke.pathEffect = null
        stroke.strokeWidth = 1.2f * dens
        stroke.color = argb(base, a * 0.35f)
        cv.drawCircle(c.cx, c.cy, r * 0.62f, stroke)
        val dz = (profile.deadzone / max(0.5f, profile.sensitivity)) * r
        stroke.color = argb(base, a * 0.25f)
        cv.drawCircle(c.cx, c.cy, max(dz, 3f * dens), stroke)
        for (i in 0 until 8) {
            val on = c.dir == JBIT[i]
            fill.color = argb(base, if (on) 1f else a * 0.45f)
            cv.drawCircle(c.cx + JX[i] * r * 0.82f, c.cy + JY[i] * r * 0.82f, r * (if (on) 0.06f else 0.035f), fill)
        }
        val kr = r * 0.30f
        fill.color = argb(base, if (c.pointer != -1) a * 0.55f else a * 0.18f)
        cv.drawCircle(c.cx + c.kx, c.cy + c.ky, kr, fill)
        glowCircle(cv, c.cx + c.kx, c.cy + c.ky, kr, base, a, 2f * dens)
    }

    private fun drawFlip(cv: Canvas, c: Ctl, base: Int, a: Float) {
        val r = c.h / 2f
        fill.pathEffect = null
        fill.color = argb(base, if (c.pressed) a * 0.55f else a * 0.10f)
        cv.drawCircle(c.cx, c.cy, r, fill)
        glowCircle(cv, c.cx, c.cy, r, base, a, 2.2f * dens)
        val ax = c.w * 0.24f
        val dy = c.h * 0.13f
        val hd = c.w * 0.09f
        stroke.pathEffect = null
        stroke.strokeWidth = 2f * dens
        // top arrow  ->  (facing right)
        stroke.color = argb(base, if (!facingLeft) 1f else a * 0.4f)
        cv.drawLine(c.cx - ax, c.cy - dy, c.cx + ax, c.cy - dy, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy - hd, stroke)
        cv.drawLine(c.cx + ax, c.cy - dy, c.cx + ax - hd, c.cy - dy + hd, stroke)
        // bottom arrow  <-  (facing left)
        stroke.color = argb(base, if (facingLeft) 1f else a * 0.4f)
        cv.drawLine(c.cx + ax, c.cy + dy, c.cx - ax, c.cy + dy, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy - hd, stroke)
        cv.drawLine(c.cx - ax, c.cy + dy, c.cx - ax + hd, c.cy + dy + hd, stroke)
    }

    private fun drawFixed(cv: Canvas) {
        val col = Neon.themePrimary(profile.theme)
        // BACK
        val br = backRect.height() / 2f
        fill.pathEffect = null
        fill.color = argb(col, 0.08f)
        cv.drawRoundRect(backRect, br, br, fill)
        glowRect(cv, backRect, br, col, 0.9f, 1.6f * dens)
        drawLabel(cv, "BACK", backRect.centerX(), backRect.centerY(), backRect.height() * 0.38f, argb(col, 1f))

        // GEAR
        val gx = gearRect.centerX()
        val gy = gearRect.centerY()
        val gr = gearRect.width() / 2f
        stroke.pathEffect = null
        stroke.color = argb(col, 1f)
        stroke.strokeWidth = 2f * dens
        cv.drawCircle(gx, gy, gr * 0.52f, stroke)
        cv.drawCircle(gx, gy, gr * 0.20f, stroke)
        stroke.strokeWidth = 3.4f * dens
        for (i in 0 until 8) {
            cv.drawLine(gx + JX[i] * gr * 0.62f, gy + JY[i] * gr * 0.62f, gx + JX[i] * gr * 0.86f, gy + JY[i] * gr * 0.86f, stroke)
        }

        // LED + status text
        val lc = if (ledOn) 0xFF00FF66.toInt() else 0xFFFF2255.toInt()
        val lx = ledRect.centerX()
        val ly = ledRect.centerY()
        val lr = ledRect.width() / 2f
        fill.color = lc
        cv.drawCircle(lx, ly, lr * 0.55f, fill)
        glowCircle(cv, lx, ly, lr * 0.8f, lc, 0.9f, 1.4f * dens)
        txt.textSize = 10.5f * dens
        txt.color = 0xFFB8B8B8.toInt()
        txt.textAlign = Paint.Align.RIGHT
        cv.drawText(statusText, ledRect.left - 8f * dens, ly - (txt.ascent() + txt.descent()) / 2f, txt)
        txt.textAlign = Paint.Align.CENTER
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
        val y = st + sh * 0.40f
        rect.set(x - pw / 2f, y - ph / 2f, x + pw / 2f, y + ph / 2f)
        fill.color = 0xE6000000.toInt()
        cv.drawRoundRect(rect, 10f * dens, 10f * dens, fill)
        stroke.pathEffect = null
        stroke.color = 0xFF00F0FF.toInt()
        stroke.strokeWidth = 1.2f * dens
        cv.drawRoundRect(rect, 10f * dens, 10f * dens, stroke)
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
        val pad = 6f * dens
        if (inRect(gearRect, x, y, pad)) return FIX_GEAR
        if (inRect(ledRect, x, y, pad + 4f * dens)) return FIX_LED
        if (inRect(backRect, x, y, pad)) return FIX_BACK
        return 0
    }

    private fun fire(f: Int) {
        when (f) {
            FIX_BACK -> host?.onBackTap()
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
            Kind.HSDM -> {
                c.pressed = true
                haptics?.tick()
                host?.onHsdmPress()
                longCtl = c
                removeCallbacks(longPress)
                postDelayed(longPress, 550)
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
            Kind.HSDM -> {
                c.pressed = false
                removeCallbacks(longPress)
                longCtl = null
            }
            Kind.FLIP -> c.pressed = false
        }
        invalidate()
    }

    private fun cancelAll() {
        removeCallbacks(longPress)
        longCtl = null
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
        super.onDetachedFromWindow()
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
        private const val FIX_BACK = 1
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
