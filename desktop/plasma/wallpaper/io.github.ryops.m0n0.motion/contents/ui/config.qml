/*
 * SPDX-License-Identifier: MIT
 */
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: root
    twinFormLayouts: parentLayout

    property string cfg_Scene
    property string cfg_Palette
    property alias cfg_Speed: speed.value
    property alias cfg_FrameRate: rate.value
    property alias cfg_PauseWhenCovered: pause.checked
    property alias formLayout: root

    readonly property var scenes: [["sphere", "Sphere"], ["orbit", "Orbit"], ["drift", "Drift"]]
    readonly property var palettes: [["auto", "Follow the colour scheme"], ["ink", "Ink (dark)"], ["paper", "Paper (light)"]]

    QQC2.ComboBox {
        Kirigami.FormData.label: "Animation:"
        model: root.scenes.map(s => s[1])
        currentIndex: Math.max(0, root.scenes.findIndex(s => s[0] === root.cfg_Scene))
        onActivated: index => root.cfg_Scene = root.scenes[index][0]
    }
    QQC2.ComboBox {
        Kirigami.FormData.label: "Palette:"
        model: root.palettes.map(s => s[1])
        currentIndex: Math.max(0, root.palettes.findIndex(s => s[0] === root.cfg_Palette))
        onActivated: index => root.cfg_Palette = root.palettes[index][0]
    }
    QQC2.SpinBox {
        id: speed
        Kirigami.FormData.label: "Speed:"
        from: 25; to: 400; stepSize: 25
        textFromValue: (v, locale) => v + " %"
        valueFromText: (text, locale) => parseInt(text)
    }
    QQC2.SpinBox {
        id: rate
        Kirigami.FormData.label: "Frame rate:"
        from: 5; to: 60; stepSize: 5
        textFromValue: (v, locale) => v + " fps"
        valueFromText: (text, locale) => parseInt(text)
    }
    QQC2.CheckBox {
        id: pause
        text: "Pause while a maximised or full-screen window covers the screen"
    }
}
