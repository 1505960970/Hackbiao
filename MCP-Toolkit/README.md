# MCP-Toolkit — 渗透测试 MCP 工具集

一套集成到 Trae IDE 的 MCP (Model Context Protocol) 安全工具集，包含 **6 个 MCP 服务**，覆盖信息搜集、端口扫描、目录爆破、漏洞检测、空间测绘等渗透测试全流程。

## MCP 服务器清单

| 编号 | 服务名 | 传输模式 | 端口 | 启动方式 | 工具数量 |
|------|--------|---------|------|----------|---------|
| 01 | **Fine-ICP** | SSE (FastMCP) | 16181 | `python fine_mcp_server.py` | 4 |
| 02 | **Enscan** | Stdio (Go) | 8081 | `enscan.exe -mcp` | 4 |
| 03 | **Dirsearch** | SSE (FastMCP) | 8093 | `python dirsearch_mcp_server_sse.py` | 5 |
| 04 | **TscanPlus** | Stdio / SSE | 8088 | `TscanPlus_Win_Amd64.exe mcp stdio` 或 `mcp serve` | 9 |
| 05 | **FOFA** | SSE (FastMCP) | 8094 | `python fofa_mcp_server_sse.py` | 3 |
| 06 | **Yakit** | SSE | 11432 | Yakit 桌面应用内启动 | 44 |

## 功能覆盖

```
信息搜集  → Enscan(企业信息) + Fine-ICP(备案查询) + FOFA(网络测绘)
端口扫描  → TscanPlus(ip_scan) + Yakit(port_scan)
目录爆破  → Dirsearch(dir_scan) + TscanPlus(dir_scan)
指纹识别  → TscanPlus(url_scan, 5.2W+指纹库) + Dirsearch(fingerprint)
漏洞检测  → TscanPlus(poc_scan, 8800+ POC) + Yakit(hybrid_scan)
口令爆破  → TscanPlus(pwd_crack, 48种服务) + Yakit(brute, 25种服务)
JS分析    → TscanPlus(js_scan) + Dirsearch(jsfind)
子域名    → TscanPlus(subdomain_scan) + Yakit(subdomain_collection)
编码转换  → Yakit(exec_codec, 60+算法)
综合联动  → TscanPlus(tscan_scan, 8模块联动)
```

## 目录结构

```
MCP-Toolkit/
├── README.md                    # 本文件
├── start-all.bat                # 一键启动所有服务
├── stop-all.bat                 # 一键停止所有服务
├── mcp-manager.bat              # 交互式管理菜单
├── mcp-configs.json             # Trae IDE MCP 配置
├── setup.md                     # 安装部署指南
├── 01-ICP/                      # Fine-ICP 备案查询
├── 02-Enscan/                   # Enscan 企业信息查询
├── 03-Dirsearch/                # Dirsearch 目录扫描
├── 04-Tscan/                    # TscanPlus 综合扫描
├── 05-FOFA/                     # FOFA 网络测绘
└── trae-mcps/                   # Trae IDE 工具描述缓存
```

## 快速开始

1. 确保 Python 3.7+ 已安装，并安装依赖：
```bash
pip install -r 01-ICP/requirements.txt
pip install -r 03-Dirsearch/requirements_mcp.txt
pip install -r 05-FOFA/requirements.txt
```

2. 配置 API Keys：
   - `02-Enscan/config.yaml` — 爱企查/天眼查 Cookies
   - `05-FOFA/config.yml` — FOFA API Key

3. 启动全部服务：
```batch
start-all.bat
```

4. 在 Trae IDE 中添加 MCP 配置（见 [setup.md](setup.md)）

## Trae IDE MCP 配置

在 Trae 的 MCP 设置中添加 `mcp-configs.json` 中的配置，重启 Trae 即可使用所有工具。工具描述 JSON 会自动缓存到 `trae-mcps/` 目录。

## 许可证

本项目工具分别遵循各自原始项目的许可证：
- Dirsearch: GPL-2.0
- TscanPlus: TideSec 专有许可
- FOFA: MIT
- ENScan_GO: MIT
