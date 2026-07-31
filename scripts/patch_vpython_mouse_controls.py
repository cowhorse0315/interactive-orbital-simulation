"""Patch VPython's bundled glow.min.js so mouse controls work without modifier keys.

VPython's native mouse mapping requires holding Ctrl while left-click-dragging
to rotate the scene (plain left-drag does nothing, which is easy to mistake for
a trackpad/OS bug). This patches the installed package so:

    plain left-drag   -> rotate
    right-drag         -> pan
    Shift+left-drag     -> pan   (unchanged)
    Alt+left / middle   -> zoom  (unchanged)

The patch lives in site-packages, not this repo, so it is lost every time
vpython is (re)installed. Run this script after any `pip install vpython`,
or just run the app — renderer.py calls it automatically on startup.
"""
import os

import vpython

_OLD = (
    'rotating=cvs.userspin&&(ev.which==3||ev.which==1&&cvs.mouse.ctrl&&!cvs.mouse.alt);'
    'zooming=cvs.userzoom&&(ev.which==2||ev.which==1&&cvs.mouse.alt&&!cvs.mouse.ctrl||leftButton&&rightButton);'
    'panning=cvs.userpan&&ev.which==1&&cvs.mouse.shift;'
    'if(ev.which==3&&!(rotating||zooming))return;'
)

_NEW = (
    'rotating=cvs.userspin&&(ev.which==1&&!cvs.mouse.alt&&!cvs.mouse.shift);'
    'zooming=cvs.userzoom&&(ev.which==2||ev.which==1&&cvs.mouse.alt||leftButton&&rightButton);'
    'panning=cvs.userpan&&(ev.which==3||ev.which==1&&cvs.mouse.shift);'
    'if(ev.which==3&&!(rotating||zooming||panning))return;'
)


def glow_js_path():
    return os.path.join(
        os.path.dirname(vpython.__file__), "vpython_libraries", "glow.min.js"
    )


def patch_glow_mouse_controls():
    """Apply the mouse-control patch. Returns 'patched', 'already_patched', or
    raises RuntimeError if neither the old nor new pattern is found (glow.min.js
    changed shape upstream and this patch needs to be re-derived)."""
    path = glow_js_path()
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if _NEW in content:
        return "already_patched"

    if _OLD not in content:
        raise RuntimeError(
            f"Could not find expected mousedown handler in {path}. "
            "vpython's glow.min.js may have changed — patch needs updating."
        )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content.replace(_OLD, _NEW))
    return "patched"


if __name__ == "__main__":
    result = patch_glow_mouse_controls()
    print(f"{result}: {glow_js_path()}")
