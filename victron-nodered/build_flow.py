#!/usr/bin/env python3
"""Bouwt energie-dashboard-flow.json uit dashboard.html + de node-definities hieronder.

Gebruik:  python3 build_flow.py
Importeer daarna energie-dashboard-flow.json in Node-RED op de Cerbo GX.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
TAB = "e1d0000000000001"
_n = [0]


def nid():
    _n[0] += 1
    return "e1d0%012x" % (_n[0] + 0x100)


nodes = [{
    "id": TAB, "type": "tab", "label": "Energiedashboard", "disabled": False,
    "info": "Eigen energiedashboard voor Victron ESS + DESS.\n\n"
            "Open na deployen: `https://<cerbo-ip>:1881/energie` (of http://...:1880/energie).\n"
            "Pas eerst de node **Instellingen** aan. Zie README.md in de repository.",
}]


def add(node, x, y, wires=None):
    node.setdefault("id", nid())
    node["z"] = TAB
    node["x"], node["y"] = x, y
    if wires is not None:
        node["wires"] = wires
    nodes.append(node)
    return node["id"]


def comment(text, x, y, info=""):
    add({"type": "comment", "name": text, "info": info}, x, y, [])


def func(name, code, x, y, wires, outputs=1, init="", id=None):
    return add({**({"id": id} if id else {}), "type": "function", "name": name, "func": code, "outputs": outputs,
                "timeout": 0, "noerr": 0, "initialize": init, "finalize": "", "libs": []},
               x, y, wires)


# --------------------------------------------------------------------------
# 1. Instellingen
# --------------------------------------------------------------------------
comment("1. Instellingen — pas deze node aan en deploy", 220, 40)
SETTINGS = r"""// ===== PAS HIER JE EIGEN WAARDEN AAN =====
const cfg = {
    // Standaardvermogens voor geforceerd laden / ontladen (W).
    // Kun je ook per keer aanpassen in het dashboard.
    chargeW: 8500,
    dischargeW: 12000,

    // Wat de "normale" ESS-waarden zijn waarnaar we terugzetten
    // als je een geforceerde stand verlaat.
    normalSetpoint: 30,      // net-setpoint in W (Instellingen > ESS > Grid setpoint)
    normalEssState: 10,      // 10 = Optimized zonder BatteryLife, 1 = met BatteryLife
    normalDvccCurrent: -1,   // DVCC max laadstroom (A), -1 = geen limiet

    // Stroomprijs = marktprijs incl. btw (EnergyZero) + opslag + energiebelasting.
    // Vul hier de bedragen van je eigen contract in (in euro per kWh, incl. btw).
    inkoopOpslag: 0.0200,
    energiebelasting: 0.1108
};
// ==========================================
flow.set('cfg', cfg);
node.status({ fill: 'green', shape: 'dot', text: 'ingesteld' });
return msg;"""
settings_id = nid()
f_url = nid()
add({"type": "inject", "name": "Bij start", "props": [{"p": "payload"}], "repeat": "",
     "crontab": "", "once": True, "onceDelay": "1", "topic": "", "payload": "",
     "payloadType": "date"}, 110, 80, [[settings_id]])
add({"id": settings_id, "type": "function", "name": "Instellingen", "func": SETTINGS,
     "outputs": 1, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "", "libs": []},
    300, 80, [[f_url]])

# --------------------------------------------------------------------------
# 2. Victron-waarden inlezen
# --------------------------------------------------------------------------
comment("2. Victron-waarden inlezen (de naam van elke node is de sleutel)", 260, 140)
store_id = nid()
SYS = "com.victronenergy.system/0"
SET = "com.victronenergy.settings"
VEBUS = "com.victronenergy.vebus/276"
inputs = [
    ("soc", SYS, "/Dc/Battery/Soc", "float"),
    ("battP", SYS, "/Dc/Battery/Power", "float"),
    ("gridL1", SYS, "/Ac/Grid/L1/Power", "float"),
    ("gridL2", SYS, "/Ac/Grid/L2/Power", "float"),
    ("gridL3", SYS, "/Ac/Grid/L3/Power", "float"),
    ("consL1", SYS, "/Ac/Consumption/L1/Power", "float"),
    ("consL2", SYS, "/Ac/Consumption/L2/Power", "float"),
    ("consL3", SYS, "/Ac/Consumption/L3/Power", "float"),
    ("pvDc", SYS, "/Dc/Pv/Power", "float"),
    ("pvGridL1", SYS, "/Ac/PvOnGrid/L1/Power", "float"),
    ("pvGridL2", SYS, "/Ac/PvOnGrid/L2/Power", "float"),
    ("pvGridL3", SYS, "/Ac/PvOnGrid/L3/Power", "float"),
    ("pvOutL1", SYS, "/Ac/PvOnOutput/L1/Power", "float"),
    ("pvOutL2", SYS, "/Ac/PvOnOutput/L2/Power", "float"),
    ("pvOutL3", SYS, "/Ac/PvOnOutput/L3/Power", "float"),
    ("acSource", SYS, "/Ac/ActiveIn/Source", "enum"),
    ("dessTargetSoc", SYS, "/DynamicEss/TargetSoc", "float"),
    ("dessMode", SET, "/Settings/DynamicEss/Mode", "enum"),
    ("setpoint", SET, "/Settings/CGwacs/AcPowerSetPoint", "integer"),
    ("maxCharge", SET, "/Settings/CGwacs/MaxChargePower", "integer"),
    ("maxDischarge", SET, "/Settings/CGwacs/MaxDischargePower", "integer"),
    ("essState", SET, "/Settings/CGwacs/BatteryLife/State", "enum"),
    ("dvccCurrent", SET, "/Settings/SystemSetup/MaxChargeCurrent", "float"),
]
for i, (key, svc, path, typ) in enumerate(inputs):
    add({"type": "victron-input-custom", "service": svc, "path": path,
         "serviceObj": {"service": svc, "name": svc},
         "pathObj": {"path": path, "name": path, "type": typ},
         "name": key, "onlyChanges": False, "roundValues": "1"},
        170 + (i % 2) * 230, 180 + (i // 2) * 40, [[store_id]])
y_vebus = 180 + (len(inputs) // 2 + 1) * 40
add({"type": "victron-input-vebus", "service": VEBUS, "path": "/Mode",
     "serviceObj": {"service": VEBUS, "name": "MultiPlus/Quattro — KIES JE OMVORMER"},
     "pathObj": {"path": "/Mode", "type": "enum", "name": "Switch Position",
                 "enum": {"1": "Charger Only", "2": "Inverter Only", "3": "On", "4": "Off"}},
     "name": "vebusMode", "onlyChanges": False, "roundValues": "no"},
    170, y_vebus, [[store_id]])
add({"id": store_id, "type": "function", "name": "Waarde opslaan",
     "func": "const v = flow.get('v') || {};\nv[msg.topic] = msg.payload;\nflow.set('v', v);\n"
             "flow.set('lastUpdate', Date.now());\nreturn null;",
     "outputs": 0, "timeout": 0, "noerr": 0, "initialize": "", "finalize": "", "libs": []},
    720, 400, [])

# --------------------------------------------------------------------------
# 3. Webpagina + API
# --------------------------------------------------------------------------
y0 = y_vebus + 80
comment("3. Webpagina en API  —  open /energie in je browser", 240, y0)
html = (HERE / "dashboard.html").read_text(encoding="utf-8")

resp_html = nid()
tpl = nid()
add({"type": "http in", "name": "", "url": "/energie", "method": "get", "upload": False,
     "swaggerDoc": ""}, 130, y0 + 40, [[tpl]])
add({"id": tpl, "type": "template", "name": "Dashboard-pagina", "field": "payload",
     "fieldType": "msg", "format": "html", "syntax": "plain", "template": html,
     "output": "str"}, 340, y0 + 40, [[resp_html]])
add({"id": resp_html, "type": "http response", "name": "", "statusCode": "",
     "headers": {"content-type": "text/html; charset=utf-8", "cache-control": "no-store"}},
    560, y0 + 40, [])

STATE = r"""const v = flow.get('v') || {};
const cfg = flow.get('cfg') || {};
const sum = (...k) => { let t = 0, any = false; for (const x of k) if (typeof v[x] === 'number') { t += v[x]; any = true; } return any ? t : null; };

// Welke stand staat er echt ingesteld? (afgeleid uit de Victron-waarden)
function detect() {
    if (v.vebusMode === 2) return 'offgrid';
    if (v.essState === 9) return 'reserve';
    if (v.dessMode === 1 || v.dessMode === 4) return 'dess';
    if (v.maxDischarge === 0 && v.dvccCurrent === 0) return 'pause';
    if (typeof v.setpoint === 'number' && v.setpoint > 200) return 'charge';
    if (typeof v.setpoint === 'number' && v.setpoint < -200) return 'discharge';
    return null;
}
const detected = detect();
const chosen = flow.get('mode');
msg.payload = {
    lastUpdate: flow.get('lastUpdate') || 0,
    mode: chosen || detected,
    detected,
    confirmed: !!chosen ? chosen === detected : !!detected,
    soc: v.soc ?? null,
    battP: v.battP ?? null,
    gridP: sum('gridL1', 'gridL2', 'gridL3'),
    consP: sum('consL1', 'consL2', 'consL3'),
    pvP: sum('pvDc', 'pvGridL1', 'pvGridL2', 'pvGridL3', 'pvOutL1', 'pvOutL2', 'pvOutL3'),
    acSource: v.acSource ?? null,
    dessMode: v.dessMode ?? null,
    dessTargetSoc: v.dessTargetSoc ?? null,
    raw: v,
    cfg: { chargeW: cfg.chargeW, dischargeW: cfg.dischargeW }
};
return msg;"""
resp_json = nid()
f_state = nid()
add({"type": "http in", "name": "", "url": "/energie/api/state", "method": "get",
     "upload": False, "swaggerDoc": ""}, 150, y0 + 100, [[f_state]])
func("Status samenstellen", STATE, 380, y0 + 100, [[resp_json]], id=f_state)
add({"id": resp_json, "type": "http response", "name": "", "statusCode": "",
     "headers": {"cache-control": "no-store"}}, 620, y0 + 140, [])

f_prices_get = nid()
add({"type": "http in", "name": "", "url": "/energie/api/prices", "method": "get",
     "upload": False, "swaggerDoc": ""}, 150, y0 + 160, [[f_prices_get]])
func("Prijzen teruggeven",
     "msg.payload = flow.get('prices') || { prices: [], note: 'Nog geen prijzen opgehaald' };\nreturn msg;",
     390, y0 + 160, [[resp_json]], id=f_prices_get)

# --------------------------------------------------------------------------
# 4. Accu-stand toepassen
# --------------------------------------------------------------------------
y1 = y0 + 240
comment("4. Accu-stand toepassen  (schrijft naar de Victron-instellingen)", 270, y1)
APPLY = r"""const cfg = flow.get('cfg') || {};
const b = msg.req && msg.req.body || {};
const mode = b.mode;
const valid = ['dess', 'charge', 'discharge', 'pause', 'offgrid', 'reserve'];
const res = { payload: {}, res: msg.res, req: msg.req };
if (!valid.includes(mode)) {
    res.statusCode = 400; res.payload = { error: 'Onbekende stand: ' + mode };
    return [null, null, null, null, null, null, null, res];
}
const clamp = (w) => Math.max(0, Math.min(30000, Math.round(Number(w) || 0)));
if (b.chargeW != null) cfg.chargeW = clamp(b.chargeW);
if (b.dischargeW != null) cfg.dischargeW = clamp(b.dischargeW);
flow.set('cfg', cfg);

// Basis: alles terug naar "normaal"
const w = {
    dessMode: 0,
    setpoint: cfg.normalSetpoint ?? 30,
    maxCharge: -1,
    maxDischarge: -1,
    essState: cfg.normalEssState ?? 10,
    dvccCurrent: cfg.normalDvccCurrent ?? -1,
    vebusMode: 3
};
switch (mode) {
    case 'dess':      w.dessMode = 1; break;
    case 'charge':    w.setpoint = cfg.chargeW; w.maxCharge = cfg.chargeW; break;
    case 'discharge': w.setpoint = -cfg.dischargeW; w.maxDischarge = cfg.dischargeW; break;
    case 'pause':     w.maxDischarge = 0; w.dvccCurrent = 0; break;
    case 'offgrid':   w.vebusMode = 2; break;
    case 'reserve':   w.essState = 9; break;
}
flow.set('mode', mode);
node.status({ fill: 'blue', shape: 'dot', text: mode + ' @ ' + new Date().toLocaleTimeString() });
res.payload = { ok: true, mode, written: w };
const m = (v) => ({ payload: v });
// Volgorde: DESS uit/aan eerst, omvormer als laatste
return [m(w.dessMode), m(w.setpoint), m(w.maxCharge), m(w.maxDischarge),
        m(w.essState), m(w.dvccCurrent), m(w.vebusMode), res];"""
f_apply = nid()
add({"type": "http in", "name": "", "url": "/energie/api/mode", "method": "post",
     "upload": False, "swaggerDoc": ""}, 140, y1 + 140, [[f_apply]])
outs = [
    ("DESS-modus", SET, "/Settings/DynamicEss/Mode", "enum",
     {"0": "Off", "1": "Auto", "4": "Node-RED"}),
    ("Net-setpoint", SET, "/Settings/CGwacs/AcPowerSetPoint", "integer", None),
    ("Max laadvermogen", SET, "/Settings/CGwacs/MaxChargePower", "integer", None),
    ("Max ontlaadvermogen", SET, "/Settings/CGwacs/MaxDischargePower", "integer", None),
    ("ESS-stand", SET, "/Settings/CGwacs/BatteryLife/State", "enum",
     {"1": "Optimized w/ BatteryLife", "9": "Keep batteries charged",
      "10": "Optimized w/o BatteryLife"}),
    ("DVCC max laadstroom", SET, "/Settings/SystemSetup/MaxChargeCurrent", "float", None),
]
out_ids = []
for i, (name, svc, path, typ, enum) in enumerate(outs):
    po = {"path": path, "name": path, "type": typ}
    if enum:
        po["enum"] = enum
    out_ids.append(add({"type": "victron-output-custom", "service": svc, "path": path,
                        "serviceObj": {"service": svc, "name": svc}, "pathObj": po,
                        "name": name, "onlyChanges": False}, 700, y1 + 40 + i * 40, []))
out_ids.append(add({"type": "victron-output-vebus", "service": VEBUS, "path": "/Mode",
                    "serviceObj": {"service": VEBUS, "name": "MultiPlus/Quattro — KIES JE OMVORMER"},
                    "pathObj": {"path": "/Mode", "type": "enum", "name": "Switch Position",
                                "enum": {"1": "Charger Only", "2": "Inverter Only", "3": "On", "4": "Off"},
                                "writable": True},
                    "initial": "", "name": "Omvormer-modus"}, 700, y1 + 40 + 6 * 40, []))
resp_mode = add({"type": "http response", "name": "", "statusCode": "", "headers": {}},
                690, y1 + 40 + 7 * 40, [])
func("Stand toepassen", APPLY, 380, y1 + 140, [[o] for o in out_ids] + [[resp_mode]], outputs=8, id=f_apply)
next(n for n in nodes if n["id"] == f_apply)["outputLabels"] = ["DESS-modus", "Net-setpoint", "Max laden", "Max ontladen",
                             "ESS-stand", "DVCC laadstroom", "Omvormer", "HTTP-antwoord"]

# --------------------------------------------------------------------------
# 5. Stroomprijzen ophalen (EnergyZero, geen account nodig)
# --------------------------------------------------------------------------
y2 = y1 + 400
comment("5. Stroomprijzen ophalen via EnergyZero (elk kwartier + bij start)", 270, y2)
URL = r"""const now = new Date();
const from = new Date(now.getTime() - 30 * 3600e3);   // ruim: gisteren t/m morgen
const till = new Date(now.getTime() + 48 * 3600e3);
msg.url = 'https://api.energyzero.nl/v1/energyprices'
    + '?fromDate=' + from.toISOString() + '&tillDate=' + till.toISOString()
    + '&interval=4&usageType=1&inclBtw=true';
msg.method = 'GET';
return msg;"""
PARSE = r"""const cfg = flow.get('cfg') || {};
const extra = (cfg.inkoopOpslag || 0) + (cfg.energiebelasting || 0);
const list = (msg.payload && (msg.payload.Prices || msg.payload.prices)) || [];
if (msg.statusCode !== 200 || !list.length) {
    node.status({ fill: 'red', shape: 'ring', text: 'fout: ' + msg.statusCode });
    return null;   // oude prijzen blijven staan
}
const prices = list.map(p => ({ t: p.readingDate, p: +(p.price + extra).toFixed(5) }));
flow.set('prices', {
    prices,
    fetched: Date.now(),
    note: 'EnergyZero-marktprijs incl. btw + opslag + energiebelasting (zie Instellingen)'
});
node.status({ fill: 'green', shape: 'dot', text: prices.length + ' prijzen' });
return null;"""
http_req, f_parse = nid(), nid()
add({"type": "inject", "name": "Elk kwartier", "props": [{"p": "payload"}], "repeat": "900",
     "crontab": "", "once": True, "onceDelay": "5", "topic": "", "payload": "",
     "payloadType": "date"}, 130, y2 + 40, [[f_url]])
func("URL maken", URL, 320, y2 + 60, [[http_req]], id=f_url)
add({"id": http_req, "type": "http request", "name": "EnergyZero", "method": "use", "ret": "obj",
     "paytoqs": "ignore", "url": "", "tls": "", "persist": False, "proxy": "",
     "insecureHTTPParser": False, "authType": "", "senderr": False, "headers": []},
    500, y2 + 60, [[f_parse]])
func("Prijzen opslaan", PARSE, 690, y2 + 60, [], outputs=0, id=f_parse)

# Victron-verbinding (bestaat meestal al op de Cerbo; bij importeren mag je die laten staan)
nodes.append({"id": "victron-client-id", "type": "victron-client", "showValues": True,
              "contextStore": True, "enablePolling": False, "name": ""})

out = HERE / "energie-dashboard-flow.json"
out.write_text(json.dumps(nodes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print("geschreven:", out, len(nodes), "nodes")
