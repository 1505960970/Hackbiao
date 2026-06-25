# Dirsearch MCP Server

基于 dirsearch_bypass403 的 MCP 服务器，提供目录扫描和 403 绕过功能。

## 功能特性

- **目录扫描**：对目标 URL 进行目录枚举
- **403 绕过**：自动尝试绕过 403 状态码的路径
- **JS 查找**：从 JS 文件中提取 URL
- **指纹识别**：对发现的目录进行指纹识别
- **批量扫描**：支持自定义字典和扩展名

## 安装依赖

```bash
pip install -r requirements_mcp.txt
```

## 启动方式

### Windows

双击运行 `start_dirsearch_mcp.bat`

### 命令行

```bash
python dirsearch_mcp_server.py
```

## MCP 工具列表

### 1. dir_scan

执行目录扫描

**参数：**
- `url` (必需): 目标 URL，如 http://example.com
- `enable_bypass` (可选): 是否启用 403 绕过，默认 False
- `enable_jsfind` (可选): 是否启用 JS 查找，默认 False
- `enable_fingerprint` (可选): 是否启用指纹识别，默认 False
- `threads` (可选): 线程数，默认 10
- `timeout` (可选): 超时时间（秒），默认 10
- `extensions` (可选): 文件扩展名，如 php,asp,aspx,jsp
- `wordlist` (可选): 自定义字典路径
- `max_recursion_depth` (可选): 最大递归深度，默认 0
- `user_agent` (可选): 自定义 User-Agent
- `headers` (可选): 自定义请求头（JSON 格式）
- `proxy` (可选): 代理地址，如 http://127.0.0.1:8080

**示例：**
```python
# 基础扫描
dir_scan(url="http://example.com")

# 启用 403 绕过和 JS 查找
dir_scan(url="http://example.com", enable_bypass=True, enable_jsfind=True)

# 自定义扩展名和线程数
dir_scan(url="http://example.com", extensions="php,asp", threads=20)

# 使用代理
dir_scan(url="http://example.com", proxy="http://127.0.0.1:8080")
```

### 2. bypass_403

对单个路径进行 403 绕过

**参数：**
- `url` (必需): 目标 URL，如 http://example.com
- `path` (必需): 要绕过的路径，如 /admin、/api

**示例：**
```python
bypass_403(url="http://example.com", path="/admin")
```

### 3. dir_scan_with_bypass

执行目录扫描并自动对 403 路径进行绕过

**参数：**
- `url` (必需): 目标 URL
- `threads` (可选): 线程数，默认 10
- `timeout` (可选): 超时时间（秒），默认 10
- `extensions` (可选): 文件扩展名
- `wordlist` (可选): 自定义字典路径

**示例：**
```python
dir_scan_with_bypass(url="http://example.com", threads=20)
```

### 4. get_available_wordlists

获取可用的字典列表

**示例：**
```python
get_available_wordlists()
```

### 5. check_dirsearch_status

检查 Dirsearch 工具状态

**示例：**
```python
check_dirsearch_status()
```

## 配置文件

配置文件为 `config.yml`，包含以下配置项：

```yaml
mcp:
  server_name: Dirsearch-MCP
  base_url: http://127.0.0.1:16183

dirsearch:
  main_script: dirsearch.py
  bypass_script: single_403pass.py
  reports_dir: reports
  wordlists_dir: db
  default:
    threads: 10
    timeout: 10
    max_recursion_depth: 0
    extensions: php,asp,aspx,jsp,html,htm
```

## 字典文件

字典文件位于 `db/` 目录，包含：

- `dicc.txt` - 通用字典
- `400_blacklist.txt` - 400 状态码黑名单
- `403_blacklist.txt` - 403 状态码黑名单
- `500_blacklist.txt` - 500 状态码黑名单
- `grafana.txt` - Grafana 专用字典
- `spring_Boot_Actuator.txt` - Spring Boot Actuator 字典

## 报告文件

扫描结果会自动保存到 `reports/` 目录，支持多种格式：

- JSON 格式（推荐）
- HTML 格式
- CSV 格式
- 纯文本格式

## 注意事项

1. 扫描可能会触发目标服务器的安全防护，请确保获得授权
2. 建议使用代理进行扫描，避免 IP 被封禁
3. 大规模扫描建议降低线程数，避免对目标服务器造成压力
4. 403 绕过功能可能会产生大量请求，请谨慎使用

## 故障排除

### 1. 端口被占用

如果 16183 端口被占用，请修改 `config.yml` 中的 `base_url`。

### 2. 依赖安装失败

确保 Python 版本 >= 3.7，然后重新安装依赖：

```bash
pip install --upgrade pip
pip install -r requirements_mcp.txt
```

### 3. 扫描无结果

- 检查目标 URL 是否可访问
- 尝试降低超时时间
- 使用代理避免被 WAF 拦截
- 尝试不同的字典文件

## 许可证

本项目基于 dirsearch 的 GPL-2.0 许可证。

## 参考项目

- [dirsearch](https://github.com/maurosoria/dirsearch)
- [dirsearch_bypass403](https://github.com/lemonlove7/dirsearch_bypass403)