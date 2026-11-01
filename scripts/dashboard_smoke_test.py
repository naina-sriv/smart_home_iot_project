import sys, types, contextlib
from unittest.mock import MagicMock
calls = {"metric": [], "error": [], "success": [], "code": [], "info": []}
class CM(MagicMock):
    def __enter__(self, *a): return self
    def __exit__(self, *a): return False
def mk(button_value):
    st = types.ModuleType("streamlit")
    st.set_page_config = lambda **k: None
    st.cache_data = lambda f: f
    st.title = st.caption = st.write = st.dataframe = st.line_chart = st.pyplot = st.download_button = lambda *a, **k: None
    st.error = lambda m: calls["error"].append(m); st.success = lambda m: calls["success"].append(m)
    st.info = lambda m: calls["info"].append(m); st.code = lambda m: calls["code"].append(m)
    st.button = lambda *a, **k: button_value
    st.slider = lambda label, lo, hi, val=None, step=None: val if val is not None else lo
    st.multiselect = lambda label, opts, default=None: default
    st.date_input = lambda label, val, **k: val
    class Col(CM):
        def metric(self, label, value): calls["metric"].append((label, value))
        def subheader(self, *a): pass
        def line_chart(self, *a): pass
        def dataframe(self, *a): pass
    st.columns = lambda n: [Col() for _ in range(n if isinstance(n, int) else len(n))]
    st.tabs = lambda names: [CM() for _ in names]
    sb = types.SimpleNamespace(header=lambda *a: None, slider=st.slider, multiselect=st.multiselect, date_input=st.date_input)
    st.sidebar = sb
    return st
for btn in (False, True):
    for k in calls: calls[k].clear()
    sys.modules["streamlit"] = mk(btn)
    src = open("dashboard/app.py").read()
    exec(compile(src, "dashboard/app.py", "exec"), {"__name__": "__main__", "__file__": "dashboard/app.py"})
    print("button =", btn, "| OK")
    print(" KPIs:", calls["metric"][:5])
    print(" banner:", calls["error"] or calls["success"], "| telegram:", calls["info"], calls["code"])
