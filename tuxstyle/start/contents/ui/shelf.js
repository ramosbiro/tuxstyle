.pragma library
// What the person arranged: {ready, items: [program or "group:x"], groups: {x: {name, icon, tint, items}}, names: {program: {name, icon}}, tools: [program or "session:x"], tooled: whether the first ones were already put there}
function text(value, most) { return typeof value === "string" ? value.slice(0, most) : ""; }
function list(value) { return Array.isArray(value) ? [...new Set(value.filter(one => typeof one === "string" && one.length < 300))].slice(0, 500) : []; }
function read(given) {
    let was = {}; try { was = JSON.parse(given || "{}") || {}; } catch (bad) {}
    const out = { ready: was.ready === true, tooled: was.tooled === true, items: list(was.items), groups: {}, names: {}, tools: list(was.tools).slice(0, 12) };
    for (const [id, one] of Object.entries(was.groups || {})) if (one && /^[a-z0-9]{1,16}$/.test(id)) out.groups[id] = { name: text(one.name, 60), icon: text(one.icon, 200), tint: /^#[0-9a-f]{6}$/i.test(one.tint) ? one.tint : "", items: list(one.items).filter(x => !x.startsWith("group:")) };
    for (const [id, one] of Object.entries(was.names || {})) if (one) { const name = text(one.name, 80), icon = text(one.icon, 300); if (name || icon) out.names[id] = { name, icon }; }
    return tidy(out);
}
function copy(shelf) { return JSON.parse(JSON.stringify(shelf)); }
/** A group that is not there leaves the list, and one that is nowhere comes back to it. */
function tidy(s) {
    s.items = [...new Set(s.items)].filter(one => !one.startsWith("group:") || s.groups[one.slice(6)]);
    for (const id of Object.keys(s.groups)) { s.groups[id].items = [...new Set(s.groups[id].items)]; if (!s.items.includes("group:" + id)) s.items.push("group:" + id); }
    return s;
}
function fresh(s) { let n = 1; while (s.groups["g" + n]) n++; return "g" + n; }
/** A new group in the place of `at`, or at the end. */
function group(s, name, items, at) {
    const id = fresh(s); s.groups[id] = { name, icon: "", tint: "", items: [...new Set(items)] };
    const spot = at === undefined ? -1 : s.items.indexOf(at);
    s.items = s.items.filter(one => one === at || !items.includes(one));
    const now = spot < 0 ? -1 : s.items.indexOf(at);
    if (now < 0) s.items.push("group:" + id); else s.items.splice(now, 1, "group:" + id);
    return id;
}
function join(s, id, item) { const one = s.groups[id]; if (one && !one.items.includes(item)) one.items.push(item); }
/** `item` goes before the one that is now at `index`. */
function move(all, item, index) {
    const from = all.indexOf(item); if (from >= 0) { all.splice(from, 1); if (from < index) index--; }
    all.splice(Math.max(0, Math.min(all.length, index)), 0, item);
}
/** The groups of the system that come with the drawing of a folder, all the same, have one of their own. */
const KINDS = [[/acess|access|utilit|ferram.*gerais/i, "applications-accessories"], [/desenv|develop|program/i, "applications-development"], [/educa|ci[êe]nc|scien/i, "applications-education"], [/jogo|game/i, "applications-games"], [/gr[áa]f|graph|imag/i, "applications-graphics"], [/internet|rede|network/i, "applications-internet"],
    [/m[íi]dia|multim|audio|[áa]udio|v[íi]d/i, "applications-multimedia"], [/escrit|office/i, "applications-office"], [/config|setting|prefer/i, "preferences-system"], [/sist|system/i, "applications-system"], [/ajuda|help/i, "help-browser"], [/waydroid|android/i, "smartphone"], [/web/i, "applications-internet"]];
function kindIcon(name, icon) {
    if (typeof icon === "string" && icon && !/^(folder|inode-directory|applications-other)/.test(icon)) return icon;
    const own = KINDS.find(one => one[0].test(name));
    return own ? own[1] : icon || "applications-other";
}
