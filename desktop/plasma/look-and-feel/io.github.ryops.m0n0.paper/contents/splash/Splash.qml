/*
    m0n0 KSplash: ink or paper, the wireframe sphere, a running head and a
    1px progress rule. SPDX-License-Identifier: MIT
*/
import QtQuick

Rectangle {
    id: root
    color: "#FFFFFF"
    property int stage

    readonly property color ink: "#231F20"
    readonly property color dim: "#5C5859"

    Image {
        id: sphere
        anchors.centerIn: parent
        anchors.verticalCenterOffset: -root.height * 0.05
        source: "images/sphere.svg"
        sourceSize.width: Math.round(root.height * 0.22)
        sourceSize.height: Math.round(root.height * 0.22)
        RotationAnimator on rotation { from: 0; to: 360; duration: 24000; loops: Animation.Infinite }
    }

    Text {
        id: title
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: sphere.bottom
        anchors.topMargin: root.height * 0.05
        text: ">STARTING_"
        color: root.ink
        font.family: "Titillium Web"
        font.weight: Font.DemiBold
        font.pixelSize: Math.round(root.height * 0.035)
        font.letterSpacing: 1
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: title.bottom
        anchors.topMargin: root.height * 0.012
        text: "00" + Math.min(root.stage, 6) + " / 006"
        color: root.dim
        font.family: "Titillium Web"
        font.pixelSize: Math.round(root.height * 0.016)
        font.letterSpacing: 0.5
    }

    Rectangle {
        anchors.bottom: parent.bottom
        anchors.left: parent.left
        height: 1
        width: root.width * Math.min(root.stage, 6) / 6
        color: root.ink
        Behavior on width { NumberAnimation { duration: 250 } }
    }
}
