#!/usr/bin/env python3
"""Keep the Chinese translations in step with the English sources.

Every translated file is listed in skill/ai-gym-builder/i18n/sources.json with
the English file it follows and the git blob hash of that English file at the
time it was translated. When someone edits an English source, its hash no
longer matches and `check` fails (tests/test_i18n.py runs it in CI), so a
translation cannot quietly fall behind.

Usage, from the repo root:
    python3 tools/i18n.py check            # exit 1 if any translation is stale
    python3 tools/i18n.py status           # list every translation and its state
    python3 tools/i18n.py diff FILE        # what changed in FILE's English source since it was translated
    python3 tools/i18n.py stamp FILE...    # after updating FILE, record the English source as translated
    python3 tools/i18n.py hans FILE...     # rebuild zh-Hans from zh-Hant for FILE (needs: pip install opencc-python-reimplemented)

Workflow when `check` fails:
    1. python3 tools/i18n.py diff skill/ai-gym-builder/i18n/zh-Hant/SKILL.md
    2. Edit the zh-Hant file to match.
    3. python3 tools/i18n.py hans skill/ai-gym-builder/i18n/zh-Hant/SKILL.md   (writes zh-Hans, review it)
    4. python3 tools/i18n.py stamp skill/ai-gym-builder/i18n/zh-Hant/SKILL.md skill/ai-gym-builder/i18n/zh-Hans/SKILL.md

The hash is git's blob hash of the file with CRLF turned into LF, so
`git diff <old hash> <new hash>` shows exactly what changed. Standard library
only, except `hans`.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, "skill", "ai-gym-builder", "i18n")
SOURCES = os.path.join(I18N, "sources.json")
LANGS = ("zh-Hant", "zh-Hans")


def rel(path):
    return os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")


def blob_hash_bytes(data):
    """git hash-object of these bytes, with CRLF normalised to LF."""
    data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def blob_hash(path):
    """git hash-object for the file with CRLF normalised to LF."""
    with open(os.path.join(ROOT, path), "rb") as f:
        return blob_hash_bytes(f.read())


def load():
    with open(SOURCES, encoding="utf-8") as f:
        return json.load(f)


def save(doc):
    doc["files"] = dict(sorted(doc["files"].items()))
    with open(SOURCES, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)
        f.write("\n")


def translated_files_on_disk():
    """Every file under i18n/zh-*/, plus the root-level Chinese docs."""
    found = set()
    for lang in LANGS:
        base = os.path.join(I18N, lang)
        for dirpath, _, filenames in os.walk(base):
            for fn in filenames:
                if not fn.startswith("."):
                    found.add(rel(os.path.join(dirpath, fn)))
    for fn in os.listdir(ROOT):
        if re.match(r"^(README|DISCLAIMER)\.zh-Han[st]\.md$", fn):
            found.add(fn)
    return found


def problems(doc=None):
    """List of (translation, kind, detail). kind: stale, missing_source,
    missing_translation, unlisted."""
    doc = doc or load()
    out = []
    files = doc.get("files", {})
    for tr, entry in sorted(files.items()):
        src = entry.get("source")
        if not os.path.isfile(os.path.join(ROOT, tr)):
            out.append((tr, "missing_translation", "listed in sources.json but not on disk"))
            continue
        if not src or not os.path.isfile(os.path.join(ROOT, src)):
            out.append((tr, "missing_source", "English source %r not found" % src))
            continue
        now = blob_hash(src)
        if now != entry.get("source_hash"):
            out.append((tr, "stale", "%s changed since translation (%s -> %s)"
                        % (src, (entry.get("source_hash") or "none")[:10], now[:10])))
    for tr in sorted(translated_files_on_disk() - set(files)):
        out.append((tr, "unlisted", "translation not listed in sources.json"))
    return out


def cmd_check(_args):
    found = problems()
    if not found:
        print("i18n: all %d translations match their English sources" % len(load()["files"]))
        return 0
    print("i18n: %d translation(s) need attention:" % len(found), file=sys.stderr)
    for tr, kind, detail in found:
        print("  %-11s %s: %s" % (kind, tr, detail), file=sys.stderr)
    print("Update the translation, then run: python3 tools/i18n.py stamp <file>  "
          "(see python3 tools/i18n.py diff <file>)", file=sys.stderr)
    return 1


def cmd_status(_args):
    doc = load()
    bad = {tr: kind for tr, kind, _ in problems(doc)}
    for tr, entry in sorted(doc["files"].items()):
        print("%-8s %s  <-  %s" % (bad.get(tr, "ok"), tr, entry["source"]))
    for tr, kind in sorted(bad.items()):
        if tr not in doc["files"]:
            print("%-8s %s" % (kind, tr))
    return 0


def cmd_diff(args):
    doc = load()
    tr = rel(args.file)
    entry = doc["files"].get(tr)
    if not entry:
        print("%s is not listed in sources.json" % tr, file=sys.stderr)
        return 2
    old, src = entry["source_hash"], entry["source"]
    if old == blob_hash(src):
        print("%s: English source unchanged" % tr)
        return 0
    try:
        new = subprocess.run(["git", "hash-object", "-w", src], cwd=ROOT, capture_output=True,
                             text=True, check=True).stdout.strip()
        return subprocess.call(["git", "--no-pager", "diff", old, new], cwd=ROOT)
    except (OSError, subprocess.CalledProcessError):
        print("git could not show the diff (the old version may not be committed). "
              "Compare %s with its history by hand." % src, file=sys.stderr)
        return 1


def cmd_stamp(args):
    doc = load()
    for path in args.files:
        tr = rel(path)
        entry = doc["files"].get(tr)
        if entry is None:
            if not args.source:
                print("%s is new: pass --source <English file>" % tr, file=sys.stderr)
                return 2
            entry = doc["files"][tr] = {"source": rel(args.source)}
        entry["source_hash"] = blob_hash(entry["source"])
        print("stamped %s  <-  %s %s" % (tr, entry["source"], entry["source_hash"][:10]))
    save(doc)
    return 0


# ------------------------------------------------------------- zh-Hans build

# Applied in order after OpenCC's Taiwan-to-mainland conversion. Longer
# phrases first. Keep in step with i18n/glossary.md.
HANS_TERMS = [
    # language and file names
    ("繁体中文版（台湾、香港用语）", "简体中文版（中国大陆用语）"),
    ("全程用繁体中文回复，使用台湾或香港健身房常用的说法", "全程用简体中文回复，使用中国大陆健身房常用的说法"),
    ("全程用繁体中文，使用台湾或香港健身房常用的说法", "全程用简体中文，使用中国大陆健身房常用的说法"),
    ("回复用繁体中文", "回复用简体中文"),
    ("纪录页就会显示繁体中文", "记录页就会显示简体中文"),
    ("单档版（繁体中文）", "单档版（简体中文）"),
    # gym terms
    ("杠铃背蹲举", "杠铃深蹲"), ("背蹲举", "杠铃深蹲"), ("前蹲举", "前蹲"),
    ("罗马尼亚硬举", "罗马尼亚硬拉"), ("六角杠硬举", "六角杠硬拉"), ("传统硬举", "传统硬拉"), ("硬举", "硬拉"),
    ("站姿杠铃肩推", "站姿杠铃推举"),
    ("滑轮下拉", "高位下拉"), ("滑轮下压", "绳索下压"), ("滑轮机", "龙门架"), ("滑轮", "绳索"),
    ("腿推", "腿举"), ("腿伸屈", "腿屈伸"), ("行进弓箭步", "行进箭步蹲"), ("弓箭步", "箭步蹲"),
    ("上斜伏地挺身", "上斜俯卧撑"), ("伏地挺身", "俯卧撑"),
    ("背伸展", "山羊挺身"), ("侧棒式", "侧平板支撑"), ("棒式", "平板支撑"), ("农夫走路", "农夫行走"),
    ("板凳撑体", "凳上臂屈伸"), ("卧推椅", "卧推凳"), ("杠片", "杠铃片"), ("杠铃铃片", "杠铃片"),
    ("安全杠", "保护杠"), ("飞轮", "动感单车"), ("单边（每颗）", "单边（每只）"), ("每颗", "每只"), ("一颗", "一只"),
    ("登阶", "登台阶"), ("死虫式", "死虫"),
    ("痠痛", "酸痛"), ("痠", "酸"),
    ("课表", "训练计划"), ("纪录页", "记录页"), ("个人纪录", "个人记录"), ("纪录", "记录"),
    ("医师", "医生"),
    ("营养师", "注册营养师"), ("注册注册营养师", "注册营养师"),
    ("妇女健康物理治疗师", "女性健康物理治疗师"), ("助产师", "助产士"), ("气喘", "哮喘"),
    ("鼠蹊部", "腹股沟"), ("饭店", "酒店"),
    ("自体重", "自重"), ("单脚", "单腿"), ("腿后侧", "腘绳肌"), ("重训", "力量训练"), ("肌力", "力量"),
    ("训练训练计划", "训练计划"), ("力量训练训练", "力量训练"),
    # everyday words OpenCC leaves in Taiwan form, or turns into computing terms
    ("内核", "核心"), ("调度任务", "定时任务"), ("调度", "定时"), ("基本数据", "基本信息"),
    ("个人识别数据", "个人身份信息"), ("建置", "搭建"), ("本档", "本文件"), ("原档", "原文件"),
    ("存盘", "保存"), ("批量", "批次"), ("筛检", "筛查"), ("转介", "转诊"), ("暱称", "昵称"), ("卡关", "卡住"), ("画面", "页面"),
    ("缺省", "默认"), ("预设", "默认"), ("帐号", "账号"), ("行事历", "日历"), ("试算表", "电子表格"),
    ("汇出", "导出"), ("汇入", "导入"), ("登入", "登录"), ("重新整理", "刷新"), ("分页", "标签页"),
    ("范本", "模板"), ("存档", "保存"), ("储存", "保存"), ("透过", "通过"), ("执行程序", "运行程序"),
    ("撷取", "获取"), ("萤幕", "屏幕"), ("点选", "点击"), ("即时", "实时"),
    ("资讯", "信息"), ("公分", "厘米"), ("讯息", "消息"), ("简讯", "短信"),
    ("使用者", "用户"), ("自订", "自定义"),
    ("HTML 档", "HTML 文件"), ("zip 档", "zip 文件"), ("单档", "单文件"), ("JSON 档", "JSON 文件"), ("CSV 档", "CSV 文件"),
    ("范例", "示例"),
    ("助理", "助手"), ("接口", "界面"), ("截屏", "截图"),
    ("MIT 授权", "MIT 许可证"), ("唯读", "只读"), ("推播", "推送"), ("档案", "文件"),
]


def to_hans(text):
    try:
        import opencc
    except ImportError:
        sys.exit("hans needs OpenCC: pip install opencc-python-reimplemented")
    conv = opencc.OpenCC("tw2sp")
    # Protect code spans, fenced blocks and URLs: ids and paths stay as they are.
    keep = []

    def hold(m):
        keep.append(m.group(0))
        return "\x00%d\x00" % (len(keep) - 1)

    # A URL ends at whitespace, a closing bracket or any CJK character, so the
    # Chinese text right after a Markdown link ("...zip)。瀏覽器...") still converts.
    protected = re.sub(r"```.*?```|`[^`\n]+`|https?://[^\s)\]>\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]+|<[a-z][^>\n]*>",
                       hold, text, flags=re.S)
    out = conv.convert(protected)
    for old, new in HANS_TERMS:
        out = out.replace(old, new)
    # Restore protected spans as they were. Language codes are switched after.
    def back(m):
        s = keep[int(m.group(1))]
        if re.search(r"[\u4e00-\u9fff]", s) and not s.startswith("http"):
            s = conv.convert(s)
            for old, new in HANS_TERMS:
                s = s.replace(old, new)
        return s
    return swap_lang_codes(re.sub(r"\x00(\d+)\x00", back, out))


def swap_lang_codes(text):
    """Point zh-Hant paths and codes at zh-Hans, one line at a time.

    A line that already names zh-Hans lists both variants on purpose
    ("README.zh-Hant.md, README.zh-Hans.md", "--lang zh-Hant or --lang zh-Hans"),
    so it is left as it is. Swapping it would name the same file twice.
    """
    return "".join(line if "zh-Hans" in line else line.replace("zh-Hant", "zh-Hans")
                   for line in text.splitlines(keepends=True))


def cmd_hans(args):
    doc = load()
    for path in args.files:
        tr = rel(path)
        if "zh-Hant" not in tr:
            print("%s is not a zh-Hant file" % tr, file=sys.stderr)
            return 2
        target = tr.replace("zh-Hant", "zh-Hans")
        with open(os.path.join(ROOT, tr), encoding="utf-8") as f:
            text = f.read()
        out = to_hans(text)
        # The language links at the top of root docs: point back at zh-Hant.
        out = re.sub(r"^\[English\]\(([\w.]+?)\.md\) \| .*$",
                     lambda m: "[English](%s.md) | [繁體中文](%s.zh-Hant.md) | 简体中文" % (m.group(1), m.group(1)),
                     out, count=1, flags=re.M)
        os.makedirs(os.path.dirname(os.path.join(ROOT, target)) or ROOT, exist_ok=True)
        with open(os.path.join(ROOT, target), "w", encoding="utf-8", newline="\n") as f:
            f.write(out)
        if tr in doc["files"]:
            doc["files"][target] = dict(doc["files"][tr])
        print("wrote %s (review it, then stamp both files)" % target)
    save(doc)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    d = sub.add_parser("diff")
    d.add_argument("file")
    d.set_defaults(fn=cmd_diff)
    s = sub.add_parser("stamp")
    s.add_argument("files", nargs="+")
    s.add_argument("--source", help="English source, for a translation not yet listed")
    s.set_defaults(fn=cmd_stamp)
    h = sub.add_parser("hans")
    h.add_argument("files", nargs="+")
    h.set_defaults(fn=cmd_hans)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
