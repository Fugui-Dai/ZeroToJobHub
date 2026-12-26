import json
import os
import re
import shutil
import subprocess
import tempfile

ARTIFACT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(ARTIFACT_DIR, "android_framework_complete_course.md")


def load_all_lc_code():
    merged = {}
    for idx in (1, 2, 3):
        p = os.path.join(SCRATCH_DIR, f"lc_code_{idx}.json")
        with open(p, "r", encoding="utf-8") as f:
            part = json.load(f)
        overlap = set(merged) & set(part)
        assert not overlap, f"Overlap in lc_code_{idx}.json: {overlap}"
        merged.update(part)
    return merged


def main():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md = f.read()

    lc_md_start = md.index("## 附录二：")
    lc_md_end = md.index("## 附录三：")
    lc_md = md[lc_md_start:lc_md_end]
    expected_ids = [
        int(m)
        for m in re.findall(r"^\|\s*(\d+)\s*\|[^|]+\|\s*(?:Easy|Medium|Hard)\s*\|", lc_md, flags=re.M)
    ]
    code_map = load_all_lc_code()
    got_ids = sorted(int(k) for k in code_map.keys())
    exp_set = set(expected_ids)
    got_set = set(got_ids)

    missing = sorted(exp_set - got_set)
    extra = sorted(got_set - exp_set)
    print(f"Expected IDs: {len(expected_ids)} (unique {len(exp_set)}), Code IDs: {len(code_map)}")
    print(f"Missing: {missing}")
    print(f"Extra: {extra}")
    assert not missing and not extra, f"ID mismatch! missing={missing}, extra={extra}"

    # Compile-check all 150 Java snippets using javac!
    tmp_root = tempfile.mkdtemp(prefix="lc_javac_")
    failed = []
    try:
        # Compile shared stub classes once
        stubs = {
            "ListNode.java": """public class ListNode {
    public int val; public ListNode next;
    public ListNode() {}
    public ListNode(int val) { this.val = val; }
    public ListNode(int val, ListNode next) { this.val = val; this.next = next; }
}""",
            "TreeNode.java": """public class TreeNode {
    public int val; public TreeNode left; public TreeNode right;
    public TreeNode() {}
    public TreeNode(int val) { this.val = val; }
    public TreeNode(int val, TreeNode left, TreeNode right) { this.val = val; this.left = left; this.right = right; }
}""",
            "Node.java": """public class Node {
    public int val; public Node next; public Node random;
    public Node(int val) { this.val = val; }
}""",
            "VersionControl.java": """public class VersionControl {
    public boolean isBadVersion(int version) { return false; }
}""",
        }
        stub_dir = os.path.join(tmp_root, "stubs")
        os.makedirs(stub_dir)
        for fname, src in stubs.items():
            with open(os.path.join(stub_dir, fname), "w", encoding="utf-8") as f:
                f.write(src)
        stub_files = [os.path.join(stub_dir, f) for f in stubs]
        r0 = subprocess.run(["javac", "-d", stub_dir] + stub_files, capture_output=True, text=True)
        assert r0.returncode == 0, f"Stub compile failed: {r0.stderr}"

        # Batch compile in separate subdirs per problem to avoid Solution class collision
        out_dir = os.path.join(tmp_root, "out")
        os.makedirs(out_dir)
        for pid in expected_ids:
            src = code_map[str(pid)]
            pdir = os.path.join(tmp_root, f"p{pid}")
            os.makedirs(pdir)
            # Determine public class name if any, otherwise Solution.java
            wrapped = "import java.util.*;\n" + src + "\n"
            # Rename public class to match filename or strip public on top-level class
            wrapped = re.sub(r"^public\s+class\s+", "class ", wrapped, flags=re.M)
            fpath = os.path.join(pdir, "Main.java")
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(wrapped)
            res = subprocess.run(
                ["javac", "-cp", stub_dir, "-d", out_dir, fpath],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                failed.append((pid, res.stderr.strip()))
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    print(f"javac compiled {len(expected_ids) - len(failed)} / {len(expected_ids)} cleanly")
    if failed:
        for pid, err in failed:
            print(f"FAIL #{pid}:\n{err}\n")
        raise SystemExit(1)

    # Save merged file for build_html
    merged_path = os.path.join(SCRATCH_DIR, "lc_code_all.json")
    with open(merged_path, "w", encoding="utf-8") as f:
        json.dump({str(k): code_map[str(k)] for k in expected_ids}, f, ensure_ascii=False, indent=2)
    print(f"Saved merged JSON: {merged_path} ({os.path.getsize(merged_path):,} bytes)")


if __name__ == "__main__":
    main()
