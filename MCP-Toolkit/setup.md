# MCP-Toolkit 安装部署指南

## 一、环境要求

| 组件 | 版本要求 | 说明 |
|------|---------|------|
| Python | >= 3.7 | Dirsearch/FOFA/ICP 的 MCP 服务依赖 |
| Go | >= 1.18 | 仅在需要重新编译 Enscan 时需要 |
| WebView2 | 最新版 | TscanPlus GUI 依赖（Win11 自带） |
| Trae IDE | 最新版 | 目标 IDE |
| 系统 | Windows 10+ | TscanPlus/Yakit 仅支持 Windows |

## 二、安装步骤

### 1. 克隆仓库
```bash
git clone <your-repo-url> MCP-Toolkit
cd MCP-Toolkit
```

### 2. 安装 Python 依赖
```bash
pip install -r 01-ICP/requirements.txt
pip install -r 03-Dirsearch/requirements_mcp.txt
pip install -r 05-FOFA/requirements.txt
```

### 3. 配置 API Keys

#### Fine-ICP（01-ICP）
无需额外配置，内置 icpApi.exe 本地查询服务。

#### Enscan（02-Enscan）
编辑 `02-Enscan/config.yaml`，填入爱企查和天眼查的 Cookie：
```yaml
cookies:
  aiqicha: "你的爱企查Cookie"
  tianyancha: "你的天眼查Cookie"
  tycid: "天眼查用户ID"
  auth_token: "天眼查JWT Token"
```

#### FOFA（05-FOFA）
编辑 `05-FOFA/config.yml`，填入 FOFA API Key：
```yaml
email: "你的邮箱"
api_key: "你的FOFA API Key"
```

#### TscanPlus（04-Tscan）
无需额外配置，指纹库和 POC 内嵌在二进制中。

#### Yakit（需单独安装）
从 [Yakit 官网](https://www.yaklang.com/) 下载安装 Yakit 桌面应用，在 Yakit 中启用 MCP 服务器（端口 11432）。

### 4. 修改 VBS 启动脚本中的路径

以下 VBS 脚本中硬编码了用户路径，部署到新 PC 时需要修改：
- `02-Enscan/start-enscan.vbs`
- `03-Dirsearch/start-dirsearch.vbs`
- `03-Dirsearch/start-dirsearch-sse.vbs`
- `05-FOFA/start-fofa.vbs`

将 `C:\Users\Hackbiao\.trae-cn\mcp-tools\` 替换为你的实际路径。

## 三、MCP 服务启动方式速查

### 自动启动（后台无窗口）
| 命令 | 效果 |
|------|------|
| `start-all.bat` | 启动 Enscan + Dirsearch + FOFA（TscanPlus/Yakit 需手动） |
| `mcp-manager.bat` | 交互式菜单管理 |
| `stop-all.bat` | 停止所有服务 |

### 手动启动各服务

| 服务 | 启动命令 | 端口 | 启动时间 |
|------|---------|------|---------|
| **Enscan** | `wscript 02-Enscan/start-enscan.vbs` | 8081 | ~2秒 |
| **Dirsearch** | `wscript 03-Dirsearch/start-dirsearch.vbs` | 8093 | ~3秒 |
| **FOFA** | `wscript 05-FOFA/start-fofa.vbs` | 8094 | ~3秒 |
| **Fine-ICP** | `python 01-ICP/fine_mcp_server.py` | 16181 | ~5秒 |
| **TscanPlus** | `04-Tscan/TscanPlus_Win_Amd64.exe mcp stdio` | - (stdio) | ~5秒 |
| **TscanPlus (SSE)** | `04-Tscan/TscanPlus_Win_Amd64.exe mcp serve -listen 127.0.0.1:8088` | 8088 | ~5秒 |
| **Yakit** | 在 Yakit 桌面应用中手动启用 | 11432 | ~3秒 |

## 四、Trae IDE 配置

### 1. 添加 MCP 服务器配置

将 `mcp-configs.json` 中的配置添加到 Trae IDE 的 MCP 设置中：

```json
{
  "mcpServers": {
    "TscanPlus-mcp-server": {
      "url": "http://127.0.0.1:8088/mcp"
    },
    "Yakit-mcp-server": {
      "url": "http://127.0.0.1:11432/sse"
    },
    "Enscan-mcp-server": {
      "url": "http://localhost:8081/sse"
    },
    "Fine-ICP": {
      "command": "python",
      "args": [
        "<你的路径>/MCP-Toolkit/01-ICP/fine_mcp_server.py"
      ],
      "cwd": "<你的路径>/MCP-Toolkit/01-ICP"
    },
    "Dirsearch": {
      "url": "http://127.0.0.1:8093/sse"
    },
    "FOFA": {
      "url": "http://127.0.0.1:8094/sse"
    }
  }
}
```

### 2. Trae 中的工具发现机制

Trae IDE 通过以下流程注册 MCP 工具：
1. Trae 连接到配置的 MCP 服务器
2. 发送 `tools/list` JSON-RPC 请求
3. 将返回的工具描述缓存到项目 `.trae-cn/mcps/` 目录
4. 供 AI 智能体直接调用

## 五、各服务详细说明

### 01-Fine-ICP — ICP 备案查询

| 属性 | 值 |
|------|-----|
| 依赖 | Python + mcp + httpx |
| 传输 | SSE (FastMCP), 端口 16181 |
| 启动文件 | `fine_mcp_server.py` |
| 配置文件 | `config.yml` |
| 外部依赖 | `icpApi.exe`（本地 ICP 查询引擎） |
| 启动耗时 | ~5秒（含 icpApi.exe 子进程启动） |

**4 个工具**：icp_query, icp_batch_query, icp_query_app, icp_check_service

### 02-Enscan — 企业信息查询

| 属性 | 值 |
|------|-----|
| 依赖 | Go 编译的 exe，无运行时依赖 |
| 传输 | Stdio（Go MCP 模式） |
| 启动命令 | `enscan.exe -mcp` |
| 配置文件 | `config.yaml`（含爱企查/天眼查 Cookies） |
| 启动耗时 | ~2秒 |

**4 个工具**：企业关键词查询、PID 查询、分页查询、企业关联 MAP

### 03-Dirsearch — 目录扫描

| 属性 | 值 |
|------|-----|
| 依赖 | Python + mcp + fastmcp |
| 传输 | SSE (FastMCP), 端口 8093 |
| 启动文件 | `dirsearch_mcp_server_sse.py` |
| 配置文件 | `config.yml`, `config.ini` |
| 字典目录 | `db/`（8个字典文件） |
| 启动耗时 | ~3秒 |

**5 个工具**：dir_scan, bypass_403, dir_scan_with_bypass, get_available_wordlists, check_dirsearch_status

### 04-TscanPlus — 综合扫描

| 属性 | 值 |
|------|-----|
| 依赖 | WebView2（Win11 自带） |
| 传输 | Stdio（推荐）/ SSE |
| 启动命令 | `mcp stdio` 或 `mcp serve -listen 127.0.0.1:8088` |
| 配置文件 | `config/config.yaml`, `config/config.db` |
| 启动耗时 | ~5秒 |

**9 个工具**：cyber_search, dir_scan, ip_scan, js_scan, poc_scan, pwd_crack, subdomain_scan, tscan_scan, url_scan

### 05-FOFA — 网络空间测绘

| 属性 | 值 |
|------|-----|
| 依赖 | Python + mcp + fastmcp + httpx |
| 传输 | SSE (FastMCP), 端口 8094 |
| 启动文件 | `fofa_mcp_server_sse.py` |
| 配置文件 | `config.yml`（需填 FOFA API Key） |
| 启动耗时 | ~3秒 |

**3 个工具**：fofa_search, fofa_account_info, check_fofa_status

### 06-Yakit — 全功能工具箱

| 属性 | 值 |
|------|-----|
| 依赖 | Yakit 桌面应用 |
| 传输 | SSE, 端口 11432 |
| 启动方式 | Yakit GUI 内启用 MCP 服务 |
| 启动耗时 | ~3秒（应用启动后） |

**44 个工具**：涵盖端口扫描、暴力破解、HTTP 分析、子域名、爬虫、CVE 查询、编解码(60+)、反弹Shell(100+)、SSA 源码分析等

## 六、端口清单

| 端口 | 服务 | 类型 |
|------|------|------|
| 16181 | Fine-ICP | HTTP API |
| 8081 | Enscan | HTTP API |
| 8093 | Dirsearch | SSE |
| 8088 | TscanPlus (SSE) | SSE |
| 8094 | FOFA | SSE |
| 11432 | Yakit | SSE |
| 10086 | Deadpool SOCKS5 | SOCKS5 代理 |
| 10087 | Deadpool Bridge | HTTP API |
| 10088 | ICP Proxy Fetcher | HTTP API |
