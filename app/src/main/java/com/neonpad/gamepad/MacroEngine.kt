package com.neonpad.gamepad

import android.os.Handler
import android.os.Looper
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin

data class GameSpec(val id: String, val chip: String, val supers: List<String?>, val hasAbc: Boolean, val roster: List<String>)

object MoveCatalog {
    const val BTN_A = 0x0001; const val BTN_B = 0x0002; const val BTN_C = 0x0008; const val BTN_D = 0x0010
    const val BTN_X = 0x0008; const val BTN_Y = 0x0010; const val BTN_L1 = 0x0040; const val BTN_R1 = 0x0080
    const val BTN_L2 = 0x0100; const val BTN_R2 = 0x0200
    const val BTN_COIN = 0x0400
    const val BTN_START = 0x0800
    const val BTN_L3 = 0x2000
    const val BTN_R3 = 0x4000
    const val KEY_SPACE = 0x2C
    const val KEY_F2 = 0x3B
    const val KEY_F4 = 0x3D

    private val k2k2 = listOf("KYO","IOR","K-99","KUL","ANG","MAI","TER","RYO","ROB","YUR","ATH","KEN","BAO","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","WHP","VAN","RAM","SET","CHR","SHR","YSH","O-CH","O-SH","O-YS","MRY","YAM","BIL","RUG","O-RU","GEE","KRA","MRB","MAX","TAK","HIN","JHN")
    val games = listOf(
        GameSpec("97","'97",listOf("DM","SDM",null),false,listOf("KYO","IOR","TER","RYO","ROB","YUR","ATH","KEN","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","MRY","YAM","BIL","CHR","SHR","YSH","O-CH","O-SH","O-YS","O-IO","O-LE","MAI","CHI","SHN","RUG")),
        GameSpec("98","'98",listOf("DM","SDM",null),false,listOf("KYO","IOR","TER","RYO","ROB","YUR","ATH","KEN","KIM","CHO","CHA","BEN","DAI","GOR","LEO","RAL","CLK","MRY","YAM","BIL","CHR","SHR","YSH","O-CH","O-SH","O-YS","MAI","CHI","SHN","TAK","SAI","HEI","LUC","BRI","RUG","O-RU","O-IO","O-LE")),
        GameSpec("99","'99",listOf("DM","SDM",null),false,listOf("K'","MAX","BEN","SHN","KYO","IOR","TER","RYO","ROB","YUR","TAK","ATH","KEN","BAO","KIM","CHO","CHA","JHN","LEO","RAL","CLK","WHP","MAI","MRY","KAS","XIQ","KRZ","KY1","KY2")),
        GameSpec("2001","2001",listOf("DM","SDM",null),false,listOf("K'","MAX","WHP","LIN","KYO","IOR","BEN","DAI","TER","RYO","ROB","YUR","TAK","ATH","KEN","BAO","KIM","CHO","CHA","MAY","LEO","RAL","CLK","MAI","MRY","HIN","XIQ","K-99","KUL","ANG","FOX","IGN","ZER","HEI","VAN","RAM","SET")),
        GameSpec("2002","2002",listOf("DM","SDM","HSDM"),true,k2k2),
        GameSpec("2002-3rd","2002-3rd",listOf("DM","SDM","HSDM"),true,k2k2+listOf("ORO","O-IO","O-LE","KUS","IGN","ZER","KRI")),
        GameSpec("2003","2003",listOf("DM","LDM",null),false,listOf("ASH","DUO","SHN","KYO","IOR","TER","RYO","MAI","K-99","KUL","MUK","ADL","MKI","CHI")),
        GameSpec("2004","2004",listOf("DM","SDM","HSDM"),true,(listOf("KUS","KYO","IOR","K-99","O-RU","O-CH","O-SH","O-YS","GEE","KRA","MRB","O-IO","O-LE")+k2k2).distinct()),
        GameSpec("2005","2005 (10th)",listOf("DM","SDM","HSDM"),true,(listOf("KYO","IOR","K-99","KUL","KUS","O-IO","O-LE","O-RU","ORO","IGN","ZER","KRI")+k2k2).distinct()),
        GameSpec("XI","XI",listOf("DM","SDM","LDM"),false,listOf("ASH","OSW","ELI","KYO","IOR","TER","RYO","K-99","KUL","GEE","MRB","MAG","SHI","TIZ","B-JN")),
        GameSpec("ROD","ROD",listOf("DM","SDM",null),false,listOf("BIL","JIM","LYN","RAD","ANN","CAS","ONI","PEP","PUK","SON","ELZ","MRJ","ABO","JOH")),
        GameSpec("SF","Street Fighter",listOf("SP1","SP2","SUPER"),false,listOf("RYU","KEN","AKU","CHU","GUI","SAG","MBI","CAM","ZAN","DHA","VEG","BLK")),
        GameSpec("DD","Double Dragon",listOf("SP1","SP2","HYPER"),false,listOf("BIL","JIM","ABO","BUR","MAR","SHU")),
        GameSpec("S3","Sengoku 3",listOf("SP1","SP2","OUGI"),false,listOf("KAG","FAL","KON","RED","BYA","OKU"))
    )

    private const val QQ = "D DF R D DF R"
    private const val QH = "D DB L D DF R"
    private const val HQ = "D DF R DF D DB L"
    private const val GR = "R DF D DB L R DF D DB L"
    private const val PG = "D DB L DB R"
    private const val KW = "L R DF D DB L"
    private fun t(a: String, b: String, c: String) = Triple(a, b, c)

    private val kofMoves = mapOf(
        "KYO" to t("$QH A","$QH AC","$QQ BD"), "IOR" to t("$HQ A","$HQ AC","$QH L R L R AC"),
        "K-99" to t("$QQ A","$QQ AC","$KW R BD"), "K'" to t("$QQ A","$HQ AC","$QQ BD"),
        "KUL" to t("$QQ A","$QQ AC","$QQ BD"), "ANG" to t("$KW B","$KW BD","$HQ AC"),
        "MAI" to t("$QH B","$QH BD","D B C R B"), "TER" to t("$PG A","$PG AC","$QQ BD"),
        "RYO" to t("$HQ A","$HQ AC","$QQ BD"), "ROB" to t("$HQ B","$HQ BD","$QH AC"),
        "YUR" to t("$QQ A","$QQ AC","$QH BD"), "ATH" to t("$QH A","$QH AC","$HQ BD"),
        "KEN" to t("$QQ A","$QQ AC","$HQ BD"), "BAO" to t("$QQ A","$QQ AC","D DB L D DB L BD"),
        "KIM" to t("$PG B","$PG BD","$QQ BD"), "CHO" to t("$HQ A","$HQ AC","$QQ AC"),
        "CHA" to t("$QQ A","$QQ AC","$QH BD"), "BEN" to t("$QQ A","$QQ AC","$QH BD"),
        "DAI" to t("$GR A","$GR AC","$QH BD"), "GOR" to t("$GR A","$GR AC","D DB L D DB L BD"),
        "LEO" to t("$QH B","$QH BD","$HQ BD"), "RAL" to t("$HQ A","$HQ AC","$QH BD"),
        "CLK" to t("$GR A","$GR AC","$QH BD"), "WHP" to t("$QH A","$QH AC","$KW BD"),
        "VAN" to t("$QQ A","$QQ AC","$QH BD"), "RAM" to t("$GR B","$GR BD","$QH AC"),
        "SET" to t("$QQ A","$QQ AC","$HQ BD"), "CHR" to t("$QQ A","$QQ AC","$QH BD"),
        "SHR" to t("$QQ B","$QQ BD","$QH AC"), "YSH" to t("$QH A","$QH AC","$QQ BD"),
        "O-CH" to t("$QQ A","$QQ AC","$QH BD"), "O-SH" to t("$QQ B","$QQ BD","$QH AC"),
        "O-YS" to t("$QQ A","$QQ AC","$QH BD"), "MRY" to t("$QQ B","$QQ BD","$QH AC"),
        "YAM" to t("$QQ A","$QQ AC","$HQ BD"), "BIL" to t("$QQ A","$QQ AC","$QH BD"),
        "RUG" to t("$HQ B","$HQ BD","$KW R AC"), "O-RU" to t("$HQ B","$HQ BD","$KW R AC"),
        "GEE" to t("DB R DF D DB L DF B","DB R DF D DB L DF BD","$QH AC"),
        "KRA" to t("$KW A","$KW AC","$QQ BD"), "MRB" to t("$QH A","$QH AC","$QQ BD"),
        "MAX" to t("$QQ A","$QQ AC","$QH BD"), "TAK" to t("$QQ A","$QQ AC","R L DB D DF R BD"),
        "HIN" to t("$QQ B","$QQ BD","$QH AC"), "JHN" to t("$QQ B","$QQ BD","$QH AC"),
        "ORO" to t("$QQ A","$QQ AC","$QH BD"), "O-IO" to t("$HQ A","$HQ AC","$QH BD"),
        "O-LE" to t("$QH B","$QH BD","$HQ AC"), "KUS" to t("$QH A","$QH AC","$QQ BD"),
        "IGN" to t("$QQ A","$QQ AC","$QH BD"), "ZER" to t("$QQ A","$QQ AC","$QH BD"),
        "KRI" to t("$QQ A","$QQ AC","$QH BD"), "ASH" to t("$QQ A","$QQ AC","A B R C D"),
        "DUO" to t("$QQ A","$QQ AC","$QH BD"), "SHN" to t("$QQ A","$QQ AC","$HQ BD"),
        "MUK" to t("$QQ A","$QQ AC","$QH BD"), "ADL" to t("$QQ B","$QQ BD","$HQ AC"),
        "MKI" to t("$QQ A","$QQ AC","$QH BD"), "CHI" to t("$QH A","$QH AC","$QQ BD"),
        "OSW" to t("$QQ A","$QQ AC","$QH BD"), "ELI" to t("$QQ A","$QQ AC","$QQ BD"),
        "MAG" to t("$QQ A","$QQ AC","$QH BD"), "SHI" to t("$QQ A","$QQ AC","$QH BD"),
        "TIZ" to t("$GR A","$GR AC","$QH BD"), "B-JN" to t("$QQ B","$QQ BD","$QH AC")
    )

    private val sfMoves = mapOf(
        "RYU" to t("D DF R C","R D DF C","$QQ C"), "KEN" to t("D DF R C","R D DF C","$QQ C"),
        "AKU" to t("D DF R C","R D DF C","A A R B C"), "CHU" to t("L R C","D U B","L R L R B"),
        "GUI" to t("L R C","D U D","L R L R B"), "SAG" to t("D DF R C","R D DF B","$QQ C"),
        "MBI" to t("L R C","L R D","L R L R B"), "CAM" to t("D DF R B","R D DF B","$QQ B"),
        "ZAN" to t("R DF D DB L UB U UF C","A B","R DF D DB L UB U UF R DF D DB L A"),
        "DHA" to t("D DF R C","R DF D DB L A","$QQ C"), "VEG" to t("L R C","D U D","L R L R B"),
        "BLK" to t("L R C","D U D","L R L R C")
    )

    fun getGame(id: String): GameSpec? = games.firstOrNull { it.id == id }

    fun getDefaultMoves(gameId: String, fighter: String): List<String> {
        val spec = getGame(gameId) ?: return listOf("", "", "")
        val mv = when (gameId) {
            "SF" -> sfMoves[fighter] ?: t("D DF R C","R D DF C","$QQ C")
            "DD" -> t("D DF R B","D DB L B","$QQ C")
            "S3" -> t("D DF R A","D DB L B","$QQ C")
            "ROD" -> kofMoves[fighter] ?: t("$QQ A","$QQ AC","")
            else -> kofMoves[fighter] ?: t("$QQ A","$QQ AC","$QH BD")
        }
        return listOf(
            if (spec.supers[0] != null) mv.first else "",
            if (spec.supers[1] != null) mv.second else "",
            if (spec.supers[2] != null) (mv.third.ifEmpty { mv.second }) else ""
        )
    }

    fun hatToXy(hat: Int): Pair<Int, Int> {
        if (hat !in 0..7) return 0 to 0
        val rad = (hat - 2) * (Math.PI / 4.0)
        return (cos(rad) * 127.0).roundToInt().coerceIn(-127, 127) to (sin(rad) * 127.0).roundToInt().coerceIn(-127, 127)
    }
}

class MacroEngine(private val onFrame: (Int, Int, Int, Int) -> Unit, private val onState: (Boolean) -> Unit) {
    private val macroHandler = Handler(Looper.getMainLooper())
    private val tasks = mutableListOf<Runnable>()
    var isRunning = false; private set

    fun play(seq: String, flip: Boolean) {
        stop()
        val steps = compile(seq, flip)
        if (steps.isEmpty()) return
        isRunning = true; onState(true)
        var t = 0L
        for (s in steps) {
            val (ax, ay) = MoveCatalog.hatToXy(s.second)
            val r = Runnable { onFrame(s.first, s.second, ax, ay) }
            tasks.add(r); macroHandler.postDelayed(r, t); t += s.third
        }
        val end = Runnable { onFrame(0, 8, 0, 0); isRunning = false; tasks.clear(); onState(false) }
        tasks.add(end); macroHandler.postDelayed(end, t)
    }

    fun stop() {
        tasks.forEach { macroHandler.removeCallbacks(it) }; tasks.clear()
        if (isRunning) { isRunning = false; onFrame(0, 8, 0, 0); onState(false) }
    }

    private fun compile(seq: String, flip: Boolean): List<Triple<Int, Int, Long>> {
        val raw = seq.trim().uppercase().replace(",", " ").split(Regex("\\s+")).filter { it.isNotEmpty() }
        val out = mutableListOf<Triple<Int, Int, Long>>()
        for (i in raw.indices) {
            val tk = raw[i]
            if (tk == "WAIT" || tk == "N") { out.add(Triple(0, 8, 40L)); continue }
            var hat = 8; var btn = 0
            for (p in tk.split("+")) {
                val h = parseHat(p, flip)
                if (h != -1) hat = h else btn = btn or parseBtns(p)
            }
            out.add(Triple(btn, hat, if (i == raw.lastIndex && btn != 0) 40L else 39L))
            if (btn != 0 && i < raw.lastIndex) out.add(Triple(0, 8, 38L))
        }
        return out
    }

    private fun parseHat(tk: String, flip: Boolean): Int {
        val t = if (!flip) tk else when (tk) {
            "L" -> "R"; "R" -> "L"; "DF", "DR" -> "DB"; "DB", "DL" -> "DF"; "UF", "UR" -> "UB"; "UB", "UL" -> "UF"; else -> tk
        }
        return when (t) {
            "U" -> 0; "UR", "UF" -> 1; "R" -> 2; "DR", "DF" -> 3; "D" -> 4; "DL", "DB" -> 5; "L" -> 6; "UL", "UB" -> 7; else -> -1
        }
    }

    private fun parseBtns(tk: String): Int {
        var m = 0
        for (c in tk) m = m or when (c) {
            'A' -> MoveCatalog.BTN_A; 'B' -> MoveCatalog.BTN_B; 'C' -> MoveCatalog.BTN_C; 'D' -> MoveCatalog.BTN_D
            'X' -> MoveCatalog.BTN_X; 'Y' -> MoveCatalog.BTN_Y; else -> 0
        }
        return m
    }
}
