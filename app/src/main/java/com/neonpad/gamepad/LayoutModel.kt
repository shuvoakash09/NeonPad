package com.neonpad.gamepad

import org.json.JSONArray
import org.json.JSONObject

enum class Mode { STANDARD, KOF }
enum class Kind { DPAD, JOY, BUTTON, MACRO, FLIP }
enum class Role { DIR, FACE, SHOULDER, SYSTEM, MACRO }

/** HID button bits (bit N of the 16-bit button field). */
object Btn {
    const val A = 1 shl 0
    const val B = 1 shl 1
    const val C = 1 shl 2          // spare
    const val X = 1 shl 3
    const val Y = 1 shl 4
    const val Z = 1 shl 5          // spare
    const val L1 = 1 shl 6
    const val R1 = 1 shl 7
    const val L2 = 1 shl 8
    const val R2 = 1 shl 9
    const val SELECT = 1 shl 10
    const val START = 1 shl 11
    const val BACK = 1 shl 12      // Back / Pause / Menu (Android BUTTON_MODE)
    const val L3 = 1 shl 13
    const val R3 = 1 shl 14
    const val SPARE15 = 1 shl 15

    val NAMES = arrayOf("A", "B", "C", "X", "Y", "Z", "L1", "R1", "L2", "R2", "SEL", "START", "BACK", "L3", "R3", "B15")
}

/** Direction bitmask helpers. */
object Dir {
    const val UP = 1
    const val DOWN = 2
    const val LEFT = 4
    const val RIGHT = 8

    fun mirror(d: Int): Int {
        var r = d and (LEFT or RIGHT).inv()
        if ((d and LEFT) != 0) r = r or RIGHT
        if ((d and RIGHT) != 0) r = r or LEFT
        return r
    }

    /** HID hat value: 0 = neutral, 1=N 2=NE 3=E 4=SE 5=S 6=SW 7=W 8=NW */
    fun hat(d: Int): Int = when (d) {
        UP -> 1
        UP or RIGHT -> 2
        RIGHT -> 3
        DOWN or RIGHT -> 4
        DOWN -> 5
        DOWN or LEFT -> 6
        LEFT -> 7
        UP or LEFT -> 8
        else -> 0
    }
}

/**
 * Static definition of a control. x/y are normalized (0..1) centre positions inside the safe area,
 * size is the control height as a fraction of the safe-area height.
 * For Kind.MACRO the [mask] field holds the macro tier: 0 = DM, 1 = SDM, 2 = HSDM.
 */
class ControlDef(
    val id: String,
    val label: String,
    val kind: Kind,
    val role: Role,
    val mask: Int,
    val size: Float,
    val aspect: Float,
    val x: Float,
    val y: Float,
    val faceIdx: Int = -1,
    val visible: Boolean = true,
    val color: Int = -1
)

object Controls {

    private fun sys(id: String, label: String, mask: Int, x: Float) =
        ControlDef(id, label, Kind.BUTTON, Role.SYSTEM, mask, 0.085f, 2.3f, x, 0.09f)

    private fun back() = sys("back", "BACK", Btn.BACK, 0.40f)
    private fun coin() = sys("coin", "COIN", Btn.SELECT, 0.50f)
    private fun start() = sys("start", "START", Btn.START, 0.60f)

    val STANDARD: List<ControlDef> = listOf(
        ControlDef("dpad", "D-PAD", Kind.DPAD, Role.DIR, 0, 0.52f, 1f, 0.14f, 0.66f),
        ControlDef("a", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.17f, 1f, 0.86f, 0.77f, faceIdx = 0),
        ControlDef("b", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.17f, 1f, 0.922f, 0.64f, faceIdx = 1),
        ControlDef("x", "X", Kind.BUTTON, Role.FACE, Btn.X, 0.17f, 1f, 0.798f, 0.64f, faceIdx = 2),
        ControlDef("y", "Y", Kind.BUTTON, Role.FACE, Btn.Y, 0.17f, 1f, 0.86f, 0.51f, faceIdx = 3),
        ControlDef("l2", "L2", Kind.BUTTON, Role.SHOULDER, Btn.L2, 0.12f, 1.7f, 0.065f, 0.24f),
        ControlDef("l1", "L1", Kind.BUTTON, Role.SHOULDER, Btn.L1, 0.12f, 1.7f, 0.185f, 0.24f),
        ControlDef("r1", "R1", Kind.BUTTON, Role.SHOULDER, Btn.R1, 0.12f, 1.7f, 0.815f, 0.24f),
        ControlDef("r2", "R2", Kind.BUTTON, Role.SHOULDER, Btn.R2, 0.12f, 1.7f, 0.935f, 0.24f),
        ControlDef("l3", "L3", Kind.BUTTON, Role.SHOULDER, Btn.L3, 0.13f, 1f, 0.30f, 0.80f, visible = false),
        ControlDef("r3", "R3", Kind.BUTTON, Role.SHOULDER, Btn.R3, 0.13f, 1f, 0.70f, 0.80f, visible = false),
        back(),
        coin(),
        start()
    )

    val KOF: List<ControlDef> = listOf(
        ControlDef("joy", "JOYSTICK", Kind.JOY, Role.DIR, 0, 0.58f, 1f, 0.17f, 0.64f),
        ControlDef("ka", "A", Kind.BUTTON, Role.FACE, Btn.A, 0.21f, 1f, 0.58f, 0.78f, faceIdx = 0),
        ControlDef("kb", "B", Kind.BUTTON, Role.FACE, Btn.B, 0.21f, 1f, 0.69f, 0.72f, faceIdx = 1),
        ControlDef("kc", "C", Kind.BUTTON, Role.FACE, Btn.X, 0.21f, 1f, 0.80f, 0.66f, faceIdx = 2),
        ControlDef("kd", "D", Kind.BUTTON, Role.FACE, Btn.Y, 0.21f, 1f, 0.91f, 0.60f, faceIdx = 3),
        ControlDef("kab", "AB", Kind.BUTTON, Role.FACE, Btn.A or Btn.B, 0.12f, 1f, 0.635f, 0.58f),
        ControlDef("kbc", "BC", Kind.BUTTON, Role.FACE, Btn.B or Btn.X, 0.12f, 1f, 0.745f, 0.52f),
        ControlDef("kcd", "CD", Kind.BUTTON, Role.FACE, Btn.X or Btn.Y, 0.12f, 1f, 0.855f, 0.46f),
        ControlDef("dm", "DM", Kind.MACRO, Role.MACRO, 0, 0.17f, 1f, 0.42f, 0.76f, color = 0),
        ControlDef("sdm", "SDM", Kind.MACRO, Role.MACRO, 1, 0.17f, 1f, 0.42f, 0.56f, color = 1),
        ControlDef("hsdm", "HSDM", Kind.MACRO, Role.MACRO, 2, 0.17f, 1f, 0.42f, 0.36f, color = 6),
        ControlDef("flip", "FLIP", Kind.FLIP, Role.MACRO, 0, 0.11f, 1f, 0.48f, 0.92f, visible = false),
        back(),
        coin(),
        start()
    )

    fun defs(m: Mode): List<ControlDef> = if (m == Mode.STANDARD) STANDARD else KOF

    fun defaults(m: Mode): MutableList<ControlSpec> = defs(m).map { ControlSpec.default(it) }.toMutableList()
}

/** User-editable, persisted state of one control. */
class ControlSpec(
    val id: String,
    var x: Float,
    var y: Float,
    var scale: Float = 1f,
    var color: Int = -1,          // -1 = theme colour, 0..7 = swatch index
    var visible: Boolean = true,
    var turbo: Boolean = false,
    var alpha: Float = 1f
) {
    fun toJson(): JSONObject = JSONObject()
        .put("id", id)
        .put("x", x.toDouble())
        .put("y", y.toDouble())
        .put("s", scale.toDouble())
        .put("c", color)
        .put("v", visible)
        .put("t", turbo)
        .put("a", alpha.toDouble())

    companion object {
        fun default(d: ControlDef) = ControlSpec(d.id, d.x, d.y, 1f, d.color, d.visible, false, 1f)

        fun fromJson(o: JSONObject, d: ControlDef): ControlSpec {
            val c = o.optInt("c", d.color)
            return ControlSpec(
                d.id,
                o.optDouble("x", d.x.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("y", d.y.toDouble()).toFloat().coerceIn(0f, 1f),
                o.optDouble("s", 1.0).toFloat().coerceIn(0.4f, 2.5f),
                if (c in 0..7) c else -1,
                o.optBoolean("v", d.visible),
                o.optBoolean("t", false),
                o.optDouble("a", 1.0).toFloat().coerceIn(0.15f, 1f)
            )
        }
    }
}

/** A complete layout profile (both modes + global values + background theme). */
class Profile(
    var standard: MutableList<ControlSpec> = Controls.defaults(Mode.STANDARD),
    var kof: MutableList<ControlSpec> = Controls.defaults(Mode.KOF),
    var theme: Int = 0,
    var haptic: Int = 60,
    var deadzone: Float = 0.08f,
    var sensitivity: Float = 1f,
    var neon: Float = 1f
) {
    fun specs(m: Mode): MutableList<ControlSpec> = if (m == Mode.STANDARD) standard else kof

    fun resetGlobals() {
        haptic = 60
        deadzone = 0.08f
        sensitivity = 1f
        neon = 1f
    }

    fun toJson(): JSONObject {
        val std = JSONArray()
        for (s in standard) std.put(s.toJson())
        val k = JSONArray()
        for (s in kof) k.put(s.toJson())
        return JSONObject()
            .put("app", "NeonPad")
            .put("version", VERSION)
            .put("theme", theme)
            .put("haptic", haptic)
            .put("deadzone", deadzone.toDouble())
            .put("sensitivity", sensitivity.toDouble())
            .put("neon", neon.toDouble())
            .put("standard", std)
            .put("kof", k)
    }

    companion object {
        const val VERSION = 2

        private fun merge(arr: JSONArray?, mode: Mode): MutableList<ControlSpec> {
            val byId = HashMap<String, JSONObject>()
            if (arr != null) {
                for (i in 0 until arr.length()) {
                    val j = arr.optJSONObject(i) ?: continue
                    byId[j.optString("id")] = j
                }
            }
            return Controls.defs(mode).map { d ->
                val j = byId[d.id]
                if (j != null) ControlSpec.fromJson(j, d) else ControlSpec.default(d)
            }.toMutableList()
        }

        /** Throws IllegalArgumentException when the JSON is not a NeonPad layout. */
        fun fromJson(o: JSONObject): Profile {
            if (!o.has("standard") && !o.has("kof")) throw IllegalArgumentException("Not a NeonPad layout")
            val ver = o.optInt("version", 1)
            // Layouts saved by version 1 used a different control set: start those from the new defaults.
            val std = if (ver >= 2) merge(o.optJSONArray("standard"), Mode.STANDARD) else Controls.defaults(Mode.STANDARD)
            val kof = if (ver >= 2) merge(o.optJSONArray("kof"), Mode.KOF) else Controls.defaults(Mode.KOF)
            return Profile(
                std,
                kof,
                if (ver >= 2) o.optInt("theme", 0).coerceIn(0, 4) else 0,
                o.optInt("haptic", 60).coerceIn(0, 100),
                o.optDouble("deadzone", 0.08).toFloat().coerceIn(0f, 0.4f),
                o.optDouble("sensitivity", 1.0).toFloat().coerceIn(0.5f, 2f),
                o.optDouble("neon", 1.0).toFloat().coerceIn(0.3f, 1f)
            )
        }
    }
}
