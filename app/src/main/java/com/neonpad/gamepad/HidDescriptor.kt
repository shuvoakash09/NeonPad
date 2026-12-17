package com.neonpad.gamepad

/**
 * Standard Android gamepad HID descriptor (Generic Desktop / Game Pad).
 *
 * Report layout (Report ID 1, payload = 5 bytes, the ID is NOT part of the payload we send):
 *   byte 0..1 : 16 buttons (usage page 0x09, bit N = button N+1)
 *   byte 2    : low nibble = hat switch (0 = neutral, 1=N 2=NE 3=E 4=SE 5=S 6=SW 7=W 8=NW), high nibble padding
 *   byte 3    : Left stick X, signed -127..127
 *   byte 4    : Left stick Y, signed -127..127 (positive = down)
 *
 * Bit order (maps to Android generic.kl):
 *   0=A 1=B 2=C(spare) 3=X 4=Y 5=Z(spare) 6=L1 7=R1 8=L2 9=R2 10=Select 11=Start 12=Mode 13=L3 14=R3 15=spare
 */
object HidDescriptor {
    const val REPORT_ID = 1

    private val RAW = intArrayOf(
        0x05, 0x01,             // Usage Page (Generic Desktop)
        0x09, 0x05,             // Usage (Game Pad)
        0xA1, 0x01,             // Collection (Application)
        0x85, REPORT_ID,        //   Report ID
        // ---- 16 buttons ----
        0x05, 0x09,             //   Usage Page (Button)
        0x19, 0x01,             //   Usage Minimum (1)
        0x29, 0x10,             //   Usage Maximum (16)
        0x15, 0x00,             //   Logical Minimum (0)
        0x25, 0x01,             //   Logical Maximum (1)
        0x75, 0x01,             //   Report Size (1)
        0x95, 0x10,             //   Report Count (16)
        0x81, 0x02,             //   Input (Data, Var, Abs)
        // ---- Hat switch (D-Pad) ----
        0x05, 0x01,             //   Usage Page (Generic Desktop)
        0x09, 0x39,             //   Usage (Hat switch)
        0x15, 0x01,             //   Logical Minimum (1)
        0x25, 0x08,             //   Logical Maximum (8)
        0x35, 0x00,             //   Physical Minimum (0)
        0x46, 0x3B, 0x01,       //   Physical Maximum (315)
        0x65, 0x14,             //   Unit (Degrees)
        0x75, 0x04,             //   Report Size (4)
        0x95, 0x01,             //   Report Count (1)
        0x81, 0x42,             //   Input (Data, Var, Abs, Null state)
        0x65, 0x00,             //   Unit (None)
        0x75, 0x04,             //   Report Size (4)
        0x95, 0x01,             //   Report Count (1)
        0x81, 0x03,             //   Input (Const) - padding nibble
        // ---- Left analog stick X / Y ----
        0x05, 0x01,             //   Usage Page (Generic Desktop)
        0x09, 0x30,             //   Usage (X)
        0x09, 0x31,             //   Usage (Y)
        0x15, 0x81,             //   Logical Minimum (-127)
        0x25, 0x7F,             //   Logical Maximum (127)
        0x35, 0x00,             //   Physical Minimum (0)
        0x45, 0x00,             //   Physical Maximum (0)
        0x75, 0x08,             //   Report Size (8)
        0x95, 0x02,             //   Report Count (2)
        0x81, 0x02,             //   Input (Data, Var, Abs)
        0xC0                    // End Collection
    )

    val BYTES: ByteArray = ByteArray(RAW.size) { RAW[it].toByte() }
}

enum class HidState { STOPPED, NO_PERMISSION, BT_OFF, UNSUPPORTED, STARTING, READY, CONNECTING, CONNECTED, ERROR }

/** Process-wide status holder written by the service, read by the UI. */
object HidStatus {
    @Volatile
    var state: HidState = HidState.STOPPED
        private set

    @Volatile
    var message: String = "Service not running"
        private set

    @Volatile
    var deviceName: String? = null
        private set

    @Volatile
    var listener: (() -> Unit)? = null

    fun set(newState: HidState, msg: String, device: String? = null) {
        state = newState
        message = msg
        deviceName = device
        listener?.invoke()
    }

    val isConnected: Boolean get() = state == HidState.CONNECTED

    fun shortText(): String = when (state) {
        HidState.STOPPED -> "Stopped"
        HidState.NO_PERMISSION -> "Permission needed"
        HidState.BT_OFF -> "Bluetooth off"
        HidState.UNSUPPORTED -> "HID unsupported"
        HidState.STARTING -> "Starting..."
        HidState.READY -> "Tap to pair"
        HidState.CONNECTING -> "Connecting..."
        HidState.CONNECTED -> "Connected"
        HidState.ERROR -> "Error - tap"
    }
}
