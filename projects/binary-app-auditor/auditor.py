#!/usr/bin/env python3
"""Zero-dependency defensive static security & compliance auditor for PE / ELF / Mach-O / APK / source files.

Strictly for auditing your own build artifacts, authorized files, or isolated lab samples in read-only mode.
Never executes target files. Masks matched secrets before printing reports.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CHUNK_SIZE = 65536
MAX_TEXT_SCAN_BYTES = 2 * 1024 * 1024  # 2 MB cap per file for regex text scanning
MAX_ZIP_ENTRIES = 10000
SEVERITY_RANK = {"info": 0, "low": 1, "medium": 2, "high": 3}

IMAGE_SCN_MEM_EXECUTE = 0x20000000
IMAGE_SCN_MEM_WRITE = 0x80000000
DLL_CHAR_DYNAMIC_BASE = 0x0040  # ASLR
DLL_CHAR_NX_COMPAT = 0x0100     # DEP/NX
DLL_CHAR_GUARD_CF = 0x4000      # Control Flow Guard

PT_LOAD = 1
PT_GNU_STACK = 0x6474E551
PT_GNU_RELRO = 0x6474E552
PF_X = 0x1
PF_W = 0x2
PF_R = 0x4


def sha256_and_entropy(path: Path) -> tuple[str, float, int]:
    """Compute SHA256 hash and Shannon entropy in streaming chunks."""
    h = hashlib.sha256()
    counts: Counter[int] = Counter()
    total = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            h.update(chunk)
            counts.update(chunk)
            total += len(chunk)
    if total == 0:
        return h.hexdigest(), 0.0, 0
    ent = -sum((c / total) * math.log2(c / total) for c in counts.values())
    return h.hexdigest(), round(ent, 3), total


def bytes_entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = Counter(data)
    total = len(data)
    return round(-sum((c / total) * math.log2(c / total) for c in counts.values()), 3)


def mask_secret(val: str) -> str:
    s = val.strip()
    if len(s) <= 8:
        return "****"
    return f"{s[:4]}****{s[-4:]}"


def sniff_format(head: bytes) -> str:
    if head.startswith(b"MZ"):
        return "PE"
    if head.startswith(b"\x7fELF"):
        return "ELF"
    if head[:4] in (b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
        return "Mach-O"
    if head.startswith(b"PK\x03\x04"):
        return "ZIP"
    if head.startswith(b"dex\n"):
        return "DEX"
    if head.startswith(b"\x1f\x8b\x08"):
        return "GZIP"
    # Heuristic check for UTF-8 text
    if head and b"\x00" not in head:
        try:
            head.decode("utf-8")
            return "TEXT"
        except UnicodeDecodeError:
            pass
    return "BINARY"


def inspect_pe(path: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    meta: dict[str, Any] = {}
    findings: list[dict[str, str]] = []
    with path.open("rb") as f:
        dos = f.read(64)
        if len(dos) < 64 or not dos.startswith(b"MZ"):
            return meta, findings
        e_lfanew = struct.unpack_from("<I", dos, 0x3C)[0]
        f.seek(e_lfanew)
        sig = f.read(4)
        if sig != b"PE\x00\x00":
            findings.append({
                "id": "PE-BAD-SIG",
                "severity": "low",
                "title": "包含 MZ 头但未定位到标准 PE\\0\\0 签名",
                "detail": f"e_lfanew=0x{e_lfanew:x}",
            })
            return meta, findings

        coff = f.read(20)
        if len(coff) < 20:
            return meta, findings
        machine, num_sections, ts, _, _, opt_size, _ = struct.unpack("<HHIIIHH", coff)
        meta["machine"] = f"0x{machine:04x}"
        meta["sections_count"] = num_sections
        meta["timestamp_utc"] = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC") if ts else "0"

        opt = f.read(opt_size)
        if len(opt) >= 2:
            opt_magic = struct.unpack_from("<H", opt, 0)[0]
            meta["pe_type"] = "PE32+ (64-bit)" if opt_magic == 0x20B else ("PE32 (32-bit)" if opt_magic == 0x10B else f"0x{opt_magic:x}")
            if len(opt) >= 72:
                dll_chars = struct.unpack_from("<H", opt, 70)[0]
                aslr = bool(dll_chars & DLL_CHAR_DYNAMIC_BASE)
                nx = bool(dll_chars & DLL_CHAR_NX_COMPAT)
                cfg = bool(dll_chars & DLL_CHAR_GUARD_CF)
                meta["mitigations"] = {"ASLR": aslr, "DEP_NX": nx, "CFG": cfg}
                if not aslr:
                    findings.append({"id": "PE-NO-ASLR", "severity": "medium", "title": "PE 未启用 ASLR（DYNAMIC_BASE）", "detail": "建议在链接器中开启 /DYNAMICBASE。"})
                if not nx:
                    findings.append({"id": "PE-NO-NX", "severity": "medium", "title": "PE 未启用 DEP/NX（NX_COMPAT）", "detail": "建议在链接器中开启 /NXCOMPAT。"})

        sections = []
        for _ in range(min(num_sections, 96)):
            sh = f.read(40)
            if len(sh) < 40:
                break
            raw_name, vsize, vaddr, raw_size, raw_ptr, _, _, _, _, chars = struct.unpack("<8sIIIIIIHHI", sh)
            name = raw_name.split(b"\x00", 1)[0].decode("ascii", errors="replace")
            cur = f.tell()
            sec_ent = 0.0
            if raw_size > 0 and raw_size <= 16 * 1024 * 1024:
                f.seek(raw_ptr)
                sec_ent = bytes_entropy(f.read(raw_size))
                f.seek(cur)
            is_rwx = bool((chars & IMAGE_SCN_MEM_WRITE) and (chars & IMAGE_SCN_MEM_EXECUTE))
            sections.append({"name": name, "raw_size": raw_size, "entropy": sec_ent, "rwx": is_rwx})
            if is_rwx:
                findings.append({"id": "PE-RWX-SECTION", "severity": "high", "title": f"PE 节区 {name} 同时具备可写与可执行权限（RWX）", "detail": "违背 W^X 现代安全原则，建议核查构建或加壳状态。"})
            if (chars & IMAGE_SCN_MEM_EXECUTE) and sec_ent > 7.2:
                findings.append({"id": "PE-HIGH-ENTROPY-CODE", "severity": "medium", "title": f"PE 可执行节区 {name} 熵值偏高（{sec_ent}）", "detail": "熵值 > 7.2 常提示经过压缩加壳或加密载荷隐藏。"})
        meta["sections"] = sections
    return meta, findings


def inspect_elf(path: Path) -> tuple[dict[str, Any], list[dict[str, str]]]:
    meta: dict[str, Any] = {}
    findings: list[dict[str, str]] = []
    with path.open("rb") as f:
        ident = f.read(16)
        if len(ident) < 16 or not ident.startswith(b"\x7fELF"):
            return meta, findings
        is_64 = ident[4] == 2
        endian = "<" if ident[5] == 1 else ">"
        meta["arch_bits"] = 64 if is_64 else 32
        meta["endian"] = "little" if endian == "<" else "big"

        if is_64:
            hdr = f.read(48)
            if len(hdr) < 48:
                return meta, findings
            e_type, e_machine, _, _, e_phoff, _, _, _, e_phentsize, e_phnum, _, _, _ = struct.unpack(endian + "HHIQQQIHHHHHH", hdr)
        else:
            hdr = f.read(36)
            if len(hdr) < 36:
                return meta, findings
            e_type, e_machine, _, _, e_phoff, _, _, _, e_phentsize, e_phnum, _, _, _ = struct.unpack(endian + "HHIIIIIHHHHHH", hdr)

        meta["elf_type"] = {1: "REL", 2: "EXEC (No PIE)", 3: "DYN (PIE/Shared)"}.get(e_type, str(e_type))
        meta["machine"] = f"0x{e_machine:04x}"
        if e_type == 2:
            findings.append({"id": "ELF-NO-PIE", "severity": "medium", "title": "ELF 为固定地址可执行文件（未开启 PIE）", "detail": "建议编译时开启 -fPIE -pie 支持地址随机化。"})

        has_relro = False
        has_nx_stack = True
        if e_phoff and e_phnum and e_phentsize:
            f.seek(e_phoff)
            for _ in range(min(e_phnum, 64)):
                ph = f.read(e_phentsize)
                if len(ph) < 8:
                    break
                if is_64 and len(ph) >= 8:
                    p_type, p_flags = struct.unpack_from(endian + "II", ph, 0)
                elif len(ph) >= 28:
                    p_type = struct.unpack_from(endian + "I", ph, 0)[0]
                    p_flags = struct.unpack_from(endian + "I", ph, 24)[0]
                else:
                    continue
                if p_type == PT_LOAD and (p_flags & PF_W) and (p_flags & PF_X):
                    findings.append({"id": "ELF-RWX-SEGMENT", "severity": "high", "title": "ELF 存在同时可写与可执行的 PT_LOAD 段（RWX）", "detail": "违背现代 W^X 防护基线。"})
                if p_type == PT_GNU_STACK and (p_flags & PF_X):
                    has_nx_stack = False
                    findings.append({"id": "ELF-EXEC-STACK", "severity": "high", "title": "ELF 栈段被标记为可执行（GNU_STACK RWE）", "detail": "请移除 -z execstack 等危险链接参数。"})
                if p_type == PT_GNU_RELRO:
                    has_relro = True
        meta["mitigations"] = {"PIE": e_type == 3, "NX_STACK": has_nx_stack, "RELRO": has_relro}
        if not has_relro:
            findings.append({"id": "ELF-NO-RELRO", "severity": "low", "title": "ELF 未检测到 PT_GNU_RELRO 保护段", "detail": "建议编译时添加 -Wl,-z,relro,-z,now。"})
    return meta, findings


def inspect_zip_or_apk(path: Path, forbidden_suffixes: list[str]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    meta: dict[str, Any] = {"entries": 0, "is_apk": False, "is_ipa": False, "abis": []}
    findings: list[dict[str, str]] = []
    try:
        with zipfile.ZipFile(path, "r") as zf:
            infos = zf.infolist()
            meta["entries"] = len(infos)
            names = [i.filename for i in infos[:MAX_ZIP_ENTRIES]]
            name_set = set(names)
            is_apk = "AndroidManifest.xml" in name_set or any(n.endswith(".dex") for n in names)
            is_ipa = any(n.startswith("Payload/") and ".app/" in n for n in names)
            meta["is_apk"] = is_apk
            meta["is_ipa"] = is_ipa
            if is_apk:
                abis = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and len(n.split("/")) >= 3})
                meta["abis"] = abis
            for info in infos[:MAX_ZIP_ENTRIES]:
                fn = info.filename
                if ".." in Path(fn).parts or fn.startswith(("/", "\\")):
                    findings.append({"id": "ZIP-SLIP-ENTRY", "severity": "high", "title": "压缩包包含疑似路径穿越条目（Zip Slip）", "detail": fn})
                low = fn.lower()
                for suf in forbidden_suffixes:
                    if low.endswith(suf.lower()):
                        findings.append({"id": "ZIP-SENSITIVE-FILE", "severity": "high", "title": f"归档/安装包内疑似残留敏感文件（{suf}）", "detail": fn})
                        break
    except zipfile.BadZipFile:
        findings.append({"id": "ZIP-CORRUPT", "severity": "low", "title": "具备 PK 头但无法作为标准 ZIP 解析", "detail": str(path.name)})
    return meta, findings


def scan_text_rules(path: Path, rules: dict[str, Any]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    if path.stat().st_size > MAX_TEXT_SCAN_BYTES:
        return findings
    raw = path.read_bytes()
    text = raw.decode("utf-8", errors="ignore")
    for group in ("secret_patterns", "compliance_patterns"):
        for r in rules.get(group, []):
            m = re.search(r["regex"], text)
            if m:
                sample = mask_secret(m.group(0)) if group == "secret_patterns" else m.group(0)[:80]
                findings.append({
                    "id": r["id"],
                    "severity": r["severity"],
                    "title": r["title"],
                    "detail": f"命中片段(已脱敏): {sample} | 建议: {r.get('recommendation', '')}",
                })
    return findings


def audit_file(path: Path, rules: dict[str, Any]) -> dict[str, Any]:
    with path.open("rb") as f:
        head = f.read(64)
    fmt = sniff_format(head)
    sha256, ent, size = sha256_and_entropy(path)
    findings: list[dict[str, str]] = []
    details: dict[str, Any] = {}

    # Detect suspicious extension disguise
    ext = path.suffix.lower()
    if fmt in ("PE", "ELF", "Mach-O") and ext in (".jpg", ".jpeg", ".png", ".gif", ".pdf", ".txt", ".docx", ".xlsx"):
        findings.append({
            "id": "FMT-DISGUISE",
            "severity": "high",
            "title": f"文件后缀伪装异常：扩展名为 {ext}，但魔数实为 {fmt} 可执行文件",
            "detail": path.name,
        })

    if fmt == "PE":
        details, f2 = inspect_pe(path)
        findings.extend(f2)
    elif fmt == "ELF":
        details, f2 = inspect_elf(path)
        findings.extend(f2)
    elif fmt == "ZIP":
        details, f2 = inspect_zip_or_apk(path, rules.get("forbidden_archive_suffixes", []))
        findings.extend(f2)
    elif fmt == "TEXT":
        findings.extend(scan_text_rules(path, rules))

    if fmt in ("PE", "ELF", "Mach-O") and ent > 7.4:
        findings.append({
            "id": "BIN-HIGH-ENTROPY",
            "severity": "medium",
            "title": f"整体文件熵值偏高（{ent} / 8.0）",
            "detail": "可能经过整体压缩加壳或包含大段高熵加密数据。",
        })

    return {
        "file": str(path),
        "format": fmt,
        "size_bytes": size,
        "sha256": sha256,
        "entropy": ent,
        "details": details,
        "findings": findings,
    }


def render_markdown(results: list[dict[str, Any]]) -> str:
    lines = [
        "# Binary & App Static Security Audit Report",
        "",
        f"- 扫描时间（UTC）：`{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}`",
        f"- 扫描文件总数：**{len(results)}**",
    ]
    sev_counts = Counter(f["severity"] for r in results for f in r["findings"])
    lines.append(
        f"- 风险统计：High `{sev_counts['high']}` · Medium `{sev_counts['medium']}` · Low `{sev_counts['low']}`"
    )
    lines.append("")
    for r in results:
        lines.append(f"## `{Path(r['file']).name}` ({r['format']})")
        lines.append(f"- 路径：`{r['file']}`")
        lines.append(f"- 大小：`{r['size_bytes']}` B | 香农熵：`{r['entropy']}` | SHA256：`{r['sha256']}`")
        if r["details"]:
            lines.append(f"- 结构摘要：`{json.dumps(r['details'], ensure_ascii=False)}`")
        if r["findings"]:
            lines.append("- **检出项**：")
            for f in r["findings"]:
                lines.append(f"  - `[{f['severity'].upper()}]` **{f['id']}** {f['title']} — {f['detail']}")
        else:
            lines.append("- **检出项**：未发现规则命中的静态高风险异常。")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Zero-dependency static security & compliance auditor (PE/ELF/Mach-O/APK/Text).")
    ap.add_argument("target", help="Target local file or directory you own / are authorized to audit.")
    ap.add_argument("--rules", default=str(Path(__file__).resolve().parent / "sample_rules.json"), help="Path to JSON rules file.")
    ap.add_argument("--format", choices=["md", "json"], default="md", help="Output report format.")
    ap.add_argument("--out", default="", help="Optional output file path.")
    ap.add_argument("--fail-on", choices=["none", "low", "medium", "high"], default="none", help="Return exit code 2 if findings reach threshold.")
    args = ap.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: target not found: {target}", file=sys.stderr)
        return 1

    rules_path = Path(args.rules).resolve()
    rules = json.loads(rules_path.read_text(encoding="utf-8")) if rules_path.exists() else {}

    files = [target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file())
    results = [audit_file(p, rules) for p in files]

    output = json.dumps({"results": results}, ensure_ascii=False, indent=2) if args.format == "json" else render_markdown(results)
    if args.out:
        out_path = Path(args.out).resolve()
        out_path.write_text(output, encoding="utf-8")
        print(f"[OK] Audit report written to {out_path} ({len(results)} files scanned)")
    else:
        print(output)

    if args.fail_on != "none":
        threshold = SEVERITY_RANK[args.fail_on]
        if any(SEVERITY_RANK.get(f["severity"], 0) >= threshold for r in results for f in r["findings"]):
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
