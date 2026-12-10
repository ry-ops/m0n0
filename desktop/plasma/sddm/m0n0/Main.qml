/*
    m0n0 login screen for SDDM (Qt 6). Ink and paper, one rule, no colour.
    SPDX-License-Identifier: MIT
*/
import QtQuick

Rectangle {
    id: root
    width: 1920
    height: 1080
    readonly property bool paper: config.mode === "paper"
    readonly property color bg: paper ? "#FFFFFF" : "#231F20"
    readonly property color ink: paper ? "#231F20" : "#FFFFFF"
    readonly property color dim: paper ? "#5C5859" : "#BDBABA"
    readonly property color rule: paper ? "#231F20" : "#5C5859"
    readonly property real u: Math.max(0.75, height / 1080)
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property bool failed: false
    color: bg

    LayoutMirroring.enabled: Qt.locale().textDirection === Qt.RightToLeft
    LayoutMirroring.childrenInherit: true

    Connections {
        target: sddm
        function onLoginFailed() { root.failed = true; password.text = ""; password.forceActiveFocus() }
        function onLoginSucceeded() { root.failed = false }
    }

    Image {
        anchors.fill: parent
        source: paper ? "" : config.background
        fillMode: Image.PreserveAspectCrop
        visible: !paper
    }

    // Session names, read once from the model.
    Repeater { id: sessions; model: sessionModel; delegate: Item { property string sname: model.name } }
    function sessionName() { const it = sessions.itemAt(root.sessionIndex); return it && it.sname ? it.sname : "" }

    component Label: Text {
        color: root.ink
        font.family: "Titillium Web"
        font.pixelSize: Math.round(15 * root.u)
        font.letterSpacing: 0.5
    }

    component Field: Rectangle {
        property alias input: inp
        property string label
        width: Math.round(420 * root.u)
        height: Math.round(48 * root.u)
        color: "transparent"
        border.width: 1
        border.color: inp.activeFocus ? root.ink : root.rule
        Label { id: lab; text: parent.label; color: root.dim; font.pixelSize: Math.round(12 * root.u); anchors.left: parent.left; anchors.bottom: parent.top; anchors.bottomMargin: Math.round(6 * root.u) }
        TextInput {
            id: inp
            anchors.fill: parent
            anchors.leftMargin: Math.round(14 * root.u)
            anchors.rightMargin: Math.round(14 * root.u)
            verticalAlignment: TextInput.AlignVCenter
            color: root.ink
            selectionColor: root.ink
            selectedTextColor: root.bg
            font.family: "Titillium Web"
            font.pixelSize: Math.round(18 * root.u)
            clip: true
        }
    }

    Column {
        id: form
        anchors.left: parent.left
        anchors.leftMargin: Math.round(120 * root.u)
        anchors.verticalCenter: parent.verticalCenter
        spacing: Math.round(30 * root.u)

        Label { text: "001 / LOGIN"; color: root.dim; font.pixelSize: Math.round(13 * root.u) }
        Label {
            text: ">" + (sddm.hostName ? sddm.hostName.toUpperCase() : "M0N0") + "_"
            font.pixelSize: Math.round(48 * root.u)
            font.weight: Font.DemiBold
            font.letterSpacing: 1
        }
        Field {
            id: user
            label: "USER"
            input.text: userModel.lastUser
            input.KeyNavigation.tab: password.input
            input.onAccepted: password.input.forceActiveFocus()
        }
        Field {
            id: password
            label: "PASSWORD"
            input.echoMode: TextInput.Password
            input.passwordCharacter: "#"
            input.focus: true
            input.KeyNavigation.backtab: user.input
            input.onAccepted: sddm.login(user.input.text, password.input.text, root.sessionIndex)
            Component.onCompleted: (user.input.text ? input : user.input).forceActiveFocus()
        }
        Rectangle {
            visible: root.failed
            width: Math.round(420 * root.u)
            height: Math.round(32 * root.u)
            color: root.ink
            Label { anchors.verticalCenter: parent.verticalCenter; anchors.left: parent.left; anchors.leftMargin: Math.round(10 * root.u); text: "[!!] LOGIN FAILED"; color: root.bg; font.weight: Font.DemiBold }
        }
        Rectangle {
            width: Math.round(420 * root.u)
            height: Math.round(48 * root.u)
            color: go.containsMouse || go.pressed ? root.ink : "transparent"
            border.width: 1
            border.color: root.ink
            Label { anchors.centerIn: parent; text: "LOG IN"; font.weight: Font.DemiBold; color: go.containsMouse || go.pressed ? root.bg : root.ink }
            MouseArea { id: go; anchors.fill: parent; hoverEnabled: true; onClicked: sddm.login(user.input.text, password.input.text, root.sessionIndex) }
        }
    }

    // Footer: a 1px rule, session switcher, clock and power actions.
    Rectangle { anchors.left: parent.left; anchors.right: parent.right; anchors.bottom: parent.bottom; anchors.bottomMargin: Math.round(72 * root.u); anchors.leftMargin: Math.round(120 * root.u); anchors.rightMargin: Math.round(120 * root.u); height: 1; color: root.rule }
    Row {
        anchors.left: parent.left
        anchors.leftMargin: Math.round(120 * root.u)
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Math.round(36 * root.u)
        spacing: Math.round(28 * root.u)
        Label {
            text: "[SE] " + (sessions.count >= 0 ? root.sessionName() : "").toUpperCase()
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.sessionIndex = (root.sessionIndex + 1) % Math.max(1, sessionModel.count) }
        }
        Label { id: clock; color: root.dim; text: Qt.formatDateTime(new Date(), "ddd dd MMM / HH:mm").toUpperCase()
            Timer { interval: 10000; running: true; repeat: true; onTriggered: clock.text = Qt.formatDateTime(new Date(), "ddd dd MMM / HH:mm").toUpperCase() } }
    }
    Row {
        anchors.right: parent.right
        anchors.rightMargin: Math.round(120 * root.u)
        anchors.bottom: parent.bottom
        anchors.bottomMargin: Math.round(36 * root.u)
        spacing: Math.round(28 * root.u)
        Label { visible: sddm.canSuspend; text: "SLEEP"; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.suspend() } }
        Label { visible: sddm.canReboot; text: "RESTART"; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.reboot() } }
        Label { visible: sddm.canPowerOff; text: "SHUT DOWN"; MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.powerOff() } }
    }
}
