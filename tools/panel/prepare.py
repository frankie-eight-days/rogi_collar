"""Create ONLY the panel's project-relative auxiliary library and tooling definition with Konnect."""

import argparse
import itertools
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = ROOT / "hardware/collar"
D = ROOT / "hardware/panel"
project = D / "rogi-6up.kicad_pro"
pcb = project.with_suffix(".kicad_pcb")
library = D / "RogiPanel.pretty"
libfile = library / "Break_6x080_R1444.kicad_mod"


def rpc(method, params=None, notice=False):
    if params is None:
        params = {}
    uid = next(ids)
    d = dict(jsonrpc="2.0", method=method, params=params)
    if not notice:
        d["id"] = uid
    m.stdin.write(json.dumps(d) + "\n")
    m.stdin.flush()
    if not notice:
        for line in m.stdout:
            ans = json.loads(line)
            if ans.get("id") == uid:
                if "error" in ans:
                    raise RuntimeError(ans["error"])
                return ans["result"]
        raise RuntimeError("No Konnect response")


def call(tool, **kw):
    d = rpc("tools/call", dict(name=tool, arguments=kw))
    if d.get("isError"):
        raise RuntimeError(d)
    return json.loads(d["content"][0]["text"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args()
    ids = itertools.count(1)
    m = subprocess.Popen(
        [os.environ.get("KONNECT", str(Path.home() / "tools/konnect/konnect"))],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    rpc(
        "initialize",
        dict(
            protocolVersion="2024-11-05",
            capabilities={},
            clientInfo=dict(name="Rogi panel", version="1.0"),
        ),
    )
    rpc("notifications/initialized", notice=True)
    print(call("get_active_toolsets")["total_active_tools"])
    call("list_toolboxes")
    assert not call(
        "load_toolset",
        name=["project", "pcb_board", "pcb_export", "manufacturing", "verification", "library"],
    ).get("errors")
    print(call("get_project_info", path=str(source / "rogi-collar.kicad_pro")))
    print(call("get_board_info", board=str(source / "rogi-collar.kicad_pcb")))
    assert not list(D.glob("*.lck"))
    D.mkdir(exist_ok=True)
    library.mkdir(exist_ok=True)
    if not project.exists():
        shutil.copy2(source / "rogi-collar.kicad_pro", project)
    print(call("get_project_info", path=str(project)))
    if args.preflight:
        print(call("get_board_info", board=str(pcb)))
        print(call("validate_for_manufacturing", board=str(pcb), fab_house="jlcpcb"))
    else:
        for nick, path in [("Rogi", (source / "Rogi.pretty")), ("RogiPanel", library)]:
            print(
                call(
                    "register_footprint_library",
                    nickname=nick,
                    library_path=str(path),
                    project=str(project),
                    scope="project",
                    replace_existing=True,
                )
            )
        if not libfile.exists():
            pads = []
            for j in range(6):
                q = (j - 2.5) * 2 * math.asin(1.10 / (2 * 14.44))
                pads.append(
                    dict(
                        number="",
                        type="np_thru_hole",
                        shape="circle",
                        x=round(14.44 * (math.cos(q) - 1), 6),
                        y=round(14.44 * math.sin(q), 6),
                        width=0.80,
                        height=0.80,
                        drill=0.80,
                        layers=["*.Cu", "*.Mask"],
                    )
                )
            print(
                call(
                    "create_footprint",
                    name=libfile.stem,
                    output=str(libfile),
                    body_width=1.0,
                    body_height=6.32,
                    description="Recessed mouse bites on R14.44 mm. Six 0.80 mm NPTH drills at 1.10 mm chord pitch.",
                    pads=pads,
                )
            )
            for layer in ("F.SilkS", "F.Fab", "F.CrtYd"):
                print(
                    call(
                        "set_footprint_graphics",
                        footprint_path=str(libfile),
                        selector=dict(layer=layer),
                        mode="delete",
                    )
                )
        data = call("get_footprint_info", footprint_path=str(libfile), include_pads=True)
        assert len(data["pads"]) == 6
        print(data["pads"][0])
    m.stdin.close()
