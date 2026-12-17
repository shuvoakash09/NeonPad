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
enum class StandardLeftType { DPAD, ANALOG }

enum class GamepadTheme(val title: String, val bg1: Int, val bg2: Int, val acc: Int, val accSoft: Int, val fill: Int, val stroke: Int, val txt: Int) {
    DUALSENSE("DualSense Midnight", 0xFF0A0F1A.toInt(), 0xFF05070C.toInt(), 0xFF7AD7FF.toInt(), 0x447AD7FF, 0xCC161E2E.toInt(), 0x66D9ECFF, 0xFFF2F7FF.toInt()),
    BACKBONE("Backbone Glass", 0xFF181A22.toInt(), 0xFF0F1016.toInt(), 0xFFE5EAF2.toInt(), 0x44FFFFFF, 0xCC22252F.toInt(), 0x66FFFFFF, 0xFFFFFFFF.toInt()),
    RAZER("Razer Chroma Carbon", 0xFF0D1410.toInt(), 0xFF050706.toInt(), 0xFF00E676.toInt(), 0x4400E676, 0xCC111914.toInt(), 0x6600E676, 0xFFE8FFF2.toInt()),
    NEOGEO("Neo-Geo Arcade Cabinet", 0xFF1A1618.toInt(), 0xFF0B0A0C.toInt(), 0xFFFFB300.toInt(), 0x44FF3D47, 0xCC1E1A1C.toInt(), 0x77FFB300, 0xFFFFF4DC.toInt()),
    AMOLED("Pure AMOLED Stealth", 0xFF04060A.toInt(), 0xFF000000.toInt(), 0xFF90CAF9.toInt(), 0x3390CAF9, 0xBB0A0E16.toInt(), 0x44B3E5FC, 0xFFE6F2FF.toInt())
}

data class ControlConfig(val id: String, var cx: Float, var cy: Float, var scale: Float = 1f, var alpha: Float = 0.92f, var visible: Boolean = true, val rDp: Float = 30f, val isStick: Boolean = false, val isPill: Boolean = false)

class GamepadCanvasView @JvmOverloads constructor(context: Context, attrs: AttributeSet? = null) : View(context, attrs) {
    interface Listener {
        fun onGamepadStateChanged(buttons: Int, hat: Int, x: Int, y: Int)
        fun onBackButtonChanged(pressed: Boolean)
        fun onFastForwardToggled(active: Boolean)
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
        set(v) { field = v; btnPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; loadLayout(); updatePods(); invalidate() }
    var standardLeftType = StandardLeftType.DPAD
        set(v) { field = v; stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; invalidate() }
    var theme = GamepadTheme.DUALSENSE
        set(v) { field = v; invalidate() }
    var btState = BluetoothHidService.ConnState.DISCONNECTED
        set(v) { field = v; invalidate() }
    var facingLeft = false
        set(v) { field = v; invalidate() }
    var selectedEdition = ""
        set(v) { field = v; updatePods(); invalidate() }
    var activeFighterCode = ""
        set(v) { field = v; invalidate() }
    var superLabels: List<String?> = listOf(null, null, null)
        set(v) { field = v; invalidate() }
    var showAbcButton = false
        set(v) { field = v; invalidate() }
    var showFastForward = false
        set(v) { field = v; invalidate() }
    var fastForwardOn = false
        set(v) { field = v; invalidate() }
    var showL3R3 = true
        set(v) { field = v; invalidate() }
    var deadzonePct = 15
    var sensitivityPct = 100
    var macroLocked = false
        set(v) { field = v; if (v) { stickPid = -1; sx = 0f; sy = 0f; lastSector = 8 }; invalidate() }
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
    private var stickPid = -1; private var sx = 0f; private var sy = 0f; private var lastSector = 8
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
    fun updateSelectedScale(sc: Float) { selId?.let { controls[it]?.let { c -> c.scale = sc.coerceIn(.5f, 1.8f); invalidate() } } }
    fun updateSelectedAlpha(al: Float) { selId?.let { controls[it]?.let { c -> c.alpha = al.coerceIn(.2f, 1f); invalidate() } } }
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
        "JOY" to ControlConfig("JOY", .17f, .60f, 1f, .94f, true, 62f, true),
        "COIN" to ControlConfig("COIN", .38f, .86f, 1f, .94f, true, 22f),
        "BACK" to ControlConfig("BACK", .47f, .86f, 1f, .94f, true, 22f),
        "START" to ControlConfig("START", .56f, .86f, 1f, .94f, true, 22f),
        "FF" to ControlConfig("FF", .47f, .70f, 1f, .94f, true, 21f),
        "A" to ControlConfig("A", .68f, .75f, 1f, .95f, true, 28f),
        "B" to ControlConfig("B", .79f, .68f, 1f, .95f, true, 28f),
        "C" to ControlConfig("C", .71f, .52f, 1f, .95f, true, 28f),
        "D" to ControlConfig("D", .82f, .46f, 1f, .95f, true, 28f),
        "AB" to ControlConfig("AB", .91f, .78f, 1f, .92f, true, 22f),
        "BC" to ControlConfig("BC", .93f, .60f, 1f, .92f, true, 22f),
        "CD" to ControlConfig("CD", .92f, .40f, 1f, .92f, true, 22f),
        "ABC" to ControlConfig("ABC", .59f, .56f, 1f, .92f, true, 22f),
        "SP1" to ControlConfig("SP1", .58f, .30f, 1f, .94f, true, 24f, false, true),
        "SP2" to ControlConfig("SP2", .72f, .27f, 1f, .94f, true, 24f, false, true),
        "SP3" to ControlConfig("SP3", .86f, .24f, 1f, .94f, true, 24f, false, true)
    ) else linkedMapOf(
        "JOY" to ControlConfig("JOY", .17f, .60f, 1f, .94f, true, 62f, true),
        "COIN" to ControlConfig("COIN", .41f, .87f, 1f, .94f, true, 22f),
        "BACK" to ControlConfig("BACK", .50f, .87f, 1f, .94f, true, 22f),
        "START" to ControlConfig("START", .59f, .87f, 1f, .94f, true, 22f),
        "FF" to ControlConfig("FF", .50f, .70f, 1f, .94f, true, 21f),
        "L3" to ControlConfig("L3", .33f, .72f, 1f, .92f, true, 22f),
        "R3" to ControlConfig("R3", .67f, .72f, 1f, .92f, true, 22f),
        "A" to ControlConfig("A", .82f, .77f, 1f, .95f, true, 28f),
        "B" to ControlConfig("B", .91f, .62f, 1f, .95f, true, 28f),
        "X" to ControlConfig("X", .73f, .62f, 1f, .95f, true, 28f),
        "Y" to ControlConfig("Y", .82f, .47f, 1f, .95f, true, 28f),
        "L1" to ControlConfig("L1", .12f, .28f, 1f, .92f, true, 25f, false, true),
        "L2" to ControlConfig("L2", .26f, .25f, 1f, .92f, true, 25f, false, true),
        "R1" to ControlConfig("R1", .88f, .28f, 1f, .92f, true, 25f, false, true),
        "R2" to ControlConfig("R2", .74f, .25f, 1f, .92f, true, 25f, false, true)
    )

    override fun onSizeChanged(w: Int, h: Int, ow: Int, oh: Int) {
        super.onSizeChanged(w, h, ow, oh); updatePods()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && w > 0 && h > 0) {
            val e = dp((52f).toInt()).roundToInt()
            systemGestureExclusionRects = listOf(Rect(0, 0, e, h), Rect(w - e, 0, w, h))
        }
    }

    private fun updatePods() {
        val w = width.toFloat(); if (w <= 0f) return
        val r = dp((20f).toInt()); val cy = sT + dp((14f).toInt()) + r; val ls = sL + dp((16f).toInt()); val re = w - sR - dp((16f).toInt())
        podBt.set(ls, cy - r, ls + dp((46f).toInt()), cy + r)
        podSet.set(re - 2 * r, cy - r, re, cy + r)
        if (mode == ControllerMode.ARCADE) {
            val g = dp((10f).toInt()); var rightEdge = podSet.left - g
            if (selectedEdition.isNotEmpty() && activeFighterCode.isNotEmpty()) {
                val pw = dp((86f).toInt()); podTeam.set(rightEdge - pw, cy - r, rightEdge, cy + r); rightEdge = podTeam.left - g
            } else podTeam.setEmpty()
            podFlip.set(rightEdge - dp((54f).toInt()), cy - r, rightEdge, cy + r)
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

    private fun isActiveCtrl(c: ControlConfig): Boolean {
        if (c.id == "FF") return showFastForward
        if (mode == ControllerMode.STANDARD && (c.id == "L3" || c.id == "R3")) return showL3R3
        if (mode != ControllerMode.ARCADE) return true
        return when (c.id) {
            "ABC" -> selectedEdition.isNotEmpty() && showAbcButton
            "SP1" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(0) != null
            "SP2" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(1) != null
            "SP3" -> selectedEdition.isNotEmpty() && superLabels.getOrNull(2) != null
            else -> true
        }
    }

    private fun drawBg(c: Canvas, w: Float, h: Float) {
        pFill.shader = RadialGradient(w * .5f, h * .45f, max(w, h) * .72f, theme.bg1, theme.bg2, Shader.TileMode.CLAMP)
        c.drawRect(0f, 0f, w, h, pFill); pFill.shader = null
        pFill.color = alp(theme.acc, 24); val step = dp((24f).toInt()); var y = step * .5f
        while (y < h) { var x = step * .5f; while (x < w) { c.drawCircle(x, y, dp((.9f).toInt()), pFill); x += step }; y += step }
    }

    private fun drawGrid(c: Canvas, w: Float, h: Float) {
        pStrk.color = 0x26FFFFFF; pStrk.strokeWidth = dp((1f).toInt())
        for (i in 1 until 20) c.drawLine(w * i / 20f, 0f, w * i / 20f, h, pStrk)
        for (j in 1 until 12) c.drawLine(0f, h * j / 12f, w, h * j / 12f, pStrk)
        pStrk.color = 0x447AD7FF; c.drawLine(w * .5f, 0f, w * .5f, h, pStrk); c.drawLine(0f, h * .5f, w, h * .5f, pStrk)
    }

    private fun useDpadNow() = mode == ControllerMode.STANDARD && standardLeftType == StandardLeftType.DPAD

    private fun drawCtrl(c: Canvas, cfg: ControlConfig, w: Float, h: Float) {
        val cx = cfg.cx * w; val cy = cfg.cy * h; val r = dp((cfg.rDp).toInt()) * cfg.scale
        val pr = !editMode && (btnPtrs.containsValue(cfg.id) || (cfg.id == "FF" && fastForwardOn))
        val a = (255 * (if (!cfg.visible) .25f else cfg.alpha)).roundToInt()
        c.save(); c.translate(cx, cy); if (pr && cfg.id != "FF") c.scale(.92f, .92f)
        when {
            cfg.isStick && useDpadNow() -> drawCrossDpad(c, r, a)
            cfg.isStick -> drawStick(c, r, a)
            cfg.id == "COIN" -> drawSystemMetal(c, r, a, pr, 0)
            cfg.id == "START" -> drawSystemMetal(c, r, a, pr, 1)
            cfg.id == "BACK" -> drawSystemMetal(c, r, a, pr, 2)
            cfg.id == "FF" -> drawSystemMetal(c, r, a, fastForwardOn, 3)
            cfg.isPill -> drawRecessedPill(c, cfg, r, a, pr)
            else -> drawRecessedRound(c, cfg, r, a, pr)
        }
        c.restore()
        if (editMode) {
            if (!cfg.visible) { pDash.color = 0x66FFFFFF; pDash.strokeWidth = dp((1.5f).toInt()); c.drawCircle(cx, cy, r + dp((4f).toInt()), pDash) }
            if (cfg.id == selId) drawSelFrame(c, cx, cy, r, cfg.isPill)
        }
    }

    private fun drawStick(c: Canvas, r: Float, a: Int) {
        pFill.color = alp(0xAA04060B.toInt(), a); c.drawCircle(0f, dp((3f).toInt()), r + dp((3f).toInt()), pFill)
        pFill.shader = RadialGradient(0f, 0f, r, alp(0xFF0A0E17.toInt(), a), alp(0xFF1A2232.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (macroLocked) 0xFFFFB300.toInt() else theme.acc, a); pStrk.strokeWidth = dp((2.2f).toInt()); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x38FFFFFF, a); pStrk.strokeWidth = dp((1f).toInt()); c.drawCircle(0f, 0f, r * .62f, pStrk)
        val kx = sx * r * .52f; val ky = sy * r * .52f; val kr = r * .42f
        pFill.color = alp(0x99000000.toInt(), a); c.drawCircle(kx, ky + dp((3f).toInt()), kr, pFill)
        pFill.shader = RadialGradient(kx - kr * .25f, ky - kr * .25f, kr * 1.25f, alp(0xFF3E4B64.toInt(), a), alp(0xFF0E131E.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(kx, ky, kr, pFill); pFill.shader = null
        pStrk.color = alp(theme.acc, a); pStrk.strokeWidth = dp((2f).toInt()); c.drawCircle(kx, ky, kr, pStrk)
    }

    private fun drawCrossDpad(c: Canvas, r: Float, a: Int) {
        val arm = r * .92f; val th = r * .32f; val rad = dp((8f).toInt())
        path.reset(); path.moveTo(-th, -arm + rad); path.quadTo(-th, -arm, -th + rad, -arm)
        path.lineTo(th - rad, -arm); path.quadTo(th, -arm, th, -arm + rad); path.lineTo(th, -th)
        path.lineTo(arm - rad, -th); path.quadTo(arm, -th, arm, -th + rad)
        path.lineTo(arm, th - rad); path.quadTo(arm, th, arm - rad, th); path.lineTo(th, th)
        path.lineTo(th, arm - rad); path.quadTo(th, arm, th - rad, arm)
        path.lineTo(-th + rad, arm); path.quadTo(-th, arm, -th, arm - rad); path.lineTo(-th, th)
        path.lineTo(-arm + rad, th); path.quadTo(-arm, th, -arm, th - rad)
        path.lineTo(-arm, -th + rad); path.quadTo(-arm, -th, -arm + rad, -th); path.lineTo(-th, -th); path.close()

        c.save(); c.translate(0f, dp((3f).toInt())); pFill.color = alp(0xAA030509.toInt(), a); c.drawPath(path, pFill); c.restore()
        pFill.shader = RadialGradient(0f, 0f, arm, alp(0xFF0D121C.toInt(), a), alp(0xFF1F2738.toInt(), a), Shader.TileMode.CLAMP)
        c.drawPath(path, pFill); pFill.shader = null
        pStrk.color = alp(theme.stroke, a); pStrk.strokeWidth = dp((2f).toInt()); c.drawPath(path, pStrk)

        val h = if (stickPid != -1) hatFromStick() else 8
        val upLit = h == 0 || h == 1 || h == 7
        val rtLit = h == 1 || h == 2 || h == 3
        val dnLit = h == 3 || h == 4 || h == 5
        val ltLit = h == 5 || h == 6 || h == 7
        drawDpadArm(c, 0f, -arm * .62f, 0f, -1f, th * .55f, upLit, a)
        drawDpadArm(c, arm * .62f, 0f, 1f, 0f, th * .55f, rtLit, a)
        drawDpadArm(c, 0f, arm * .62f, 0f, 1f, th * .55f, dnLit, a)
        drawDpadArm(c, -arm * .62f, 0f, -1f, 0f, th * .55f, ltLit, a)
        pFill.color = alp(0xFF0B0F17.toInt(), a); c.drawCircle(0f, 0f, th * .45f, pFill)
        pStrk.color = alp(0x44FFFFFF, a); pStrk.strokeWidth = dp((1f).toInt()); c.drawCircle(0f, 0f, th * .45f, pStrk)
    }

    private fun drawDpadArm(c: Canvas, cx: Float, cy: Float, dx: Float, dy: Float, sz: Float, lit: Boolean, a: Int) {
        if (lit) { pFill.color = theme.accSoft; c.drawCircle(cx, cy, sz * 1.35f, pFill) }
        pFill.color = alp(if (lit) theme.acc else 0x55FFFFFF, a)
        path.reset()
        if (dy != 0f) { path.moveTo(cx, cy + dy * sz * .7f); path.lineTo(cx - sz * .65f, cy - dy * sz * .35f); path.lineTo(cx + sz * .65f, cy - dy * sz * .35f) }
        else { path.moveTo(cx + dx * sz * .7f, cy); path.lineTo(cx - dx * sz * .35f, cy - sz * .65f); path.lineTo(cx - dx * sz * .35f, cy + sz * .65f) }
        path.close(); c.drawPath(path, pFill)
    }

    private fun drawSystemMetal(c: Canvas, r: Float, a: Int, pr: Boolean, kind: Int) {
        if (pr) { pFill.color = theme.accSoft; c.drawCircle(0f, 0f, r + dp((5f).toInt()), pFill) }
        pFill.color = alp(0xAA030508.toInt(), a); c.drawCircle(0f, dp((2.5f).toInt()), r + dp((2.5f).toInt()), pFill)
        pFill.shader = LinearGradient(-r, -r, r, r, alp(0xFF4B5568.toInt(), a), alp(0xFF161B26.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pFill.shader = RadialGradient(0f, r * .2f, r * .85f, alp(0xFF10141D.toInt(), a), alp(0xFF283040.toInt(), a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r * .82f, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else 0xFFD0D8E8.toInt(), a); pStrk.strokeWidth = dp(if (pr) 2.4f else 1.7f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x77FFFFFF.toInt(), a); pStrk.strokeWidth = dp((1.1f).toInt()); c.drawCircle(0f, 0f, r * .78f, pStrk)
        val fg = alp(if (pr) theme.acc else theme.txt, a)
        when (kind) {
            0 -> { pTxt.color = fg; pTxt.textSize = r * .40f; c.drawText("COIN", 0f, pTxt.textSize * .36f, pTxt) }
            1 -> {
                val t = r * .36f; path.reset(); path.moveTo(-t * .42f, -t * .72f); path.lineTo(t * .85f, 0f); path.lineTo(-t * .42f, t * .72f); path.close()
                pFill.color = fg; c.drawPath(path, pFill)
            }
            2 -> {
                val s = r * .34f; pStrk.color = fg; pStrk.strokeWidth = dp((2.2f).toInt()); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
                path.reset(); path.moveTo(s, 0f); path.lineTo(-s, 0f); path.moveTo(-s * .22f, -s * .65f); path.lineTo(-s, 0f); path.lineTo(-s * .22f, s * .65f)
                c.drawPath(path, pStrk)
            }
            else -> {
                val t = r * .28f; pFill.color = fg
                path.reset(); path.moveTo(-t * 1.15f, -t * .75f); path.lineTo(-t * .05f, 0f); path.lineTo(-t * 1.15f, t * .75f); path.close()
                path.moveTo(t * .05f, -t * .75f); path.lineTo(t * 1.15f, 0f); path.lineTo(t * .05f, t * .75f); path.close()
                c.drawPath(path, pFill)
            }
        }
    }

    private fun drawRecessedRound(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        if (pr) { pFill.color = theme.accSoft; c.drawCircle(0f, 0f, r + dp((6f).toInt()), pFill) }
        pFill.color = alp(0xAA030509.toInt(), a); c.drawCircle(0f, dp((2.5f).toInt()), r + dp((2.5f).toInt()), pFill)
        pFill.shader = RadialGradient(0f, r * .18f, r, alp(0xFF0C1018.toInt(), a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawCircle(0f, 0f, r, pFill); pFill.shader = null
        pStrk.color = alp(if (pr) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.8f else 1.8f); c.drawCircle(0f, 0f, r, pStrk)
        pStrk.color = alp(0x35FFFFFF, a); pStrk.strokeWidth = dp((1f).toInt()); c.drawCircle(0f, 0f, r * .82f, pStrk)
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (cfg.id.length >= 3) r * .48f else r * .6f
        c.drawText(cfg.id, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawRecessedPill(c: Canvas, cfg: ControlConfig, r: Float, a: Int, pr: Boolean) {
        val hw = r * 1.45f; val hh = r * .72f
        if (pr) { rf.set(-hw - dp((5f).toInt()), -hh - dp((5f).toInt()), hw + dp((5f).toInt()), hh + dp((5f).toInt())); pFill.color = theme.accSoft; c.drawRoundRect(rf, hh + dp((5f).toInt()), hh + dp((5f).toInt()), pFill) }
        rf.set(-hw - dp((2f).toInt()), -hh + dp((2f).toInt()), hw + dp((2f).toInt()), hh + dp((3f).toInt())); pFill.color = alp(0xAA030509.toInt(), a); c.drawRoundRect(rf, hh, hh, pFill)
        rf.set(-hw, -hh, hw, hh)
        pFill.shader = LinearGradient(0f, -hh, 0f, hh, alp(0xFF0D121C.toInt(), a), alp(theme.fill, a), Shader.TileMode.CLAMP)
        c.drawRoundRect(rf, hh, hh, pFill); pFill.shader = null
        pStrk.color = alp(if (pr || cfg.id.startsWith("SP")) theme.acc else theme.stroke, a); pStrk.strokeWidth = dp(if (pr) 2.6f else 1.7f); c.drawRoundRect(rf, hh, hh, pStrk)
        rf.set(-hw + dp((3f).toInt()), -hh + dp((3f).toInt()), hw - dp((3f).toInt()), hh - dp((3f).toInt())); pStrk.color = alp(0x33FFFFFF, a); pStrk.strokeWidth = dp((1f).toInt()); c.drawRoundRect(rf, hh - dp((3f).toInt()), hh - dp((3f).toInt()), pStrk)
        val lbl = when (cfg.id) { "SP1" -> superLabels.getOrNull(0) ?: "SP1"; "SP2" -> superLabels.getOrNull(1) ?: "SP2"; "SP3" -> superLabels.getOrNull(2) ?: "SP3"; else -> cfg.id }
        pTxt.color = alp(if (pr) theme.acc else theme.txt, a); pTxt.textSize = if (lbl.length >= 4) hh * .60f else hh * .70f
        c.drawText(lbl, 0f, pTxt.textSize * .36f, pTxt)
    }

    private fun drawSelFrame(c: Canvas, cx: Float, cy: Float, r: Float, pill: Boolean) {
        val pad = dp((8f).toInt()); val hw = (if (pill) r * 1.45f else r) + pad; val hh = (if (pill) r * .72f else r) + pad
        rf.set(cx - hw, cy - hh, cx + hw, cy + hh); pStrk.color = theme.acc; pStrk.strokeWidth = dp((2f).toInt()); c.drawRoundRect(rf, dp((10f).toInt()), dp((10f).toInt()), pStrk)
        val d = dp((5f).toInt()); pFill.color = theme.acc
        for ((ax, ay, dx, dy) in listOf(listOf(cx, rf.top - dp((4f).toInt()), 0f, -d), listOf(cx, rf.bottom + dp((4f).toInt()), 0f, d), listOf(rf.left - dp((4f).toInt()), cy, -d, 0f), listOf(rf.right + dp((4f).toInt()), cy, d, 0f))) {
            path.reset()
            if (dx == 0f) { val s = abs(dy); path.moveTo(ax, ay + dy); path.lineTo(ax - s * .7f, ay); path.lineTo(ax + s * .7f, ay) }
            else { val s = abs(dx); path.moveTo(ax + dx, ay); path.lineTo(ax, ay - s * .7f); path.lineTo(ax, ay + s * .7f) }
            path.close(); c.drawPath(path, pFill)
        }
    }

    private fun drawPods(c: Canvas) {
        val conn = btState == BluetoothHidService.ConnState.CONNECTED; val ing = btState == BluetoothHidService.ConnState.CONNECTING
        val col = if (conn) 0xFF00E676.toInt() else if (ing) 0xFFFFB300.toInt() else 0xFFFF3B30.toInt()
        if (conn || ing) { pStrk.color = alp(col, ((1f - pulse) * 150).roundToInt()); pStrk.strokeWidth = dp((2f).toInt()); c.drawRoundRect(RectF(podBt.left - dp((4f).toInt()) * pulse, podBt.top - dp((4f).toInt()) * pulse, podBt.right + dp((4f).toInt()) * pulse, podBt.bottom + dp((4f).toInt()) * pulse), podBt.height() * .6f, podBt.height() * .6f, pStrk) }
        drawPodBg(c, podBt, alp(col, 190))
        val bx = podBt.centerX(); val by = podBt.centerY(); val s = podBt.height() * .24f
        pStrk.color = col; pStrk.strokeWidth = dp((1.9f).toInt()); pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(bx, by - s); path.lineTo(bx, by + s); path.lineTo(bx + s * .55f, by + s * .42f); path.lineTo(bx - s * .5f, by - s * .42f)
        path.moveTo(bx, by - s); path.lineTo(bx + s * .55f, by - s * .42f); path.lineTo(bx - s * .5f, by + s * .42f); c.drawPath(path, pStrk)
        val arcR = s * 1.15f; pStrk.strokeWidth = dp((1.5f).toInt())
        c.drawArc(bx - arcR * 1.25f, by - arcR * .75f, bx - arcR * .2f, by + arcR * .75f, 130f, 100f, false, pStrk)
        c.drawArc(bx + arcR * .2f, by - arcR * .75f, bx + arcR * 1.25f, by + arcR * .75f, -50f, 100f, false, pStrk)
        if (!conn && !ing) { pStrk.strokeWidth = dp((2.2f).toInt()); c.drawLine(bx - s * 1.15f, by + s * .85f, bx + s * 1.15f, by - s * .85f, pStrk) }

        if (mode == ControllerMode.ARCADE) {
            drawPodBg(c, podFlip, alp(theme.acc, 180))
            val fx = podFlip.centerX(); val fy = podFlip.centerY(); val off = dp((11f).toInt()); val aw = dp((6.5f).toInt())
            drawDirArrow(c, fx - off, fy, -aw, facingLeft); drawDirArrow(c, fx + off, fy, aw, !facingLeft)
            if (!podTeam.isEmpty) {
                drawPodBg(c, podTeam, alp(theme.acc, 180))
                pTxt.color = Color.WHITE; pTxt.textSize = dp((13f).toInt()); c.drawText("$activeFighterCode ↻", podTeam.centerX(), podTeam.centerY() + pTxt.textSize * .35f, pTxt)
            }
        }
        drawPodBg(c, podSet, 0x55FFFFFF)
        val gx = podSet.centerX(); val gy = podSet.centerY(); val go = podSet.width() * .27f
        pStrk.color = Color.WHITE; pStrk.strokeWidth = dp((1.8f).toInt()); c.drawCircle(gx, gy, go * .35f, pStrk); c.drawCircle(gx, gy, go * .68f, pStrk)
        for (i in 0 until 8) { val ang = i * (Math.PI / 4.0); c.drawLine(gx + (cos(ang) * go * .72f).toFloat(), gy + (sin(ang) * go * .72f).toFloat(), gx + (cos(ang) * go * 1.12f).toFloat(), gy + (sin(ang) * go * 1.12f).toFloat(), pStrk) }
    }

    private fun drawDirArrow(c: Canvas, cx: Float, cy: Float, dx: Float, lit: Boolean) {
        if (lit) { pFill.color = theme.accSoft; c.drawCircle(cx, cy, dp((10f).toInt()), pFill) }
        pStrk.color = if (lit) theme.acc else 0x55FFFFFF; pStrk.strokeWidth = dp(if (lit) 2.4f else 1.5f)
        pStrk.strokeCap = Paint.Cap.ROUND; pStrk.strokeJoin = Paint.Join.ROUND
        path.reset(); path.moveTo(cx - dx, cy); path.lineTo(cx + dx, cy)
        path.moveTo(cx + dx * .2f, cy - abs(dx) * .65f); path.lineTo(cx + dx, cy); path.lineTo(cx + dx * .2f, cy + abs(dx) * .65f)
        c.drawPath(path, pStrk)
    }

    private fun drawPodBg(c: Canvas, r: RectF, strk: Int) {
        val rad = r.height() * .5f; pFill.color = 0xC8121722.toInt(); c.drawRoundRect(r, rad, rad, pFill)
        pStrk.color = strk; pStrk.strokeWidth = dp((1.4f).toInt()); c.drawRoundRect(r, rad, rad, pStrk)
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
                    if (c.isStick) { if (!macroLocked && stickPid == -1) { stickPid = pid; listener?.onHapticTap(); updateStick(c, x, y); emit() } }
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
                if (pid == stickPid) { stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; emit(); invalidate() }
                btnPtrs.remove(pid)?.let { onBtn(it, false); invalidate() }
                if (act == MotionEvent.ACTION_CANCEL) { btnPtrs.clear(); podPtrs.clear(); stickPid = -1; sx = 0f; sy = 0f; lastSector = 8; emit(); invalidate() }
            }
        }
        return true
    }

    private fun hitPod(x: Float, y: Float) = when {
        podBt.contains(x, y) -> "BT"; mode == ControllerMode.ARCADE && podFlip.contains(x, y) -> "FLIP"
        mode == ControllerMode.ARCADE && !podTeam.isEmpty && podTeam.contains(x, y) -> "TEAM"; podSet.contains(x, y) -> "SET"; else -> null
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
        val sec = hatFromStick()
        if (sec != lastSector) { if (sec != 8) listener?.onHapticTap(); lastSector = sec }
    }

    private fun onBtn(id: String, down: Boolean) {
        if (id == "BACK") { listener?.onBackButtonChanged(down); return }
        if (id == "FF") {
            if (down) { fastForwardOn = !fastForwardOn; listener?.onFastForwardToggled(fastForwardOn) }
            return
        }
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
            "L2" -> MoveCatalog.BTN_L2; "R2" -> MoveCatalog.BTN_R2; "L3" -> MoveCatalog.BTN_L3; "R3" -> MoveCatalog.BTN_R3
            "COIN" -> MoveCatalog.BTN_COIN; "START" -> MoveCatalog.BTN_START; else -> 0
        }
        var hat = 8; var ax = 0; var ay = 0
        if (!macroLocked && stickPid != -1) {
            hat = hatFromStick()
            if (hat != 8) {
                if (useDpadNow()) {
                    val xy = MoveCatalog.hatToXy(hat); ax = xy.first; ay = xy.second
                } else {
                    val dz = deadzonePct / 100f; val sens = sensitivityPct / 100f; val mag = hypot(sx, sy)
                    if (mag >= dz) {
                        val adj = (((mag - dz) / (1f - dz).coerceAtLeast(.05f)) * sens).coerceIn(0f, 1f)
                        ax = ((sx / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                        ay = ((sy / mag) * adj * 127f).roundToInt().coerceIn(-127, 127)
                    }
                }
            }
        }
        if (btn != lastB || hat != lastH || ax != lastX || ay != lastY) {
            lastB = btn; lastH = hat; lastX = ax; lastY = ay
            listener?.onGamepadStateChanged(btn, hat, ax, ay)
        }
    }

    private fun alp(col: Int, a: Int) = Color.argb((Color.alpha(col) * a / 255).coerceIn(0, 255), Color.red(col), Color.green(col), Color.blue(col))
    private fun dp((v: Float).toInt()) = v * resources.displayMetrics.density
}
