import re, glob, py_compile, shutil, os

FILES = ["content1.py", "content2.py", "content3.py", "content4.py", "appendices.py"]
src = {f: open(f).read() for f in FILES}

pairs = []
cas = open("reviews/casais.md").read().split("## Para conversar a dois")[0]
for m in re.finditer(r'\*\*Trecho atual[^*]*:\*\*\s*(["`])(.+?)\1\s*\n+\*\*Substituto[^*]*:\*\*\s*(["`])(.+?)\3', cas, re.S):
    pairs.append(("casais", m.group(2), m.group(4), m.group(1) == "`"))
pre = open("reviews/presbiteriano.md").read().split("## 2.")[0]
for m in re.finditer(r'Trecho:\s*`(.+?)`.*?Substituir por:\s*`(.+?)`', pre, re.S):
    pairs.append(("presb", m.group(1), m.group(2), False))

ok, fail = [], []
for who, old, new, code in pairs:
    if old.startswith("Querido irmão"):  # carta lives in build file
        fail.append((who, old)); continue
    hit = False
    for f in FILES:
        if old in src[f]:
            rep = new if code else new.replace('"', "“")
            src[f] = src[f].replace(old, rep, 1); hit = True; break
    (ok if hit else fail).append((who, old[:90]))
for f in FILES:
    open(f, "w").write(src[f]); py_compile.compile(f, doraise=True)
print("applied", len(ok)); print("FAILED:")
for w, o in fail: print(" ", w, "|", o)
