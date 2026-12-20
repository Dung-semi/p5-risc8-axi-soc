import sys, re
want = sys.argv[2].split(",")
scope = []
for line in open(sys.argv[1]):
    if line.startswith("$enddefinitions"): break
    t = line.split()
    if not t: continue
    if t[0] == "$scope": scope.append(t[2])
    elif t[0] == "$upscope": scope.pop()
    elif t[0] == "$var":
        path = ".".join(scope + [t[4]])
        if any(path.endswith("." + w) for w in want): print(path, t[2])
