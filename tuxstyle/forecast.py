"""The weather forecast, a widget of Plasma for the systems that come without one. It goes in the folder of the person, without a password.
The forecast is of Open-Meteo, that asks for no account: only the place that was chosen is sent to it."""
import json
import os

from . import i18n, sizes

NAME = "io.github.ramosbiro.tuxstyle.weather"
WORDS = ("wx_city", "wx_none", "wx_off", "wx_feels", "wx_wind", "wx_humid")
QML = r"""// Made by TuxStyle: the weather forecast. SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PC
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasmoid

PlasmoidItem {
    id: root
    readonly property var texts: (/*TEXTS*/)
    readonly property string first: "/*FIRST*/"  // the city of the clock of the system, until another one is chosen
    readonly property var conf: Plasmoid.configuration
    readonly property bool imperial: Qt.locale().measurementSystem === Locale.ImperialUSSystem
    property var now: null
    property var days: []
    property var found: []
    property string note: ""
    property bool busy: false
    function t(key) { const tag = Qt.locale().name; return (texts[tag] || texts[tag.split("_")[0]] || (tag.startsWith("zh") ? texts.zh_CN : null) || texts.en)[key]; }
    function degrees(value) { return Math.round(value) + "°"; }
    function sign(code, day) {
        const side = day ? "" : "-night";
        if (code === 0) return "weather-clear" + side;
        if (code <= 2) return "weather-few-clouds" + side;
        if (code === 3) return "weather-overcast";
        if (code <= 48) return "weather-fog";
        if (code <= 57) return "weather-showers-scattered" + side;
        if (code === 66 || code === 67) return "weather-freezing-rain";
        if (code <= 65) return "weather-showers";
        if (code <= 77 || code === 85 || code === 86) return "weather-snow";
        if (code <= 82) return "weather-showers";
        return "weather-storm";
    }
    function get(address, done) {
        const ask = new XMLHttpRequest();
        ask.onreadystatechange = () => {
            if (ask.readyState !== XMLHttpRequest.DONE) return;
            let what = null;
            try { what = ask.status === 200 ? JSON.parse(ask.responseText) : null; } catch (bad) {}
            done(what);
        };
        ask.open("GET", address); ask.send();
    }
    function search(name, done) {
        get("https://geocoding-api.open-meteo.com/v1/search?count=6&language=" + Qt.locale().name.split("_")[0] + "&name=" + encodeURIComponent(name), what => done(what ? what.results || [] : null));
    }
    function choose(place) {
        conf.city = place.name; conf.latitude = String(place.latitude); conf.longitude = String(place.longitude);
        found = []; load();
    }
    function load() {
        if (busy) return;
        if (!conf.latitude) {
            if (!first) { note = t("wx_city"); return; }
            busy = true;
            search(first, all => { busy = false; if (all === null) wait(); else if (all.length) choose(all[0]); else note = t("wx_city"); });
            return;
        }
        busy = true;
        get("https://api.open-meteo.com/v1/forecast?latitude=" + conf.latitude + "&longitude=" + conf.longitude + "&current=temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code,is_day&daily=weather_code,temperature_2m_max,temperature_2m_min&forecast_days=6&timezone=auto" + (imperial ? "&temperature_unit=fahrenheit&wind_speed_unit=mph" : ""), what => {
            busy = false;
            if (!what || !what.current || !what.daily) { wait(); return; }
            note = ""; now = what.current; again.interval = 1800000; again.restart();
            days = what.daily.time.map((day, i) => ({ day: day, code: what.daily.weather_code[i], most: what.daily.temperature_2m_max[i], least: what.daily.temperature_2m_min[i] }));
        });
    }
    function wait() { if (!now) note = t("wx_off"); again.interval = 60000; again.restart(); }
    Timer { id: again; interval: 1800000; onTriggered: root.load() }
    Component.onCompleted: load()
    onExpandedChanged: if (root.expanded && !root.now) root.load()

    Plasmoid.icon: now ? sign(now.weather_code, now.is_day) : "weather-none-available"
    toolTipMainText: conf.city || t("wx_city")
    toolTipSubText: now ? degrees(now.temperature_2m) : note
    switchWidth: Kirigami.Units.gridUnit * 14
    switchHeight: Kirigami.Units.gridUnit * 14

    compactRepresentation: Kirigami.Icon {
        source: Plasmoid.icon
        active: over.containsMouse
        MouseArea { id: over; anchors.fill: parent; hoverEnabled: true; property bool was: false; onPressed: was = root.expanded; onClicked: root.expanded = !was }
    }
    fullRepresentation: ColumnLayout {
        Layout.preferredWidth: Kirigami.Units.gridUnit * 20; Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.preferredHeight: implicitHeight; Layout.minimumHeight: implicitHeight
        spacing: Kirigami.Units.largeSpacing
        PC.TextField {
            id: field
            Layout.fillWidth: true
            placeholderText: root.conf.city || root.t("wx_city")
            onTextEdited: typing.restart()
            onAccepted: if (root.found.length) { root.choose(root.found[0]); text = ""; } else typing.triggered()
            Timer { id: typing; interval: 450; onTriggered: {
                const name = field.text.trim();
                if (name.length < 2) { root.found = []; root.note = ""; return; }
                root.search(name, all => { if (name !== field.text.trim()) return; root.found = all || []; root.note = all === null ? root.t("wx_off") : all.length ? "" : root.t("wx_none"); });
            } }
        }
        Repeater {
            model: root.found
            delegate: PC.ItemDelegate {
                required property var modelData
                Layout.fillWidth: true
                text: [modelData.name, modelData.admin1, modelData.country].filter(Boolean).join(", ")
                onClicked: { root.choose(modelData); field.text = ""; }
            }
        }
        PC.Label { visible: root.note !== ""; text: root.note; Layout.fillWidth: true; wrapMode: Text.Wrap; opacity: .7 }
        RowLayout {
            visible: root.now !== null && !root.found.length
            spacing: Kirigami.Units.largeSpacing
            Kirigami.Icon { source: Plasmoid.icon; Layout.preferredWidth: Kirigami.Units.iconSizes.huge; Layout.preferredHeight: Kirigami.Units.iconSizes.huge }
            PC.Label { text: root.now ? root.degrees(root.now.temperature_2m) : ""; font.pointSize: Kirigami.Theme.defaultFont.pointSize * 2.6 }
            ColumnLayout {
                spacing: 0
                Layout.fillWidth: true
                PC.Label { text: root.conf.city; font.bold: true; elide: Text.ElideRight; Layout.fillWidth: true }
                PC.Label { text: root.now ? root.t("wx_feels") + " " + root.degrees(root.now.apparent_temperature) : ""; opacity: .75; elide: Text.ElideRight; Layout.fillWidth: true }
                PC.Label { text: root.now ? root.t("wx_humid") + " " + Math.round(root.now.relative_humidity_2m) + "%  ·  " + root.t("wx_wind") + " " + Math.round(root.now.wind_speed_10m) + (root.imperial ? " mph" : " km/h") : ""; opacity: .75; elide: Text.ElideRight; Layout.fillWidth: true }
            }
        }
        RowLayout {
            visible: root.days.length > 1 && !root.found.length
            Layout.fillWidth: true; uniformCellSizes: true
            Repeater {
                model: root.days.slice(1)
                delegate: ColumnLayout {
                    required property var modelData
                    Layout.fillWidth: true; Layout.preferredWidth: Kirigami.Units.gridUnit * 3; Layout.maximumWidth: Number.POSITIVE_INFINITY
                    PC.Label { text: new Date(modelData.day + "T12:00").toLocaleDateString(Qt.locale(), "ddd"); Layout.alignment: Qt.AlignHCenter; opacity: .75 }
                    Kirigami.Icon { source: root.sign(modelData.code, true); Layout.alignment: Qt.AlignHCenter; Layout.preferredWidth: Kirigami.Units.iconSizes.medium; Layout.preferredHeight: Kirigami.Units.iconSizes.medium }
                    PC.Label { text: root.degrees(modelData.most); Layout.alignment: Qt.AlignHCenter }
                    PC.Label { text: root.degrees(modelData.least); Layout.alignment: Qt.AlignHCenter; opacity: .6 }
                }
            }
        }
        PC.Label { text: "Open-Meteo.com"; opacity: .45; font: Kirigami.Theme.smallFont; Layout.alignment: Qt.AlignRight }
    }
}
"""
CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<kcfg xmlns="http://www.kde.org/standards/kcfg/1.0"><kcfgfile name=""/><group name="General"><entry name="city" type="String"><default></default></entry><entry name="latitude" type="String"><default></default></entry><entry name="longitude" type="String"><default></default></entry></group></kcfg>
"""


def city(clock="/etc/localtime"):
    """America/Sao_Paulo says Sao Paulo: close enough to begin with, and nobody has to be asked where the person is."""
    parts = os.path.realpath(clock).split("/zoneinfo/")
    name = parts[1] if len(parts) == 2 else ""
    return "" if "/" not in name or name.startswith("Etc/") else "".join(c for c in name.split("/")[-1].replace("_", " ") if c.isalpha() or c in " -")


def write(folder):
    texts = {}
    for name in i18n.available():
        known = i18n.read(name)
        texts[name] = {key: known[key] for key in WORDS}
    about = {"KPackageStructure": "Plasma/Applet", "KPlugin": {"Id": NAME, "Name": i18n.read("en")["weather"], "Icon": "weather-few-clouds", "Category": "Environment and Weather", "License": "GPL-3.0-or-later", "EnabledByDefault": True}, "X-Plasma-API-Minimum-Version": "6.0"}
    about["KPlugin"].update({f"Name[{name}]": i18n.read(name)["weather"] for name in texts if name != "en"})
    return sizes.put(folder, {"contents/ui/main.qml": QML.replace("/*TEXTS*/", json.dumps(texts, ensure_ascii=False)).replace("/*FIRST*/", city()), "contents/config/main.xml": CONFIG, "metadata.json": json.dumps(about, ensure_ascii=False)})
