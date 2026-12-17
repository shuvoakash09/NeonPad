package com.neonpad.gamepad

import android.content.Context
import android.graphics.*
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.util.AttributeSet
import android.view.MotionEvent
import android.view.View
import kotlin.math.*

enum class ControllerMode { ARCADE, STANDARD }
enum class StandardLeftType { ANALOG, DPAD }

enum class GamepadTheme(val title: String, val bg1: Int, val bg2: Int, val acc: Int, val accSoft: Int, val fill: Int, val stroke: Int, val txt: Int) {
    DUALSENSE("DualSense Midnight", 0xFF090D16.toInt(), 0xFF05070C.toInt(), 0xFF7AD7FF.toInt(), 0x447AD7FF, 0xCC161E2E.toInt(), 0x66D9ECFF, 0xFFF2F7FF.toInt()),
    BACKBONE("Backbone Glass", 0xFF121318.toInt(), 0xFF1C1E26.toInt(), 0xFFE5EAF2.toInt(), 0x44FFFFFF, 0xCC22252F.toInt(), 0x66FFFFFF, 0xFFFFFFFF.toInt()),
    RAZER("Razer Chroma Carbon", 0xFF0B0E0C.toInt(), 0xFF060807.toInt(), 0xFF00E676.toInt(), 0x4400E676, 0xCC111914.toInt(), 0x6600E676, 0xFFE8FFF2.toInt()),
    NEOGEO("Neo-Geo Arcade Cabinet", 0xFF14151A.toInt(), 0xFF0C0D10.toInt(), 0xFFFFB300.toInt(), 0x44FF3D47, 0xCC1E1A1C.toInt(), 0x77FFB300, 0xFFFFF4DC.toInt()),
    AMOLED("Pure AMOLED Stealth", 0xFF000000.toInt(), 0xFF000000.toInt(), 0xFF90CAF9.toInt(), 0x3390CAF9, 0xBB0A0E16.toInt(), 0x44B3E5FC, 0xFFE6F2FF.toInt())
}

data class ControlConfig(val id: String, var cx: Float, var cy: Float, var scale: Float = 1f, var alpha: Float = 0.92f, var visible: Boolean = true, val rDp: Float = 30f, val isStick: Boolean = false, val isPill: Boolean = false)

class GamepadCanvasView @JvmOverloads constructor(context: Context, attrs: AttributeSet? = null) : View(context, attrs) {
    interface Listener {
        fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int)
        fun onBackButtonChanged(pressed: Boolean)
        fun onTriggerMacro(slotIndex: Int)
        fun onOpenBluetoothModal()
        fun onOpenSettingsModal()
        fun onTeamCycleTapped()
        fun onFlipDirectionTapped()
        fun onEditSelectionChanged(ctrl: ControlConfig)
        fun onHapticTap()
    }

    var listener: Listener? = null
    val macroHandler = Handler(Looper.getMainLooper())
    var mode = ControllerMode.ARCADE
        set(v) { field = v; btnPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; loadLayout(); updatePods(); invalidate() }
    var standardLeftType = StandardLeftType.ANALOG
        set(v) { field = v; stickPid = -1; sx = 0f; sy = 0f; invalidate() }
    var theme = GamepadTheme.DUALSENSE
        set(v) { field = v; invalidate() }
    var btState = BluetoothHidService.ConnState.DISCONNECTED
        set(v) { field = v; invalidate() }
    var facingLeft = false
        set(v) { field = v; invalidate() }
    var activeFighterCode = "KYO"
        set(v) { field = v; invalidate() }
    var superLabels: List<String?> = listOf("DM", "SDM", "HSDM")
        set(v) { field = v; invalidate() }
    var showAbcButton = true
        set(v) { field = v; invalidate() }
    var deadzonePct = 15
    var sensitivityPct = 100
    var macroLocked = false
        set(v) { field = v; if (v) { stickPid = -1; sx = 0f; sy = 0f }; invalidate() }
    var editMode = false
        set(v) {
            field = v
            if (v) {
                snap = controls.mapValues { it.value.copy() }
                if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
                selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }
            }
            invalidate()
        }
    var gridEnabled = false
        set(v) { field = v; invalidate() }

    private var sL = 0f; private var sT = 0f; private var sR = 0f; private var sB = 0f
    private val prefs = context.getSharedPreferences(BluetoothHidService.PREFS_NAME, Context.MODE_PRIVATE)
    private val controls = linkedMapOf<String, ControlConfig>()
    private var snap: Map<String, ControlConfig> = emptyMap()
    private var selId: String? = null
    private val btnPtrs = mutableMapOf<Int, String>()
    private var stickPid = -1; private var sx = 0f; private var sy = 0f
    private var dragPid = -1; private var dragOx = 0f; private var dragOy = 0f
    private var lastB = 0; private var lastH = 8; private var lastX = 0; private var lastY = 0
    private var pulse = 0f
    private val ticker = object : Runnable {
        override fun run() {
            if (btState != BluetoothHidService.ConnState.DISCONNECTED) { pulse = (pulse + 0.05f) % 1f; invalidate() }
            macroHandler.postDelayed(this, 45L)
        }
    }

    private val podBt = RectF(); private val podFlip = RectF(); private val podTeam = RectF(); private val podSet = RectF()
    private val podPtrs = mutableMapOf<Int, String>()
    private val pFill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val pStrk = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val pTxt = Paint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; typeface = Typeface.DEFAULT_BOLD }
    private val pDash = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; pathEffect = DashPathEffect(floatArrayOf(12f, 10f), 0f) }
    private val path = Path(); private val rf = RectF()

    init { isFocusable = true; keepScreenOn = true; loadLayout(); macroHandler.post(ticker) }
    override fun onDetachedFromWindow() { macroHandler.removeCallbacks(ticker); super.onDetachedFromWindow() }

    fun setSafeInsets(l: Int, t: Int, r: Int, b: Int) { sL = l.toFloat(); sT = t.toFloat(); sR = r.toFloat(); sB = b.toFloat(); updatePods(); invalidate() }
    fun getSelectedControl() = selId?.let { controls[it] }
    fun updateSelectedScale(sc: Float) { selId?.let { controls[it]?.let { c -> c.scale = sc.coerceIn(0.5f, 1.8f); invalidate() } } }
    fun updateSelectedAlpha(al: Float) { selId?.let { controls[it]?.let { c -> c.alpha = al.coerceIn(0.2f, 1f); invalidate() } } }
    fun toggleSelectedVisibility(): Boolean { val c = selId?.let { controls[it] } ?: return true; c.visible = !c.visible; invalidate(); return c.visible }
    fun cancelEditChanges() { controls.clear(); snap.forEach { (k, v) -> controls[k] = v.copy() }; editMode = false }

    fun resetCurrentLayoutDefaults() {
        val px = prefix(); val ed = prefs.edit()
        defaults(mode).keys.forEach { ed.remove("$px${it}_cx").remove("$px${it}_cy").remove("$px${it}_sc").remove("$px${it}_al").remove("$px${it}_vis") }
        ed.apply(); loadLayout(); selId?.let { controls[it]?.let { c -> listener?.onEditSelectionChanged(c) } }; invalidate()
    }

    fun saveEditChanges() {
        val px = prefix(); val ed = prefs.edit()
        controls.forEach { (id, c) -> ed.putFloat("$px${id}_cx", c.cx).putFloat("$px${id}_cy", c.cy).putFloat("$px${id}_sc", c.scale).putFloat("$px${id}_al", c.alpha).putBoolean("$px${id}_vis", c.visible) }
        ed.apply(); editMode = false
    }

    private fun prefix() = if (mode == ControllerMode.ARCADE) "ly_arc_" else "ly_std_"
    private fun loadLayout() {
        controls.clear(); val px = prefix()
        defaults(mode).forEach { (id, d) ->
            controls[id] = ControlConfig(id, prefs.getFloat("$px${id}_cx", d.cx), prefs.getFloat("$px${id}_cy", d.cy),
                prefs.getFloat("$px${id}_sc", d.scale), prefs.getFloat("$px${id}_al", d.alpha), prefs.getBoolean("$px${id}_vis", d.visible), d.rDp, d.isStick, d.isPill)
        }
        if (selId == null || !controls.containsKey(selId)) selId = controls.keys.firstOrNull()
    }

    private fun defaults(m: ControllerMode): Map<String, ControlConfig> = if (m == ControllerMode.ARCADE) linkedMapOf(
        "JOY" to ControlConfig("JOY", .17f, .62f, 1f, .94f, true, 66f, true),
        "SELECT" to ControlConfig("SELECT", .42f, .86f, 1f, .92f, true, 24f),
        "BACK" to ControlConfig("BACK", .50f, .86f, 1f, .92f, true, 23f),
        "START" to ControlConfig("START", .58f, .86f, 1f, .92f, true, 24f),
        "A" to ControlConfig("A", .70f, .73f, 1f, .95f, true, 30f),
        "B" to ControlConfig("B", .80f, .66f, 1f, .95f, true, 30f),
        "C" to ControlConfig("C", .74f, .50f, 1f, .95f, true, 30f),
        "D" to ControlConfig("D", .85f, .44f, 1f, .95f, true, 30f),
        "AB" to ControlConfig("AB", .93f, .76f, 1f, .90f, true, 24f),
        "BC" to ControlConfig("BC", .94f, .58f, 1f, .90f, true, 24f),
        "CD" to ControlConfig("CD", .93f, .36f, 1f, .90f, true, 24f),
        "ABC" to ControlConfig("ABC", .62f, .54f, 1f, .90f, true, 24f),
        "SP1" to ControlConfig("SP1", .61f, .32f, 1f, .94f, true, 26f, false, true),
        "SP2" to ControlConfig("SP2", .73f, .28f, 1f, .94f, true, 26f, false, true),
        "SP3" to ControlConfig("SP3", .86f, .24f, 1f, .94f, true, 26f, false, true)
    ) else linkedMapOf(
        "JOY" to ControlConfig("JOY", .18f, .61f, 1f, .94f, true, 66f, true),
        "SELECT" to ControlConfig("SELECT", .41f, .84f, 1f, .92f, true, 24f),
        "BACK" to ControlConfig("BACK", .50f, .84f, 1f, .92f, true, 23f),
        "START" to ControlConfig("START", .59f, .84f, 1f, .92f, true, 24f),
        "A" to ControlConfig("A", .82f, .76f, 1f, .95f, true, 30f),
        "B" to ControlConfig("B", .91f, .61f, 1f, .95f, true, 30f),
        "X" to ControlConfig("X", .73f, .61f, 1f, .95f, true, 30f),
        "Y" to ControlConfig("Y", .82f, .46f, 1f, .95f, true, 30f),
        "L1" to ControlConfig("L1", .14f, .28f, 1f, .90f, true, 27f, false, true),
        "L2" to ControlConfig("L2", .27f, .25f, 1f, .90f, true, 27f, false, true),
        "R1" to ControlConfig("R1", .86f, .28f, 1f, .90f, true, 27f, false, true),
        "R2" to ControlConfig("R2", .73f, .25f, 1f, .90f, true, 27f, false, true)
    )

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh); updatePods()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && w > 0 && h > 0) {
            val e = dp(52f).roundToInt()
            systemGestureExclusionRects = listOf(Rect(0, 0, e, h), Rect(w - e, 0, w, h))
        }
    }

    private fun updatePods() {
        val w = width.toFloat(); if (w <= 0f) return
        val r = dp(20f); val cy = sT + dp(14f) + r; val ls = sL + dp(16f); val re = w - sR - dp(16f)
        podBt.set(ls, cy - r, ls + 2 * r, cy + r)
        podSet.set(re - 2 * r, cy - r, re, cy + r)
        if (mode == ControllerMode.ARCADE) {
            val g = dp(10f); val pw = dp(86f); val tr = podSet.left - g
            podTeam.set(tr - pw, cy - r, tr, cy + r)
            val fr = podTeam.left - g
            podFlip.set(fr - 2 * r, cy - r, fr, cy + r)
        } else { podTeam.setEmpty(); podFlip.setEmpty() }
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat(); val h = height.toFloat(); if (w <= 0f || h <= 0f) return
        drawBg(canvas, w, h)
        if (editMode && gridEnabled) drawGrid(canvas, w, h)
        for (c in controls.values) {
            if (!isActiveCtrl(c) || (!c.visible && !editMode)) continue
            drawCtrl(canvas, c, w, h)
        }
        if (!editMode) drawPods(canvas)
    }

    private fun isActiveCtrl(c: ControlConfig) = mode != ControllerMode.ARCADE || when (c.id) {
        "ABC" -> showAbcButton; "SP1" -> superLabels.getOrNull(0) != null
        "SP2" -> superLabels.getOrNull(1) != null; "SP3" -> superLabels.getOrNull(2) != null; else -> true
    }

    private fun drawBg(c: Canvas, w: Float, h: Float) {
        pFill.shader = LinearGradient(0f, 0f, 0f, h, theme.bg1, theme.bg2, Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, pFill); pFill.shader = null
        if (theme == GamepadTheme.DUALSENSE) {
            pFill.color = 0x16FFFFFF; val s = dp(22f); var y = s
            while (y < h) { var x = s; while (x < w) { c.drawCircle(x, y, dp(0.9f), pFill); x += s }; y += s }
        } else if (theme == GamepadTheme.RAZER) {
            pStrk.color = 0x1400E676; pStrk.strokeWidth = dp(1f); val s = dp(18f); var x = -h
            while (x < w + h) { c.drawLine(x, 0f, x + h, h, pStrk); x += s }
        } else if (theme == GamepadTheme.NEOGEO) {
            pStrk.color = 0x12FFB300; pStrk.strokeWidth = dp(1f); val s = dp(16f); var y = s
            while (y < h) { c.drawLine(0f, y, w, y, pStrk); y += s }
        }
    }

    private fun drawGrid(c: Canvas, w: Float, h: Float) {
        pStrk.color = 0x26FFFFFF; pStrk.strokeWidth = dp(1f)
        for (i in 1 until 20) c.drawLine(w * i / 20f, 0f, w * i / 20f, h, pStrk)
        for (j in 1 until 12) c.drawLine(0f, h * j / 12f, w, h * j / 12f, pStrk)
        pStrk.color = 0x447AD7FF; c.drawLine(w * .5f, 0f, w * .5f, h, pStrk); c.drawLine(0f, h * .5f, w, h * .5f, pStrk)
    }

    private fun drawCtrl(c: Canvas, cfg: ControlConfig, w: Float, h: Float) {
        val cx = cfg.cx * w; val cy = cfg.cy * h; val r = dp(cfg.rDp) * cfg.scale
        val pr = !editMode && btnPtrs.containsValue(cfg.id)
        val am = if (!cfg.visible) 0.25f else cfg.alpha
        val a = (255 * am).roundToInt()
        c.save(); c.translate(cx, cy); if (pr) c.scale(0.92f, 0.92f)
        when {
            cfg.isStick && mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.DPAD -> drawDpad(c, r, a)
            cfg.isStick -> drawStick(c, r, a)
            cfg.(id == "SELECT" || id == "START" || id == "BACK") -> drawCoin(c, r, a, pr)
            cfg.id == "START" -> drawStart(c, r, a, pr)
            cfg.id == "BACK" -> drawBack(c, r, a, pr)
            cfg.isPill -> drawPill(c, cfg, r, a, pr)
            else -> drawRound(c, cfg, r, a, pr)
        }
        c.restore()
        if (editMode) {
            if (!cfg.visible) { pDash.color = 0x66FFFFFF; pDash.strokeWidth = dp(1.5f); c.drawCircle(cx, cy, r + dp(4f), pDash) }
            if (cfg.id == selId) drawSelFrame(c, cx, cy, r, cfg.isPill)
        }
    }

    private fun drawStick(c: Canvas, r: Float, a: Int) {
        pFill.color = alp(theme.fill, a); c.drawCircle(0f, 0f, r, pFill)
        pStrk.color = alp(if (macroLocked) 0xFFFFB300.toInt() else theme.acc, a); pStrk.strokeWidth = dp(2.2f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x44FFFFFF, a); pStrk.strokeWidth = dp(1f); c.drawCircle(0f, 0f, r * .62f, pStrk)
        val kx = sx * r * .52f; val ky = sy * r * .52f; val kr = r * .42f
        pFill.shader = RadialGradient(kx - kr * .25f, ky - kr * .25f, kr * 1.2f, alp(0xFF364258.toInt(), a), alp(0xFF0E131E.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(kx, ky, kr, pFill); pFill.shader = null
        pStrk.color = alp(theme.acc, a); pStrk.strokeWidth = dp(2f); c.drawCircle(kx, ky, kr, pStrk)
    }

    private fun drawDpad(c: Canvas, r: Float, a: Int) {
        pFill.color = alp(theme.fill, a); c.drawCircle(0f, 0f, r, pFill)
        pStrk.color = alp(theme.stroke, a); pStrk.strokeWidth = dp(1.5f); c.drawCircle(0f, 0f, r, pStrk)
        val arm = r * .78f; val th = r * .28f
        path.reset(); path.moveTo(-th, -arm); path.lineTo(th, -arm); path.lineTo(th, -th); path.lineTo(arm, -th); path.lineTo(arm, th)
        path.lineTo(th, th); path.lineTo(th, arm); path.lineTo(-th, arm); path.lineTo(-th, th); path.lineTo(-arm, th); path.lineTo(-arm, -th); path.lineTo(-th, -th); path.close()
        pFill.color = alp(0xFF1A2232.toInt(), a); c.drawPath(path, pFill)
        pStrk.color = alp(theme.acc, a); pStrk.strokeWidth = dp(1.8f); c.drawPath(path, pStrk)
        val h = if (stickPid != -1) hatFromStick() else 8
        if (h != 8) { val ang = (h - 2) * (Math.PI / 4.0); pFill.color = alp(theme.acc, 230); c.drawCircle((cos(ang) * r * .55f).toFloat(), (sin(ang) * r * .55f).toFloat(), r * .16f, pFill) }
    }

    private fun drawCoin(c: Canvas, r: Float, a: Int, pr: Boolean) {
        pFill.shader = LinearGradient(-r, -r, r, r, alp(0xFF475063.toInt(), a), alp(0xFF1B202C.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else 0xFFD0D8E8.toInt(), a); pStrk.strokeWidth = dp(2f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x88FFFFFF.toInt(), a); pStrk.strokeWidth = dp(1.2f); c.drawCircle(0f, 0f, r * .8f, pStrk)
        pTxt.color = alp(theme.txt, a); pTxt.textSize = r * .4f; c.drawText("SELECT", 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawStart(c: Canvas, r: Float, a: Int, pr: Boolean) {
        val w = r * 1.15f; val h = r * .88f; rf.set(-w, -h, w, h)
        pFill.color = alp(theme.fill, a); c.drawRoundRect(rf, h, h, pFill)
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.6f); c.drawRoundRect(rf, h, h, pStrk)
        val t = r * .38f; path.reset(); path.moveTo(-t * .45f, -t * .72f); path.lineTo(t * .85f, 0f); path.lineTo(-t * .45f, t * .72f); path.close()
        pFill.color = alp(if (pr) theme.acc else theme.txt, a); c.drawPath(path, pFill)
    }

    private fun drawBack(c: Canvas, r: Float, a: Int, pr: Boolean) {
        pFill.color = alp(theme.fill, a); c.drawCircle(0f, 0f, r, pFill)
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.6f); c.drawCircle(0f, 0f, r, pStrk)
        val s = r * .36f; pStrk.color = alp(if (pr) theme.acc else theme.txt, a); pStrk.strokeWidth = dp(2.2f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(s, 0f); path.lineTo(-s, 0f); path.moveTo(-s * .25f, -s * .68f); path.lineTo(-s, 0f); path.lineTo(-s * .25f, s * .68f)
        c.drawPath(path, pStrk)
    }

    private fun drawRound(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        if (pr) { pFill.color = theme.accSoft; c.drawCircle(0f, 0f, r + dp(5f), pFill) }
        pFill.color = alp(theme.fill, a); c.drawCircle(0f, 0f, r, pFill)
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.8f else 1.6f); c.drawCircle(0f, 0f, r, pStrk)
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (cfg.id.length >= 3) r * .5f else r * .62f
        c.drawText(cfg.id, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawPill(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        val hw = r * 1.45f; val hh = r * .72f
        if (pr) { rf.set(-hw - dp(4f), -hh - dp(4f), hw + dp(4f), hh + dp(4f)); pFill.color = theme.accSoft; c.drawRoundRect(rf, hh + dp(4f), hh + dp(4f), pFill) }
        rf.set(-hw, -hh, hw, hh); pFill.color = alp(theme.fill, a); c.drawRoundRect(rf, hh, hh, pFill)
        pStrk.color = alp(if (pr || cfg.id.startsWith("SP")) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.6f); c.drawRoundRect(rf, hh, hh, pStrk)
        val lbl = when (cfg.id) { "SP1" -> superLabels.getOrNull(0) ?: "SP1"; "SP2" -> superLabels.getOrNull(1) ?: "SP2"; "SP3" -> superLabels.getOrNull(2) ?: "SP3"; else -> cfg.id }
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (lbl.length >= 4) hh * .62f else hh * .72f
        c.drawText(lbl, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawSelFrame(c: Canvas, cx: Float, cy: Float, r: Float, pill: Boolean) {
        val pad = dp(8f); val hw = (if (pill) r * 1.45f else r) + pad; val hh = (if (pill) r * .72f else r) + pad
        rf.set(cx - hw, cy - hh, cx + hw, cy + hh); pStrk.color = theme.acc; pStrk.strokeWidth = dp(2f); c.drawRoundRect(rf, dp(10f), dp(10f), pStrk)
        val d = dp(5f); pFill.color = theme.acc
        for ((ax, ay, dx, dy) in listOf(listOf(cx, rf.top - dp(4f), 0f, -d), listOf(cx, rf.bottom + dp(4f), 0f, d), listOf(rf.left - dp(4f), cy, -d, 0f), listOf(rf.right + dp(4f), cy, d, 0f))) {
            path.reset()
            if (dx == 0f) { val s = abs(dy); path.moveTo(ax, ay + dy); path.lineTo(ax - s * .7f, ay); path.lineTo(ax + s * .7f, ay) }
            else { val s = abs(dx); path.moveTo(ax + dx, ay); path.lineTo(ax, ay - s * .7f); path.lineTo(ax, ay + s * .7f) }
            path.close(); c.drawPath(path, pFill)
        }
    }

    private fun drawPods(c: Canvas) {
        val conn = btState == BluetoothHidService.ConnState.CONNECTED; val ing = btState == BluetoothHidService.ConnState.CONNECTING
        val col = if (conn) 0xFF00E676.toInt() else if (ing) 0xFFFFB300.toInt() else 0xFFFF3B30.toInt()
        if (conn || ing) { pStrk.color = alp(col, ((1f - pulse) * 160).roundToInt()); pStrk.strokeWidth = dp(2f); c.drawCircle(podBt.centerX(), podBt.centerY(), podBt.width() * .5f + dp(8f) * pulse, pStrk) }
        drawPodBg(c, podBt, alp(col, 180))
        val bx = podBt.centerX(); val by = podBt.centerY(); val s = podBt.width() * .24f
        pStrk.color = col; pStrk.strokeWidth = dp(2f); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(bx, by - s); path.lineTo(bx, by + s); path.lineTo(bx + s * .6f, by + s * .45f); path.lineTo(bx - s * .55f, by - s * .45f)
        path.moveTo(bx, by - s); path.lineTo(bx + s * .6f, by - s * .45f); path.lineTo(bx - s * .55f, by + s * .45f); c.drawPath(path, pStrk)
        if (!conn && !ing) { pStrk.strokeWidth = dp(2.3f); c.drawLine(bx - s * .85f, by + s * .85f, bx + s * .85f, by - s * .85f, pStrk) }

        if (mode == ControllerMode.ARCADE) {
            drawPodBg(c, podFlip, if (facingLeft) alp(theme.acc, 210) else 0x44FFFFFF)
            val fx = podFlip.centerX(); val fy = podFlip.centerY(); val fs = podFlip.width() * .24f
            pStrk.color = if (facingLeft) theme.acc else Color.WHITE; pStrk.strokeWidth = dp(1.8f)
            path.reset(); path.moveTo(fx - fs, fy - fs * .45f); path.lineTo(fx + fs, fy - fs * .45f); path.lineTo(fx + fs * .45f, fy - fs * .95f)
            path.moveTo(fx + fs, fy + fs * .45f); path.lineTo(fx - fs, fy + fs * .45f); path.lineTo(fx - fs * .45f, fy + fs * .95f); c.drawPath(path, pStrk)

            drawPodBg(c, podTeam, alp(theme.acc, 180))
            pTxt.color = Color.WHITE; pTxt.textSize = dp(13f); c.drawText("$activeFighterCode ↻", podTeam.centerX(), podTeam.centerY() + pTxt.textSize * .35f, pTxt)
        }
        drawPodBg(c, podSet, 0x44FFFFFF)
        val gx = podSet.centerX(); val gy = podSet.centerY(); val go = podSet.width() * .26f
        pStrk.color = Color.WHITE; pStrk.strokeWidth = dp(1.8f); c.drawCircle(gx, gy, go * .45f, pStrk); c.drawCircle(gx, gy, go * .78f, pStrk)
        for (i in 0 until 8) { val ang = i * (Math.PI / 4.0); c.drawLine(gx + (cos(ang) * go * .78f).toFloat(), gy + (sin(ang) * go * .78f).toFloat(), gx + (cos(ang) * go * 1.12f).toFloat(), gy + (sin(ang) * go * 1.12f).toFloat(), pStrk) }
    }

    private fun drawPodBg(c: Canvas, r: RectF, strk: Int) {
        val rad = r.height() * .5f; pFill.color = 0xB8141925.toInt(); c.drawRoundRect(r, rad, rad, pFill)
        pStrk.color = strk; pStrk.strokeWidth = dp(1.3f); c.drawRoundRect(r, rad, rad, pStrk)
    }

    override fun onTouchEvent(e: MotionEvent): Boolean {
        val act = e.actionMasked; val idx = e.actionIndex; val pid = e.getPointerId(idx); val x = e.getX(idx); val y = e.getY(idx)
        if (editMode) {
            val w = width.toFloat().coerceAtLeast(1f); val h = height.toFloat().coerceAtLeast(1f)
            when (act) {
                MotionEvent.ACTION_DOWN -> hitCtrl(x, y, true)?.let { selId = it.id; dragPid = pid; dragOx = it.cx * w - x; dragOy = it.cy * h - y; listener?.onEditSelectionChanged(it); invalidate() }
                MotionEvent.ACTION_MOVE -> if (pid == dragPid) selId?.let { controls[it]?.let { c ->
                    var nx = ((x + dragOx) / w).coerceIn(.05f, .95f); var ny = ((y + dragOy) / h).coerceIn(.10f, .92f)
                    if (gridEnabled) { nx = (nx * 20f).roundToInt() / 20f; ny = (ny * 12f).roundToInt() / 12f }
                    c.cx = nx; c.cy = ny; invalidate()
                } }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> dragPid = -1
            }
            return true
        }
        when (act) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val pod = hitPod(x, y)
                if (pod != null) { podPtrs[pid] = pod; listener?.onHapticTap(); return true }
                hitCtrl(x, y, false)?.let { c ->
                    if (c.isStick) { if (!macroLocked && stickPid == -1) { stickPid = pid; updateStick(c, x, y); emit() } }
                    else { btnPtrs[pid] = c.id; listener?.onHapticTap(); onBtn(c.id, true) }
                    invalidate()
                }
            }
            MotionEvent.ACTION_MOVE -> if (stickPid != -1 && !macroLocked) {
                val si = e.findPointerIndex(stickPid)
                if (si != -1) controls["JOY"]?.let { updateStick(it, e.getX(si), e.getY(si)); emit(); invalidate() }
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP, MotionEvent.ACTION_CANCEL -> {
                podPtrs.remove(pid)?.let { if (act != MotionEvent.ACTION_CANCEL && hitPod(x, y) == it) triggerPod(it) }
                if (pid == stickPid) { stickPid = -1; sx = 0f; sy = 0f; emit(); invalidate() }
                btnPtrs.remove(pid)?.let { onBtn(it, false); invalidate() }
                if (act == MotionEvent.ACTION_CANCEL) { btnPtrs.clear(); podPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; emit(); invalidate() }
            }
        }
        return true
    }

    private fun hitPod(x: Float, y: Float) = when {
        podBt.contains(x, y) -> "BT"; mode == ControllerMode.ARCADE && podFlip.contains(x, y) -> "FLIP"
        mode == ControllerMode.ARCADE && podTeam.contains(x, y) -> "TEAM"; podSet.contains(x, y) -> "SET"; else -> null
    }

    private fun triggerPod(p: String) {
        when (p) { "BT" -> listener?.onOpenBluetoothModal(); "FLIP" -> listener?.onFlipDirectionTapped(); "TEAM" -> listener?.onTeamCycleTapped(); "SET" -> listener?.onOpenSettingsModal() }
    }

    private fun hitCtrl(x: Float, y: Float, incHidden: Boolean): ControlConfig? {
        val w = width.toFloat(); val h = height.toFloat()
        for (c in controls.values.reversed()) {
            if (!isActiveCtrl(c) || (!c.visible && !incHidden)) continue
            val cx = c.cx * w; val cy = c.cy * h; val r = dp(c.rDp) * c.scale
            if (c.isPill) { if (abs(x - cx) <= r * 1.45f && abs(y - cy) <= r * .72f) return c }
            else if (hypot(x - cx, y - cy) <= r * 1.12f) return c
        }
        return null
    }

    private fun updateStick(st: ControlConfig, tx: Float, ty: Float) {
        val cx = st.cx * width; val cy = st.cy * height; val maxT = dp(st.rDp) * st.scale * .72f
        val dx = tx - cx; val dy = ty - cy; val d = hypot(dx, dy)
        if (d <= 0.001f) { sx = 0f; sy = 0f } else { val cl = min(d, maxT); sx = (dx / d) * (cl / maxT); sy = (dy / d) * (cl / maxT) }
    }

    private fun onBtn(id: String, down: Boolean) {
        if (id == "BACK") { listener?.onBackButtonChanged(down); return }
        if (down && mode == ControllerMode.ARCADE && id.startsWith("SP")) { listener?.onTriggerMacro(id.drop(2).toInt() - 1); return }
        emit()
    }

    private fun hatFromStick(): Int {
        val dz = deadzonePct / 100f; if (hypot(sx, sy) < dz) return 8
        val norm = (Math.toDegrees(atan2(sy.toDouble(), sx.toDouble())) + 90.0 + 360.0) % 360.0
        return ((norm + 22.5) / 45.0).toInt() % 8
    }

    private fun emit() {
        var btn = 0
        for (id in btnPtrs.values) btn = btn or when (id) {
            "A" -> MoveCatalog.BTN_A; "B" -> MoveCatalog.BTN_B; "C" -> MoveCatalog.BTN_C; "D" -> MoveCatalog.BTN_D
            "AB" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B; "BC" -> MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "CD" -> MoveCatalog.BTN_C or MoveCatalog.BTN_D; "ABC" -> MoveCatalog.BTN_A or MoveCatalog.BTN_B or MoveCatalog.BTN_C
            "X" -> MoveCatalog.BTN_X; "Y" -> MoveCatalog.BTN_Y; "L1" -> MoveCatalog.BTN_L1; "R1" -> MoveCatalog.BTN_R1
            "L2" -> MoveCatalog.BTN_L2; "R2" -> MoveCatalog.BTN_R2; "SELECT" -> MoveCatalog.BTN_SELECT; "START" -> MoveCatalog.BTN_START; else -> 0
        }
        var hat = 8; var ax = 0; var ay = 0
        if (!macroLocked && stickPid != -1) {
            if (mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.ANALOG) {
                val dz = deadzonePct / 100f; val sens = sensitivityPct / 100f; val mag = hypot(sx, sy)
                if (mag >= dz) { val adj = (((mag - dz) / (1f - dz).coerceAtLeast(.05f)) * sens).coerceIn(0f, 1f); ax = ((sx / mag) * adj * 127f).roundToInt().coerceIn(-127, 127); ay = ((sy / mag) * adj * 127f).roundToInt().coerceIn(-127, 127) }
            } else hat = hatFromStick()
        }
        if (btn != lastB || hat != lastH || ax != lastX || ay != lastY) {
            lastB = btn; lastH = hat; lastX = ax; lastY = ay
            listener?.onGamepadStateChanged(btn, hat, ax, ay)
        }
    }

    private fun alp(col: Int, a: Int) = Color.argb((Color.alpha(col) * a / 255).coerceIn(0, 255), Color.red(col), Color.green(col), Color.blue(col))
    private fun dp(v: Float) = v * resources.displayMetrics.density
}
