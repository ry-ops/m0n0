/*
 * m0n0 motion: slow monochrome line animations drawn live.
 * SPDX-License-Identifier: MIT
 */
import QtQuick
import QtQuick.Window
import QtQuick.Shapes
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.taskmanager as TaskManager
import org.kde.kitemmodels as KItemModels

WallpaperItem {
    id: root

    readonly property string scene: configuration.Scene || "sphere"
    readonly property real speed: (configuration.Speed || 100) / 100
    readonly property int fps: Math.max(5, Math.min(60, configuration.FrameRate || 60))
    readonly property bool pauseWhenCovered: configuration.PauseWhenCovered !== false

    // ink / paper, or follow the colour scheme's window background
    readonly property color schemeBg: Kirigami.Theme.backgroundColor
    readonly property bool dark: configuration.Palette === "ink" ? true
        : configuration.Palette === "paper" ? false
        : (0.299 * schemeBg.r + 0.587 * schemeBg.g + 0.114 * schemeBg.b) < 0.5
    readonly property var pal: dark
        ? { bg: "#231F20", line: "#BDBABA", back: "#5C5859", hi: "#FFFFFF", faint: "#3A3637" }
        : { bg: "#FFFFFF", line: "#5C5859", back: "#BDBABA", hi: "#231F20", faint: "#E6E4E4" }

    Kirigami.Theme.colorSet: Kirigami.Theme.View
    Kirigami.Theme.inherit: false

    // seconds of animation time; only advances while running
    property real t: 0

    TaskManager.VirtualDesktopInfo { id: desktopInfo }
    TaskManager.ActivityInfo { id: activityInfo }
    TaskManager.TasksModel {
        id: tasks
        sortMode: TaskManager.TasksModel.SortDisabled
        groupMode: TaskManager.TasksModel.GroupDisabled
        virtualDesktop: desktopInfo.currentDesktop
        activity: activityInfo.currentActivity
        screenGeometry: Qt.rect(root.Screen.virtualX, root.Screen.virtualY, root.Screen.width, root.Screen.height)
        filterByVirtualDesktop: true
        filterByActivity: true
        filterByScreen: true
        filterMinimized: true
        filterHidden: true
    }
    // windows on this screen and desktop that are maximised or full screen
    KItemModels.KSortFilterProxyModel {
        id: covering
        sourceModel: root.pauseWhenCovered ? tasks : null
        filterRowCallback: (row, parent) => {
            const i = sourceModel.index(row, 0, parent);
            return sourceModel.data(i, TaskManager.AbstractTasksModel.IsMaximized) === true
                || sourceModel.data(i, TaskManager.AbstractTasksModel.IsFullScreen) === true;
        }
    }
    readonly property bool covered: root.pauseWhenCovered && covering.count > 0

    // Ticks once per display refresh, so frames land on whole refreshes
    // (a Timer drifts against vsync and drops a frame every few seconds).
    // Frames are skipped to hold the chosen rate; time advances by the real
    // elapsed time, so the motion keeps its speed when a frame is late.
    FrameAnimation {
        id: clock
        property real pending: 0
        running: root.visible && !root.covered
        onTriggered: {
            pending += frameTime;
            // half a 60 Hz refresh of slack, so 30 fps is every second refresh
            if (pending < 1 / root.fps - 0.008) return;
            root.t += Math.min(pending, 0.25) * root.speed;
            pending = 0;
            root.rebuild();
        }
    }
    onSceneChanged: rebuild()
    onWidthChanged: rebuild()
    onHeightChanged: rebuild()
    Component.onCompleted: rebuild()

    // Geometry is built as SVG path strings and drawn by QtQuick Shapes,
    // so the GPU does the stroking; only the numbers change per frame.
    property string pLine: ""
    property string pBack: ""
    property string pHi: ""
    property string pDots: ""

    function f(v) { return v.toFixed(1); }
    function rot(cx, cy, c, s, x, y) { return [cx + x * c - y * s, cy + x * s + y * c]; }
    // outline and latitude rings of the style board sphere; front halves
    // solid, back halves dashed; rings drift pole to pole with phase
    function sphere(cx, cy, r, tilt, phase) {
        const n = 11, e = 0.38, a = tilt * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
        let front = "M" + f(cx - r) + " " + f(cy) + "A" + f(r) + " " + f(r) + " 0 1 0 " + f(cx + r) + " " + f(cy)
                  + "A" + f(r) + " " + f(r) + " 0 1 0 " + f(cx - r) + " " + f(cy);
        let back = "";
        for (let i = 0; i < n; i++) {
            const k = (((i + phase) % n) + n) % n / n;
            const la = (k * 2 - 1) * Math.PI / 2 * 0.98;
            const y = -r * Math.sin(la) * Math.cos(e), rx = r * Math.cos(la);
            if (rx < 2) continue;
            const ry = rx * Math.sin(e);
            const p0 = rot(cx, cy, c, s, -rx, y), p1 = rot(cx, cy, c, s, rx, y);
            const arc = "A" + f(rx) + " " + f(ry) + " " + f(tilt) + " 0 ";
            front += "M" + f(p0[0]) + " " + f(p0[1]) + arc + "0 " + f(p1[0]) + " " + f(p1[1]);
            back  += "M" + f(p0[0]) + " " + f(p0[1]) + arc + "1 " + f(p1[0]) + " " + f(p1[1]);
        }
        return [front, back];
    }
    function ellipse(cx, cy, rx, ry, tilt) {
        const a = tilt * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
        const p0 = rot(cx, cy, c, s, -rx, 0), p1 = rot(cx, cy, c, s, rx, 0);
        const arc = "A" + f(rx) + " " + f(ry) + " " + f(tilt) + " 1 0 ";
        return "M" + f(p0[0]) + " " + f(p0[1]) + arc + f(p1[0]) + " " + f(p1[1]) + arc + f(p0[0]) + " " + f(p0[1]);
    }
    function rebuild() {
        const w = width, h = height, t = root.t;
        if (w < 2 || h < 2) return;
        if (scene === "orbit") {
            const cx = w * 0.62, cy = h * 0.5;
            const sp = sphere(cx, cy, h * 0.07, -24, t / 6);
            const orbits = [[0.195, 0.07], [0.35, 0.125], [0.53, 0.19], [0.74, 0.264], [1.0, 0.352]];
            const rr = -14 * Math.PI / 180, c = Math.cos(rr), s = Math.sin(rr);
            let dim = "", hi = "", dots = "";
            for (let i = 0; i < orbits.length; i++) {
                const rx = orbits[i][0] * h, ry = orbits[i][1] * h;
                if (i === 1) hi = ellipse(cx, cy, rx, ry, -14); else dim += ellipse(cx, cy, rx, ry, -14);
                // inner orbits turn faster, as planets do
                const a = (200 + 47 * i) * Math.PI / 180 + t * 0.35 / Math.pow(i + 1, 1.5);
                const p = rot(cx, cy, c, s, rx * Math.cos(a), ry * Math.sin(a));
                const d = (i === 1 ? 7 : 4.5) * h / 1080;
                dots += ellipse(p[0], p[1], d, d, 0);
            }
            pLine = sp[0] + hi; pBack = sp[1] + dim; pHi = ""; pDots = dots;
        } else if (scene === "drift") {
            const n = 60, top = h * 0.12, bot = h * 0.88, steps = 120, amp = 130 * h / 1080;
            let dim = "", hi = "";
            const shift = 0.58 + 0.08 * Math.sin(t * 0.05);
            for (let i = 0; i < n; i++) {
                const y0 = top + (bot - top) * i / (n - 1);
                let d = "";
                for (let k = 0; k <= steps; k++) {
                    const v = k / steps;
                    const g = Math.exp(-Math.pow(v - shift, 2) / 0.09);
                    const off = g < 0.002 ? 0 : amp * g
                        * Math.sin(2 * Math.PI * (v * 1.3 + i * 0.011 + t * 0.021))
                        * Math.sin(2 * Math.PI * (v * 0.55 - i * 0.017 + 0.2 - t * 0.013));
                    d += (k === 0 ? "M" : "L") + f(w * v) + " " + f(y0 + off);
                }
                if (i === n >> 1) hi = d; else dim += d;
            }
            pLine = dim; pBack = ""; pHi = hi; pDots = "";
        } else {
            const sp = sphere(w * 0.68, h * 0.48, h * 0.30, -24 + 4 * Math.sin(t * 0.08), t / 5);
            pLine = sp[0]; pBack = sp[1]; pHi = ""; pDots = "";
        }
    }

    Rectangle {
        anchors.fill: parent
        color: root.pal.bg
    }
    Shape {
        id: shape
        anchors.fill: parent
        // The curve renderer rebuilt its geometry on the GUI thread every
        // frame (6 to 8 ms on an i5-8350U), too slow for 60 fps; the geometry
        // renderer takes under 1 ms. Multisampling keeps the thin lines smooth.
        preferredRendererType: Shape.GeometryRenderer
        asynchronous: false
        layer.enabled: true
        layer.samples: 4
        readonly property real u: root.height / 1080
        ShapePath {
            // The sphere's back halves match the style board: the front
            // lines' colour and width, dashes 2.2 long on a 0.6 line. The
            // orbit scene keeps its dim orbits.
            strokeColor: root.scene === "sphere" ? root.pal.line : root.pal.back
            strokeWidth: (root.scene === "sphere" ? 1.4 : 1.2) * shape.u
            fillColor: "transparent"
            strokeStyle: ShapePath.DashLine
            dashPattern: root.scene === "sphere" ? [3.7, 3.7] : [3, 3]
            PathSvg { path: root.pBack }
        }
        ShapePath {
            strokeColor: root.pal.line
            strokeWidth: (root.scene === "drift" ? 0.8 : 1.4) * shape.u
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            PathSvg { path: root.pLine }
        }
        ShapePath {
            strokeColor: root.pal.hi
            strokeWidth: 1.4 * shape.u
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            PathSvg { path: root.pHi }
        }
        ShapePath {
            strokeColor: "transparent"
            fillColor: root.pal.hi
            PathSvg { path: root.pDots }
        }
    }
}
