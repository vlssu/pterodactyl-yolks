#!/usr/bin/env python3
"""对比中转仓库（ghcr）与阿里云仓库，列出还需要搬运到阿里云的标签。

用法：
    scan_pending.py <targets.json> [--github-output]

- targets.json 由 gen_matrix.py 生成（含 tags 字段，可能多行）。
- 中转标签由阿里云标签映射得到：去掉主机名后保留 pterodactyl-images/<ns>:<tag>，
  前缀换成 ghcr.io/<owner>。
- 通过比较 manifest 摘要判断是否已同步；只输出需要搬运的标签，天然幂等，
  因此任何一次运行被取消或重复运行都不会丢活。
"""
import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ACR_NAMESPACE = "/pterodactyl-images/"


def env(name):
    value = os.environ.get(name, "")
    if not value:
        sys.exit(f"missing env: {name}")
    return value


GHCR_OWNER = env("GHCR_OWNER").lower()
GHCR_CREDS = f"{env('GHCR_USER')}:{env('GHCR_TOKEN')}"
ACR_CREDS = f"{env('ACR_USER')}:{env('ACR_TOKEN')}"


def staging_ref(acr_tag):
    _, _, rest = acr_tag.partition(ACR_NAMESPACE)
    return f"ghcr.io/{GHCR_OWNER}/{rest}"


def manifest_digest(ref, creds):
    try:
        raw = subprocess.run(
            ["skopeo", "inspect", "--raw", "--creds", creds, f"docker://{ref}"],
            capture_output=True,
            check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    return hashlib.sha256(raw).hexdigest()


def check(acr_tag):
    src = staging_ref(acr_tag)
    src_digest = manifest_digest(src, GHCR_CREDS)
    if src_digest is None:
        return None  # 中转仓库还没有这个标签
    if manifest_digest(acr_tag, ACR_CREDS) == src_digest:
        return None  # 已同步
    return {"name": acr_tag.rsplit(":", 1)[0].rstrip("/").rsplit("/", 1)[-1], "src": src, "dst": acr_tag}


def write_github_output(payload):
    marker = "GH_MATRIX_EOF"
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
        fh.write(f"pending<<{marker}\n{payload}\n{marker}\n")


def main():
    targets = json.load(open(sys.argv[1], encoding="utf-8"))["include"]
    acr_tags = []
    for target in targets:
        for tag in target["tags"].splitlines():
            tag = tag.strip()
            if tag:
                acr_tags.append((target["name"], tag))

    pending = []
    with ThreadPoolExecutor(max_workers=16) as pool:
        for item in pool.map(lambda pair: check(pair[1]), acr_tags):
            if item:
                pending.append(item)

    payload = json.dumps({"include": pending or [{"name": "nothing", "src": "", "dst": ""}]})
    if "--github-output" in sys.argv:
        write_github_output(payload)
        print(f"pending: {len(pending)}")
    else:
        print(payload)


if __name__ == "__main__":
    main()
