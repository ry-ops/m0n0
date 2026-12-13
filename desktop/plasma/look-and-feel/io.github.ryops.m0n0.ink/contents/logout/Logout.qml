/*
    m0n0 logout screen (ksmserver-logout-greeter): ink or paper, the style
    board's sphere, numbered choices in 1px frames, one rule.
    SPDX-License-Identifier: MIT
*/
import QtQuick
import QtQuick.Shapes
import org.kde.coreaddons as KCoreAddons
import org.kde.plasma.private.sessions
import "leave.js" as Leave

Item {
    id: root
    width: screenGeometry.width
    height: screenGeometry.height

    // the greeter connects to these
    signal logoutRequested()
    signal haltRequested()
    signal haltUpdateRequested()
    signal suspendRequested(int spdMethod)
    signal rebootRequested()
    signal rebootRequested2(int opt)
    signal rebootUpdateRequested()
    signal cancelRequested()
    signal lockScreenRequested()
    signal cancelSoftwareUpdateRequested()

    readonly property color bg: "#231F20"
    readonly property color ink: "#FFFFFF"
    readonly property color dim: "#BDBABA"
    readonly property color rule: "#5C5859"
    readonly property real u: Math.max(0.75, height / 1080)

    KCoreAddons.KUser { id: kuser }

    // Other sessions, for the "may lose work" warning
    SessionsModel {
        id: otherSessions
        includeUnusedSessions: false
        includeOwnSession: false
    }

    readonly property bool showAll: sdtype === ShutdownType.ShutdownTypeDefault
    readonly property string verb: sdtype === ShutdownType.ShutdownTypeReboot ? "RESTART"
        : sdtype === ShutdownType.ShutdownTypeHalt ? "SHUT DOWN"
        : sdtype === ShutdownType.ShutdownTypeNone ? "LOG OUT" : "LEAVE"

    // The choices Breeze offers, in its order, numbered as shown.
    readonly property var choices: {
        const c = [];
        if (spdMethods.SuspendState && showAll)
            c.push({ key: "sleep", text: "SLEEP" });
        if (spdMethods.HibernateState && showAll)
            c.push({ key: "hibernate", text: "HIBERNATE" });
        if (maysd && (sdtype === ShutdownType.ShutdownTypeReboot || showAll)) {
            if (softwareUpdatePending)
                c.push({ key: "rebootUpdate", text: "UPDATE AND RESTART" });
            c.push({ key: "reboot", text: "RESTART" });
        }
        if (maysd && (sdtype === ShutdownType.ShutdownTypeHalt || showAll)) {
            if (softwareUpdatePending)
                c.push({ key: "haltUpdate", text: "UPDATE AND SHUT DOWN" });
            c.push({ key: "halt", text: "SHUT DOWN" });
        }
        if (canLogout && (sdtype === ShutdownType.ShutdownTypeNone || showAll))
            c.push({ key: "logout", text: "LOG OUT" });
        c.push({ key: "cancel", text: "CANCEL" });
        return c;
    }
    // what the countdown runs, and which choice has focus first
    readonly property string countdownKey: sdtype === ShutdownType.ShutdownTypeReboot ? (softwareUpdatePending ? "rebootUpdate" : "reboot")
        : sdtype === ShutdownType.ShutdownTypeHalt ? (softwareUpdatePending ? "haltUpdate" : "halt") : "logout"
    readonly property string focusKey: showAll ? "halt" : countdownKey

    function run(key) {
        switch (key) {
        case "sleep": return root.suspendRequested(2);
        case "hibernate": return root.suspendRequested(4);
        case "rebootUpdate": return root.rebootUpdateRequested();
        case "reboot": return root.rebootRequested();
        case "haltUpdate": return root.haltUpdateRequested();
        case "halt": return root.haltRequested();
        case "logout": return root.logoutRequested();
        default: return root.cancelRequested();
        }
    }

    // Logging out, restarting or shutting down on their own after 30 s,
    // unless a key is pressed (on any screen) or everything is offered.
    readonly property int timeout: 30
    property int remaining: timeout
    Timer {
        id: countdown
        running: !root.showAll
        repeat: true
        interval: 1000
        onTriggered: if (--root.remaining <= 0) { running = false; root.run(root.countdownKey); }
        Component.onCompleted: Leave.onStop(() => { countdown.running = false; })
    }

    Shortcut { sequence: "Escape"; onActivated: root.cancelRequested() }

    Rectangle { anchors.fill: parent; color: root.bg }
    MouseArea { anchors.fill: parent; onClicked: root.cancelRequested() }

    // ----------------------------------------------------------- sphere
    // The style board's sphere, as assets/readme/m0n0-board-*.svg animates
    // it and where the m0n0 motion wallpaper draws it.
    readonly property real sphereR: height * 0.30
    property real t: 0
    FrameAnimation {
        running: root.visible
        onTriggered: { root.t += frameTime; root.drawSphere(); }
    }
    property string sFront: ""
    property string sBack: ""
    function f(v) { return v.toFixed(1); }
    function rot(cx, cy, c, s, x, y) { return [cx + x * c - y * s, cy + x * s + y * c]; }
    function boardRing(fr) {
        const la = (fr * 2 - 1) * Math.PI / 2 * 0.98, e = 0.38;
        const rx = 100 * Math.cos(la);
        const r1 = v => Math.round(v * 10) / 10;
        return [r1(rx), r1(rx * Math.sin(e)), r1(-100 * Math.sin(la) * Math.cos(e))];
    }
    readonly property var boardKeys: {
        const k = [];
        for (let i = 0; i <= 48; i++) k.push(boardRing(i / 48));
        return k;
    }
    function drawSphere() {
        const cx = width * 0.68, cy = height * 0.48, R = sphereR, n = 11, step = 2.6, dur = n * step;
        if (R < 2) return;
        const u = R / 100, a = -24 * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
        let front = "M" + f(cx - R) + " " + f(cy) + "A" + f(R) + " " + f(R) + " 0 1 0 " + f(cx + R) + " " + f(cy)
                  + "A" + f(R) + " " + f(R) + " 0 1 0 " + f(cx - R) + " " + f(cy);
        let back = "";
        for (let i = 0; i < n; i++) {
            const p = ((((t + i * step) % dur) + dur) % dur) / dur * 48;
            const k = Math.min(47, Math.floor(p)), w = p - k;
            const A = boardKeys[k], B = boardKeys[k + 1];
            const rx = (A[0] + (B[0] - A[0]) * w) * u, ry = (A[1] + (B[1] - A[1]) * w) * u;
            const y = (A[2] + (B[2] - A[2]) * w) * u;
            const p0 = rot(cx, cy, c, s, -rx, y), p1 = rot(cx, cy, c, s, rx, y);
            const arc = "A" + f(rx) + " " + f(ry) + " -24 0 ";
            front += "M" + f(p0[0]) + " " + f(p0[1]) + arc + "0 " + f(p1[0]) + " " + f(p1[1]);
            back  += "M" + f(p0[0]) + " " + f(p0[1]) + arc + "1 " + f(p1[0]) + " " + f(p1[1]);
        }
        sFront = front; sBack = back;
    }
    Component.onCompleted: drawSphere()
    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.GeometryRenderer
        layer.enabled: true
        layer.samples: 4
        ShapePath {
            strokeColor: root.ink
            strokeWidth: 0.6 * root.sphereR / 100
            fillColor: "transparent"
            strokeStyle: ShapePath.DashLine
            dashPattern: [2.2 / 0.6, 2.2 / 0.6]
            PathSvg { path: root.sBack }
        }
        ShapePath {
            strokeColor: root.ink
            strokeWidth: 0.6 * root.sphereR / 100
            fillColor: "transparent"
            PathSvg { path: root.sFront }
        }
    }

    // ------------------------------------------------------------- text
    component Label: Text {
        color: root.ink
        font.family: "Titillium Web"
        font.pixelSize: Math.round(15 * root.u)
        font.letterSpacing: 0.5
        textFormat: Text.PlainText
    }

    component Choice: Rectangle {
        id: choice
        property string label
        property int number
        signal activated()
        readonly property bool lit: activeFocus || hover.containsMouse || hover.pressed
        width: Math.round(420 * root.u)
        height: Math.round(44 * root.u)
        color: lit ? root.ink : "transparent"
        border.width: 1
        border.color: lit ? root.ink : root.rule
        activeFocusOnTab: true
        Label {
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: Math.round(14 * root.u)
            text: choice.label
            font.weight: Font.DemiBold
            color: choice.lit ? root.bg : root.ink
        }
        Label {
            anchors.verticalCenter: parent.verticalCenter
            anchors.right: parent.right
            anchors.rightMargin: Math.round(14 * root.u)
            text: String(choice.number).padStart(3, "0")
            font.pixelSize: Math.round(12 * root.u)
            color: choice.lit ? root.bg : root.dim
        }
        MouseArea {
            id: hover
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: choice.activated()
        }
        Keys.onPressed: event => {
            Leave.stop();
            switch (event.key) {
            case Qt.Key_Return: case Qt.Key_Enter: case Qt.Key_Space:
                choice.activated(); event.accepted = true; break;
            case Qt.Key_Down: case Qt.Key_Right:
                choice.nextItemInFocusChain(true).forceActiveFocus(); event.accepted = true; break;
            case Qt.Key_Up: case Qt.Key_Left:
                choice.nextItemInFocusChain(false).forceActiveFocus(); event.accepted = true; break;
            }
        }
    }

    component Warning: Rectangle {
        property alias text: warn.text
        width: Math.round(420 * root.u)
        height: warn.implicitHeight + Math.round(16 * root.u)
        color: root.ink
        Label {
            id: warn
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.right: parent.right
            anchors.leftMargin: Math.round(10 * root.u)
            anchors.rightMargin: Math.round(10 * root.u)
            wrapMode: Text.WordWrap
            font.weight: Font.DemiBold
            color: root.bg
        }
    }

    Column {
        anchors.left: parent.left
        anchors.leftMargin: Math.round(120 * root.u)
        anchors.verticalCenter: parent.verticalCenter
        spacing: Math.round(30 * root.u)

        Label { text: "002 / " + root.verb; color: root.dim; font.pixelSize: Math.round(13 * root.u) }
        Label {
            text: ">" + (kuser.loginName ? kuser.loginName.toUpperCase() : "M0N0") + "_"
            font.pixelSize: Math.round(48 * root.u)
            font.weight: Font.DemiBold
            font.letterSpacing: 1
        }
        Label {
            visible: countdown.running
            color: root.dim
            text: (sdtype === ShutdownType.ShutdownTypeReboot ? (softwareUpdatePending ? "UPDATING AND RESTARTING" : "RESTARTING")
                 : sdtype === ShutdownType.ShutdownTypeHalt ? (softwareUpdatePending ? "UPDATING AND SHUTTING DOWN" : "SHUTTING DOWN")
                 : "LOGGING OUT") + " IN " + root.remaining + " S"
        }
        Warning {
            visible: otherSessions.count > 0 && (sdtype !== ShutdownType.ShutdownTypeNone || root.showAll)
            text: "[!!] " + otherSessions.count + (otherSessions.count === 1 ? " OTHER USER IS" : " OTHER USERS ARE")
                + " LOGGED IN AND MAY LOSE WORK"
        }
        Label {
            visible: rebootToFirmwareSetup || rebootToBootLoaderMenu || rebootToBootLoaderEntry != ""
            width: Math.round(420 * root.u)
            wrapMode: Text.WordWrap
            color: root.dim
            text: rebootToFirmwareSetup ? "RESTART OPENS THE FIRMWARE SETUP"
                : rebootToBootLoaderMenu ? "RESTART OPENS THE BOOT MENU"
                : "RESTART STARTS " + String(rebootToBootLoaderEntry).toUpperCase()
        }
        Column {
            spacing: Math.round(10 * root.u)
            Repeater {
                id: choiceList
                model: root.choices
                delegate: Choice {
                    required property var modelData
                    required property int index
                    label: modelData.text
                    number: index + 1
                    onActivated: root.run(modelData.key)
                }
            }
        }
    }

    // Focus starts where Breeze puts it: shut down when everything is
    // offered, else the action asked for; the first choice if it is absent.
    Timer {
        interval: 0
        running: true
        onTriggered: {
            const i = root.choices.findIndex(c => c.key === root.focusKey);
            const item = choiceList.itemAt(i >= 0 ? i : 0);
            if (item) item.forceActiveFocus();
        }
    }

    // Footer: a 1px rule, how to cancel, the clock.
    Rectangle {
        anchors.left: parent.left; anchors.right: parent.right; anchors.bottom: parent.bottom
        anchors.leftMargin: Math.round(120 * root.u); anchors.rightMargin: Math.round(120 * root.u)
        anchors.bottomMargin: Math.round(72 * root.u)
        height: 1
        color: root.rule
    }
    Label {
        anchors.left: parent.left
        anchors.leftMargin: Math.round(120 * root.u)
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Math.round(36 * root.u)
        text: "[ESC] CANCEL"
        color: root.dim
    }
    Label {
        id: clock
        anchors.right: parent.right
        anchors.rightMargin: Math.round(120 * root.u)
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Math.round(36 * root.u)
        color: root.dim
        text: Qt.formatDateTime(new Date(), "ddd dd MMM / HH:mm").toUpperCase()
        Timer { interval: 10000; running: true; repeat: true; onTriggered: clock.text = Qt.formatDateTime(new Date(), "ddd dd MMM / HH:mm").toUpperCase() }
    }
    // The countdown as a 1px rule along the bottom, as on the splash.
    Rectangle {
        visible: countdown.running
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        height: 1
        width: root.width * root.remaining / root.timeout
        color: root.ink
        Behavior on width { NumberAnimation { duration: 1000 } }
    }
}
