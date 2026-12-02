"""Verify the bundled UI loads and the pywebview JS bridge responds."""
import os
import shutil
import sys
import tempfile
import time

import webview

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auto_clipper.api import Api
from auto_clipper.utils import resource_path

TEST_DIR = tempfile.mkdtemp(prefix="ac-ui-test-")


class TestApi(Api):
    """Keep the UI test away from the real settings file."""

    def _settings_file(self) -> str:
        return os.path.join(TEST_DIR, "settings.json")


def check(window: webview.Window) -> None:
    try:
        if not window.events.loaded.wait(20):
            raise RuntimeError("window never loaded")
        time.sleep(1.5)
        print("title:", window.title)
        print("dom ready:", window.evaluate_js("document.readyState"))
        print("drop zone:", window.evaluate_js("!!document.getElementById('drop-zone')"))
        link_check = window.evaluate_js(
            "(() => {"
            "  const input = document.getElementById('url-input');"
            "  const btn = document.getElementById('url-btn');"
            "  const bar = document.querySelector('.link-bar');"
            "  const dz = document.getElementById('drop-zone');"
            "  if (!input || !btn || !bar) return { ok: false };"
            "  const r = input.getBoundingClientRect();"
            "  return {"
            "    ok: !!input.offsetParent && r.width > 40 && r.height > 10,"
            "    aboveDropZone: bar.getBoundingClientRect().top < dz.getBoundingClientRect().top,"
            "    buttonText: btn.textContent.trim(),"
            "    placeholder: input.getAttribute('placeholder')"
            "  };"
            "})()"
        )
        print("link bar:", link_check)
        assert link_check and link_check.get("ok"), "link input is not visible"
        assert link_check.get("aboveDropZone"), "link bar should sit above the drop zone"
        queue_check = window.evaluate_js(
            "(() => {"
            "  const panel = document.querySelector('.queue-panel');"
            "  const input = document.getElementById('queue-input');"
            "  const list = document.getElementById('queue-list');"
            "  const layout = document.getElementById('layout-select');"
            "  const start = document.getElementById('queue-start-btn');"
            "  if (!panel || !input || !list || !layout || !start) return { ok: false };"
            "  const r = input.getBoundingClientRect();"
            "  return {"
            "    ok: true,"
            "    inputVisible: !!input.offsetParent && r.width > 80 && r.height > 30,"
            "    layoutOptions: Array.from(layout.options).map(o => o.value),"
            "    emptyMessage: !!list.querySelector('.queue-empty')"
            "  };"
            "})()"
        )
        print("queue panel:", queue_check)
        assert queue_check and queue_check.get("ok"), "queue panel is missing"
        assert queue_check.get("inputVisible"), "queue paste box is not visible"
        assert "vertical" in queue_check.get("layoutOptions", []), "vertical layout missing"
        assert queue_check.get("emptyMessage"), "empty queue hint missing"
        print("api methods:", window.evaluate_js("typeof window.pywebview.api.analyze"))
        window.run_js("window.pywebview.api.get_state().then(r => window.__state = r)")
        time.sleep(1.0)
        state = window.evaluate_js("window.__state && JSON.stringify(window.__state)")
        print("bridge state:", (state or "")[:220])
        assert state and '"status"' in state
        print("UI BRIDGE TEST PASSED")
    except Exception as exc:
        print("UI BRIDGE TEST FAILED:", exc)
    finally:
        sys.stdout.flush()
        window.destroy()
        shutil.rmtree(TEST_DIR, ignore_errors=True)
        time.sleep(0.5)
        os._exit(0)


def main() -> None:
    api = TestApi()
    window = webview.create_window(
        "Auto-Clipper test",
        resource_path(os.path.join("ui", "index.html")),
        js_api=api,
        width=1000,
        height=700,
    )
    api.attach_window(window)
    webview.start(check, args=window)


if __name__ == "__main__":
    main()
