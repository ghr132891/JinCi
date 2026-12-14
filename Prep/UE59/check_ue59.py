#!/usr/bin/env python3
"""JinCi | Check downloaded files, or verify one local UE editor. Never edits a project."""
import argparse
import http.client
import json
import os
from pathlib import Path
import re
import sys

ENGINE = Path("/Users/Shared/Epic Games/UE_5.9/Engine")
PROTOCOL = "2025-06-18"
META = "com.epicgames.unrealengine/instance"
REQUIRED = {"list_toolsets", "describe_toolsets", "describe_tools", "call_tool"}


def check_files(engine):
    print("UE 5.9 文件检查", engine)
    missing = []
    def report(label, ok):
        print("  [OK]" if ok else "  [待核对]", label)
        if not ok:
            missing.append(label)
    try:
        v = json.loads((engine / "Build/Build.version").read_text(encoding="utf-8-sig"))
        report("版本 {}.{}.{} CL {}".format(v["MajorVersion"], v["MinorVersion"],
               v["PatchVersion"], v["Changelist"]), (v["MajorVersion"], v["MinorVersion"]) == (5, 9))
    except (OSError, ValueError, KeyError, TypeError):
        report("Build.version 暂不可读", False)
    for rel in ["Build/BatchFiles/Mac/Build.sh", "Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.dll",
                "Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor"]:
        file = engine / rel
        ok = file.is_file() and file.stat().st_size > 0
        if rel.endswith("UnrealEditor"):
            ok = ok and os.access(file, os.X_OK)
        report(rel, ok)
    plugins = {"ModelContextProtocol", "AllToolsets", "EditorToolset", "PythonScriptPlugin", "EnhancedInput"}
    found = set()
    for _, dirs, files in os.walk(engine / "Plugins"):
        dirs[:] = [d for d in dirs if d not in {"Content", "Source", "Binaries", "Intermediate", "Resources"}]
        found.update(f[:-8] for f in files if f.endswith(".uplugin"))
        if plugins <= found:
            break
    for name in sorted(plugins):
        report(name + ".uplugin", name in found)
    print("只检查目标文件，不判断 Launcher 是否完成校验、插件是否加载或 C++ 能否编译。")
    return 2 if missing else 0


def rpc(port, method, params, request_id, session=None):
    # Direct loopback, no redirects and no environment proxy.
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
    headers = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json",
               "Origin": "http://127.0.0.1"}
    if method != "initialize":
        headers["MCP-Protocol-Version"] = PROTOCOL
    if session:
        headers["Mcp-Session-Id"] = session
    body = {"jsonrpc": "2.0", "method": method, "params": params}
    if request_id is not None:
        body["id"] = request_id
    try:
        connection.request("POST", "/mcp", json.dumps(body), headers)
        res = connection.getresponse()
        if not 200 <= res.status < 300:
            raise ValueError("HTTP {}".format(res.status))
        sid = res.getheader("Mcp-Session-Id") or session
        if request_id is None:
            return {}, sid
        # Epic returns single JSON replies for initialize and tools/list.
        raw = res.read(8 * 1024 * 1024 + 1)
        if len(raw) > 8 * 1024 * 1024:
            raise ValueError("响应过大")
        obj = json.loads(raw)
        if obj.get("id") != request_id or obj.get("jsonrpc") != "2.0" or "error" in obj:
            raise ValueError("MCP 返回错误或响应标识不符")
        return obj["result"], sid
    finally:
        connection.close()


def check_editor(project, port, level=None):
    project = project.resolve(strict=True)
    if project.name != "JinCi.uproject" or not project.is_file():
        raise ValueError("请指定预期的 JinCi.uproject 文件")
    if not (1 <= port <= 65535):
        raise ValueError("端口不合法")
    response, sid = rpc(port, "initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                         "clientInfo": {"name": "jinci-readonly", "version": "1.0"}}, 1)
    if response.get("protocolVersion") != PROTOCOL or response["serverInfo"]["name"] != "unreal-mcp":
        raise ValueError("服务或协商协议不匹配，停止")
    info = response["_meta"][META]
    version = str(info["engineVersion"])
    if not re.match(r"^5[.]9(?:[.]|$|-)", version):
        raise ValueError("响应引擎不是 5.9")
    actual = Path(info["projectFile"])
    if not actual.is_absolute() or actual.resolve() != project or info["projectName"] != "JinCi":
        raise ValueError("工程身份不符，未继续请求工具")
    print("身份匹配", project, version, "PID", info.get("processId", "?"))
    _, sid = rpc(port, "notifications/initialized", {}, None, sid)
    result, sid = rpc(port, "tools/list", {}, 2, sid)
    names = {t["name"] for t in result["tools"]}
    if not REQUIRED <= names:
        raise ValueError("未看到完整四项发现工具，请核对 Tool Search 模式与工具清单")
    if level:
        tool = {"name": "call_tool", "arguments": {
            "toolset_name": "EditorToolset.LevelToolset",
            "tool_name": "GetCurrentLevel", "arguments": {}}}
        result, _ = rpc(port, "tools/call", tool, 3, sid)
        if result.get("isError"):
            raise ValueError("无法回读当前地图")
        loaded = result["structuredContent"]["returnValue"]
        if loaded != level:
            raise ValueError("当前地图为 {}，预期 {}".format(loaded, level))
        print("地图匹配", loaded)
    else:
        print("发现工具齐全。未执行工具、未读取地图、未修改工程。")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, default=ENGINE, help="UE 安装目录中的 Engine 文件夹")
    parser.add_argument("--project", type=Path, help="指定 JinCi.uproject 时只检查已启动的本机编辑器")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--level", help="额外只读回查当前关卡的完整包名")
    args = parser.parse_args()
    if args.level and not args.project:
        parser.error("--level 需要 --project")
    try:
        return check_editor(args.project, args.port, args.level) if args.project else check_files(args.engine)
    except (OSError, http.client.HTTPException, ValueError, KeyError, TypeError, AttributeError) as exc:
        print("检查未通过", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
