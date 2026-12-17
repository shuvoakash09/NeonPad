package com.neonpad.gamepad

object Neon {
    const val CYAN = 0xFF00F0FF.toInt()
    const val MAGENTA = 0xFFFF2BD6.toInt()
    const val RED = 0xFFFF2A2A.toInt()
    const val YELLOW = 0xFFFFE600.toInt()
    const val GREEN = 0xFF22FF55.toInt()
    const val BLUE = 0xFF2D6BFF.toInt()
    const val GOLD = 0xFFFFA800.toInt()
    const val WHITE = 0xFFFFFFFF.toInt()
    const val SOFT_WHITE = 0xFFDDEEFF.toInt()
    const val STEEL = 0xFF9AA5B1.toInt()

    /** The 8 per-key swatches (index stored in the layout). */
    val SWATCHES = intArrayOf(CYAN, MAGENTA, RED, YELLOW, GREEN, BLUE, GOLD, WHITE)
    val SWATCH_NAMES = arrayOf("Cyan", "Magenta", "Red", "Yellow", "Green", "Blue", "Gold", "White")

    /** Procedural canvas background themes. */
    val THEME_NAMES = arrayOf("Cyber Grid", "Carbon Kevlar", "Synthwave Neon", "Arcade Steel", "AMOLED Stealth")

    private val ARCADE_KEYS = intArrayOf(RED, YELLOW, GREEN, BLUE) // A, B, C, D

    /** Accent used for fixed UI (settings icon, highlights). */
    fun themePrimary(theme: Int): Int = when (theme) {
        1 -> SOFT_WHITE
        2 -> MAGENTA
        3 -> BLUE
        4 -> GREEN
        else -> CYAN
    }

    fun themePreview(theme: Int): Int = themePrimary(theme)

    /** Default colour of a control for the given background theme. */
    fun themeColor(theme: Int, def: ControlDef): Int = when (theme) {
        1 -> when (def.role) {
            Role.FACE -> if (def.faceIdx in 0..3) ARCADE_KEYS[def.faceIdx] else SOFT_WHITE
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        2 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> MAGENTA
            Role.FACE -> GOLD
            else -> CYAN
        }
        3 -> when (def.role) {
            Role.DIR, Role.SHOULDER -> BLUE
            Role.FACE -> RED
            Role.MACRO -> GOLD
            else -> SOFT_WHITE
        }
        4 -> when (def.role) {
            Role.MACRO -> GREEN
            Role.SYSTEM -> STEEL
            else -> SOFT_WHITE
        }
        else -> when (def.role) {
            Role.FACE -> MAGENTA
            Role.MACRO -> YELLOW
            else -> CYAN
        }
    }
}
