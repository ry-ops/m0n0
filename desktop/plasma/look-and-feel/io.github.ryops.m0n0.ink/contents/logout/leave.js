/*
    Shared by the logout view on every screen: a key pressed on any of them
    stops the countdown on all. SPDX-License-Identifier: MIT
*/
.pragma library

var stops = [];

function onStop(f) {
    stops.push(f);
}

function stop() {
    for (const f of stops) {
        if (f)
            f();
    }
}
