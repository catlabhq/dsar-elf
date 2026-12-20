"""Print a desk release manifest for the demo: verdict, what goes out, what a person must decide."""
import json, sys
v = json.load(open(sys.argv[1]))
items = v.get("items")
n = items if isinstance(items, int) else len(items or [])
masked = v.get("masked")
masked = masked if isinstance(masked, int) else len(masked or [])
print(f"verdict:          {v['verdict']}")
print(f"records:          {n}  (third-party values masked: {masked})")
print(f"deliver to:       {v.get('deliver_to', '-')}  (the address on file)")
print(f"request message:  {v.get('request_message', '-')}")
for r in v.get("reasons", [])[:3]:
    print("reason:          ", r[:110])
if v.get("needs_human_confirmation"):
    print("for the person who signs:")
    for h in v["needs_human_confirmation"]:
        print("  -", h[:120])
