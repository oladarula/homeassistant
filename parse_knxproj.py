import sys, json
from xknxproject import XKNXProj
p = XKNXProj(sys.argv[1]).parse()
json.dump({"ok": True, "error": None, "result": p}, open(sys.argv[2], "w"), ensure_ascii=False, default=str)
print(p["info"])
