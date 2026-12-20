"""Rebuild the two in-page tools and the clean offline copies from their standalone sources."""
import argparse
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parents[1]
START = "// BEGIN combined areas (tools/sync_areas.py)"
END = "// END combined areas"


def quoted(s):
    return json.dumps(s, ensure_ascii=False).replace("<", r"\u003c")


def replace_once(text, pattern, value):
    out, changes = re.subn(pattern, lambda _: value, text, flags=re.MULTILINE)
    if changes != 1:
        raise ValueError(f"Expected one match for {pattern}, got {changes}")
    return out


def component(name, filename, count):
    html = (BASE / "downloads" / filename).read_text(encoding="utf-8")
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", html, re.S)
    if len(scripts) != count:
        raise ValueError(f"Check scripts in {filename}")
    markup = re.search(r"<body>(.*?)<script", html, re.S)[1]
    markup = re.sub(r"<noscript>.*?</noscript>", "", markup, flags=re.S)
    css = re.search(r"<style>(.*?)</style>", html, re.S)[1]
    css = re.sub(r":root|\bbody(?=\s*\{)", ".sim-content", css)
    # Keep one page scroller. Horizontal overflow on maps and tables remains native.
    css += """
nav{position:static}
.sim-content{min-width:0;max-width:100%;overflow:visible}
@media (max-width:900px),(pointer:coarse){
  .log{max-height:none;overflow:visible}
  input,select,textarea{font-size:16px}
}
"""
    shell = '<style>'+css+'</style><div class="sim-content embedded">'+markup+'</div>'
    code = "\n".join(scripts)
    # Select and listen inside the component. Downloads and print use the real document.
    for method in ("getElementById", "querySelectorAll", "addEventListener"):
        code = code.replace("document." + method, "areaRoot." + method)
    if name == "Disk":
        # Standalone v1.1.1 can still be embedded by older labs. The combined version
        # needs no separate document, size notifications or postMessage protocol.
        code = replace_once(code, r"^function announce\(\).*?$", "")
        code = code.replace("announce();", "").replace("announce()", "")
        code = replace_once(code, r"^function scrollTop\(\).*?$",
                            "function scrollTop(){scrollToArea(areaRoot.host)}")
        code = replace_once(code, r"^function jumpTo\(id\)\{[\s\S]*?^\}$",
                            "function jumpTo(id){scrollToArea(areaRoot.host,$(id))}")
        code = replace_once(code, r'^window.addEventListener\("message".*?$', "")
        code = replace_once(code, r"^if\(window.parent!==window&&typeof ResizeObserver.*?$", "")
        code = replace_once(code, r"^if\(window.parent!==window\)document.body.classList.*?$", "")
        code = replace_once(code, r'^    if\(window.frameElement\?\.id==="diskFrame"[\s\S]*?else saveLabJSON\(data,filename\);',
                            "    saveLabJSON(data,filename);")
        code = replace_once(code, r"^// Pohranom upravlja glavni dokument[\s\S]*?^\}$", "")
    else:
        code = code.replace("window.scrollTo(0,0)", "scrollToArea(areaRoot.host)")
    for forbidden in ("window.parent", "window.frameElement", "postMessage(", "window.scrollTo(", "</script"):
        if forbidden in code:
            raise ValueError(f"Check {forbidden} in {filename}")
    return ("function start"+name+"(areaRoot){\n"
            "  areaRoot.innerHTML="+quoted(shell)+";\n"+code+"\n}\n")


def build():
    index = BASE / "index.html"
    source = index.read_text(encoding="utf-8")
    components = [
        START,
        component("Disk", "Upravljanje_diskovima_simulator.html", 1),
        component("Backup", "Sigurnosne_kopije_simulator.html", 3),
        END,
    ]
    source = replace_once(source, re.escape(START)+r"[\s\S]*?"+re.escape(END),
                          "\n".join(components))
    for key, pattern in [("APP_HEAD", r'<head>\n(.*?)<style id="raid-style">'),
                         ("APP_SHELL", r'<body>\n(.*?)<script id="raid-code">')]:
        body = re.search(pattern, source, re.S)[1]
        source = replace_once(source, r"^const "+key+r"=.*?;$", "const "+key+"="+quoted(body)+";")
    return source.encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if any of the three targets is stale")
    args = parser.parse_args()
    data = build()
    for target in ("index.html", "downloads/Laboratorij_pohrane_i_oporavka.html", "downloads/RAID_simulator.html"):
        path = BASE / target
        if args.check:
            if path.read_bytes() != data:
                raise SystemExit(f"Out of date: {target}")
        else:
            path.write_bytes(data)
