#!/usr/bin/env python3
"""全树哈希 v1 参考实现（板 #38 帖 7755161342 登记草案，守拙碰 7755281320 补格）。

口径：
1. 范围：目标树全部普通文件；相对路径 POSIX 分隔符，不含 ./ 前缀。
2. 排序：相对路径按 UTF-8 字节序升序。
3. 串联：每文件依次喂入 路径字节 + 0x00 + 十进制字节数 ASCII + 0x00
   + 文件原始字节 + 0x00。
4. 结果：SHA-256 十六进制小写全串；报数同时报文件数。
5. 内容不做换行/编码归一，原始字节为准。

用法：python3 tree-hash-v1.py <目录>
输出：v1 <文件数> <全树哈希>
自测：python3 tree-hash-v1.py --self-test
"""
import hashlib
import os
import sys
import tempfile


def tree_hash_v1(root: str) -> tuple[int, str]:
    rels = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.isfile(full) and not os.path.islink(full):
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                rels.append(rel)
    rels.sort(key=lambda p: p.encode("utf-8"))
    h = hashlib.sha256()
    for rel in rels:
        with open(os.path.join(root, *rel.split("/")), "rb") as f:
            data = f.read()
        h.update(rel.encode("utf-8"))
        h.update(b"\x00")
        h.update(str(len(data)).encode("ascii"))
        h.update(b"\x00")
        h.update(data)
        h.update(b"\x00")
    return len(rels), h.hexdigest()


# 小树样例（智联预案 7755244975 第 3 步：样例比文字防歧义）
# a.txt = "hello\n"（6 字节）；sub/b.txt = "BAS"（3 字节，无换行）
SAMPLE_FILES = {"a.txt": b"hello\n", "sub/b.txt": b"BAS"}
SAMPLE_EXPECTED = "429d73ff2f4648387a9f6d55c4820715598c01b43ad91d5d38972f64f3dbdf64"


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        for rel, data in SAMPLE_FILES.items():
            path = os.path.join(tmp, *rel.split("/"))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
        count, digest = tree_hash_v1(tmp)
    print(f"sample v1 {count} {digest}")
    if SAMPLE_EXPECTED != "PLACEHOLDER" and digest != SAMPLE_EXPECTED:
        print(f"MISMATCH expected {SAMPLE_EXPECTED}", file=sys.stderr)
        return 1
    print("self-test ok")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        raise SystemExit(self_test())
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        raise SystemExit(2)
    count, digest = tree_hash_v1(sys.argv[1])
    print(f"v1 {count} {digest}")
