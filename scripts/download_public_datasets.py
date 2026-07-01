#!/usr/bin/env python3
# 逐行说明：执行当前语句，推进已经校验过的处理流程。
"""Download public PE datasets referenced by the project proposal.

Datasets:
- CAD-PE via the Hugging Face CADS mirror, prefix 0012_cad_pe
- READ PE CT via Figshare collection 6033134
- FUMPE via Figshare collection 4107803
"""

# 逐行说明：启用延迟注解解析，让类型提示在运行时保持轻量。
from __future__ import annotations

# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import argparse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from concurrent.futures import ThreadPoolExecutor, as_completed
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import json
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import os
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import re
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import subprocess
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import sys
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import time
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import urllib.parse
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
import urllib.request
# 逐行说明：导入当前模块需要的依赖，用于影像读写、处理、报告或命令行控制。
from pathlib import Path


# 逐行说明：计算并保存 ROOT，作为后续步骤使用的中间状态。
ROOT = Path(__file__).resolve().parents[1]
# 逐行说明：计算并保存 DEFAULT_OUT，作为后续步骤使用的中间状态。
DEFAULT_OUT = ROOT / "data" / "raw"
# 逐行说明：计算并保存 ARTICLE_WORKERS，作为后续步骤使用的中间状态。
ARTICLE_WORKERS = 8


# 逐行说明：定义 fetch_json，封装一个可复用的流水线处理步骤。
def fetch_json(url: str, timeout: int = 90):
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for attempt in range(1, 6):
        # 逐行说明：进入受保护代码块，便于清晰报告依赖或数据异常。
        try:
            # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
            with urllib.request.urlopen(url, timeout=timeout) as response:
                # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
                return json.loads(response.read().decode("utf-8"))
        # 逐行说明：处理匹配到的异常分支，并给出可控的错误响应。
        except Exception:
            # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
            if attempt == 5:
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                raise
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            time.sleep(2 * attempt)


# 逐行说明：定义 safe_name，封装一个可复用的流水线处理步骤。
def safe_name(value: str) -> str:
    # 逐行说明：计算并保存 value，作为后续步骤使用的中间状态。
    value = re.sub(r"[\\/:*?\"<>|]+", "_", value.strip())
    # 逐行说明：计算并保存 value，作为后续步骤使用的中间状态。
    value = re.sub(r"\s+", " ", value)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return value[:180] or "unnamed"


# 逐行说明：定义 hf_resolve_url，封装一个可复用的流水线处理步骤。
def hf_resolve_url(path: str) -> str:
    # 逐行说明：计算并保存 quoted，作为后续步骤使用的中间状态。
    quoted = "/".join(urllib.parse.quote(part) for part in path.split("/"))
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return f"https://huggingface.co/datasets/huggingface/CADS-dataset/resolve/main/{quoted}?download=true"


# 逐行说明：定义 cad_pe_entries，封装一个可复用的流水线处理步骤。
def cad_pe_entries(out_dir: Path):
    # 逐行说明：计算并保存 api，作为后续步骤使用的中间状态。
    api = "https://huggingface.co/api/datasets/huggingface/CADS-dataset/tree/main/0012_cad_pe?recursive=true"
    # 逐行说明：计算并保存 items，作为后续步骤使用的中间状态。
    items = fetch_json(api)
    # 逐行说明：计算并保存 entries，作为后续步骤使用的中间状态。
    entries = []
    # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
    for item in items:
        # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
        if item.get("type") != "file":
            # 逐行说明：跳过当前条目，继续处理后续数据。
            continue
        # 逐行说明：计算并保存 rel，作为后续步骤使用的中间状态。
        rel = Path("CAD_PE_CADS") / item["path"]
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        entries.append(
            # 逐行说明：开始构造多行结构，使配置或参数更清晰。
            {
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "dataset": "CAD-PE",
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "source": "Hugging Face CADS mirror",
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "url": hf_resolve_url(item["path"]),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "path": str(out_dir / rel),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "size": int(item.get("size") or 0),
                # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                "doi": None,
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            }
        # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
        )
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return entries


# 逐行说明：定义 read_entries，封装一个可复用的流水线处理步骤。
def read_entries(out_dir: Path):
    # 逐行说明：计算并保存 collection_url，作为后续步骤使用的中间状态。
    collection_url = "https://api.figshare.com/v2/collections/6033134/articles?page_size=100"
    # 逐行说明：计算并保存 articles，作为后续步骤使用的中间状态。
    articles = fetch_json(collection_url)
    # 逐行说明：计算并保存 entries，作为后续步骤使用的中间状态。
    entries = []
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with ThreadPoolExecutor(max_workers=ARTICLE_WORKERS) as pool:
        # 逐行说明：计算并保存 futures，作为后续步骤使用的中间状态。
        futures = {pool.submit(fetch_json, article["url_public_api"]): article for article in articles}
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for future in as_completed(futures):
            # 逐行说明：计算并保存 article，作为后续步骤使用的中间状态。
            article = futures[future]
            # 逐行说明：计算并保存 detail，作为后续步骤使用的中间状态。
            detail = future.result()
            # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
            for file_info in detail.get("files", []):
                # 逐行说明：计算并保存 rel，作为后续步骤使用的中间状态。
                rel = Path("READ_PE_CT") / safe_name(file_info["name"])
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entries.append(
                    # 逐行说明：开始构造多行结构，使配置或参数更清晰。
                    {
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "dataset": "READ",
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "source": article.get("url_public_html"),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "url": file_info["download_url"],
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "path": str(out_dir / rel),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "size": int(file_info.get("size") or 0),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "doi": article.get("doi"),
                    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
                    }
                # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
                )
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sorted(entries, key=lambda item: item["path"])


# 逐行说明：定义 fumpe_entries，封装一个可复用的流水线处理步骤。
def fumpe_entries(out_dir: Path):
    # 逐行说明：计算并保存 collection_url，作为后续步骤使用的中间状态。
    collection_url = "https://api.figshare.com/v2/collections/4107803/articles?page_size=100"
    # 逐行说明：计算并保存 articles，作为后续步骤使用的中间状态。
    articles = fetch_json(collection_url)
    # 逐行说明：计算并保存 entries，作为后续步骤使用的中间状态。
    entries = []
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with ThreadPoolExecutor(max_workers=ARTICLE_WORKERS) as pool:
        # 逐行说明：计算并保存 futures，作为后续步骤使用的中间状态。
        futures = {pool.submit(fetch_json, article["url_public_api"]): article for article in articles}
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for future in as_completed(futures):
            # 逐行说明：计算并保存 article，作为后续步骤使用的中间状态。
            article = futures[future]
            # 逐行说明：计算并保存 detail，作为后续步骤使用的中间状态。
            detail = future.result()
            # 逐行说明：计算并保存 article_dir，作为后续步骤使用的中间状态。
            article_dir = safe_name(article["title"])
            # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
            for file_info in detail.get("files", []):
                # 逐行说明：计算并保存 rel，作为后续步骤使用的中间状态。
                rel = Path("FUMPE") / article_dir / safe_name(file_info["name"])
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entries.append(
                    # 逐行说明：开始构造多行结构，使配置或参数更清晰。
                    {
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "dataset": "FUMPE",
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "source": article.get("url_public_html"),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "url": file_info["download_url"],
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "path": str(out_dir / rel),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "size": int(file_info.get("size") or 0),
                        # 逐行说明：写入稳定的结构化输出字段，供下游模块读取。
                        "doi": article.get("doi"),
                    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
                    }
                # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
                )
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return sorted(entries, key=lambda item: item["path"])


# 逐行说明：定义 write_manifest，封装一个可复用的流水线处理步骤。
def write_manifest(entries, out_dir: Path):
    # 逐行说明：计算并保存 manifest_dir，作为后续步骤使用的中间状态。
    manifest_dir = out_dir.parent / "manifests"
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    manifest_dir.mkdir(parents=True, exist_ok=True)
    # 逐行说明：计算并保存 manifest_jsonl，作为后续步骤使用的中间状态。
    manifest_jsonl = manifest_dir / "public_pe_datasets_manifest.jsonl"
    # 逐行说明：计算并保存 manifest_csv，作为后续步骤使用的中间状态。
    manifest_csv = manifest_dir / "public_pe_datasets_manifest.csv"
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with manifest_jsonl.open("w", encoding="utf-8") as handle:
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for entry in entries:
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            handle.write(json.dumps(entry, ensure_ascii=False) + "\n")
    # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
    with manifest_csv.open("w", encoding="utf-8", newline="") as handle:
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        handle.write("dataset,doi,size,path,url,source\n")
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for entry in entries:
            # 逐行说明：计算并保存 row，作为后续步骤使用的中间状态。
            row = [
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entry.get("dataset") or "",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entry.get("doi") or "",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                str(entry.get("size") or 0),
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entry.get("path") or "",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entry.get("url") or "",
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                entry.get("source") or "",
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            ]
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            handle.write(",".join('"' + value.replace('"', '""') + '"' for value in row) + "\n")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return manifest_jsonl, manifest_csv


# 逐行说明：定义 file_is_complete，封装一个可复用的流水线处理步骤。
def file_is_complete(path: Path, expected_size: int) -> bool:
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return path.exists() and expected_size > 0 and path.stat().st_size == expected_size


# 逐行说明：定义 download，封装一个可复用的流水线处理步骤。
def download(entry) -> str:
    # 逐行说明：计算并保存 path，作为后续步骤使用的中间状态。
    path = Path(entry["path"])
    # 逐行说明：计算并保存 expected_size，作为后续步骤使用的中间状态。
    expected_size = int(entry.get("size") or 0)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if file_is_complete(path, expected_size):
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return "skip"
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    path.parent.mkdir(parents=True, exist_ok=True)

    # 逐行说明：计算并保存 cmd，作为后续步骤使用的中间状态。
    cmd = [
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "curl.exe" if os.name == "nt" else "curl",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "-L",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "--fail",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "--retry",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "8",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "--retry-delay",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "5",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "-C",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "-",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "-o",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        str(path),
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        entry["url"],
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    ]
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    subprocess.run(cmd, check=True)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if expected_size and path.stat().st_size != expected_size:
        # 逐行说明：抛出明确异常，让无效输入能够被及时发现并追踪。
        raise RuntimeError(f"size mismatch for {path}: got {path.stat().st_size}, expected {expected_size}")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return "downloaded"


# 逐行说明：定义 download_one，封装一个可复用的流水线处理步骤。
def download_one(index: int, total: int, entry) -> tuple[str, str]:
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"[{index}/{total}] {entry['dataset']} -> {entry['path']}", flush=True)
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return entry["path"], download(entry)


# 逐行说明：定义 main，封装一个可复用的流水线处理步骤。
def main() -> int:
    # 逐行说明：创建命令行解析器，并向操作者说明脚本用途。
    parser = argparse.ArgumentParser()
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--datasets", nargs="+", default=["cad_pe", "read", "fumpe"], choices=["cad_pe", "read", "fumpe"])
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument("--manifest-only", action="store_true")
    # 逐行说明：注册命令行参数，使运行路径和阈值配置可追溯。
    parser.add_argument(
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        "--workers",
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        type=int,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        default=1,
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        help="parallel download threads (use 4-8 for CAD-PE many small files; keep 1 for large Figshare zips)",
    # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
    )
    # 逐行说明：解析操作者输入的命令行参数，形成结构化参数对象。
    args = parser.parse_args()

    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    args.out.mkdir(parents=True, exist_ok=True)
    # 逐行说明：计算并保存 entries，作为后续步骤使用的中间状态。
    entries = []
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if "cad_pe" in args.datasets:
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        entries.extend(cad_pe_entries(args.out))
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if "read" in args.datasets:
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        entries.extend(read_entries(args.out))
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if "fumpe" in args.datasets:
        # 逐行说明：执行当前语句，推进已经校验过的处理流程。
        entries.extend(fumpe_entries(args.out))

    # 逐行说明：计算并保存 manifest_jsonl, manifest_csv，作为后续步骤使用的中间状态。
    manifest_jsonl, manifest_csv = write_manifest(entries, args.out)
    # 逐行说明：计算并保存 total_size，作为后续步骤使用的中间状态。
    total_size = sum(int(entry.get("size") or 0) for entry in entries)
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Manifest entries: {len(entries)}")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Total expected bytes: {total_size}")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"JSONL: {manifest_jsonl}")
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"CSV: {manifest_csv}")
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if args.manifest_only:
        # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
        return 0

    # 逐行说明：计算并保存 counts，作为后续步骤使用的中间状态。
    counts = {"skip": 0, "downloaded": 0}
    # 逐行说明：计算并保存 total，作为后续步骤使用的中间状态。
    total = len(entries)
    # 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
    if args.workers <= 1:
        # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
        for index, entry in enumerate(entries, 1):
            # 逐行说明：计算并保存 _, status，作为后续步骤使用的中间状态。
            _, status = download_one(index, total, entry)
            # 逐行说明：执行当前语句，推进已经校验过的处理流程。
            counts[status] += 1
    # 逐行说明：处理所有前置条件都未命中时的默认路径。
    else:
        # 逐行说明：使用上下文管理器打开资源，确保代码块结束后自动清理。
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            # 逐行说明：计算并保存 futures，作为后续步骤使用的中间状态。
            futures = [
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                pool.submit(download_one, index, total, entry)
                # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
                for index, entry in enumerate(entries, 1)
            # 逐行说明：结束当前多行结构或函数调用，保持表达式完整。
            ]
            # 逐行说明：遍历每个元素，并对其应用一致且可复现的处理规则。
            for future in as_completed(futures):
                # 逐行说明：计算并保存 _, status，作为后续步骤使用的中间状态。
                _, status = future.result()
                # 逐行说明：执行当前语句，推进已经校验过的处理流程。
                counts[status] += 1
    # 逐行说明：输出运行状态信息，便于日志记录和批处理监控。
    print(f"Done: {counts}")
    # 逐行说明：将当前计算结果返回给调用方，供下一阶段流程使用。
    return 0


# 逐行说明：根据当前状态进入条件分支，防止无效流程继续执行。
if __name__ == "__main__":
    # 逐行说明：执行当前语句，推进已经校验过的处理流程。
    sys.exit(main())
