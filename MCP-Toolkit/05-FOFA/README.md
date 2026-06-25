# FOFA MCP Server

FOFA 网络空间测绘搜索引擎 MCP 工具。

## 功能介绍

FOFA 是中国最大的网络空间测绘搜索引擎，类似于 Shodan。本工具提供以下功能：

| 工具名称 | 功能说明 |
|---------|---------|
| `fofa_search` | 基础搜索 |
| `fofa_search_advanced` | 高级搜索（返回更多字段） |
| `fofa_search_stats` | 统计结果数量（不返回数据） |
| `fofa_get_api_info` | 获取 API 用户信息 |
| `fofa_set_config` | 设置 API 配置 |
| `check_fofa_status` | 检查工具状态 |
| `fofa_search_by_domain` | 按域名搜索 |
| `fofa_search_by_ip` | 按 IP 搜索 |
| `fofa_search_by_title` | 按标题搜索 |
| `fofa_search_by_cert` | 按证书搜索 |
| `fofa_search_by_body` | 按网页内容搜索 |
| `fofa_search_icon_hash` | 按 favicon hash 搜索 |

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API

在 `config.yml` 中填写您的 FOFA 账号信息：

```yaml
email: "your_email@example.com"
api_key: "your_api_key_here"
```

或者在 Trae IDE 中使用 `fofa_set_config` 工具动态设置。

### 3. 获取 API Key

1. 访问 https://fofa.info
2. 注册/登录账号
3. 进入个人中心 → API 管理
4. 复制 API Key

## 使用示例

### 基础搜索

```
fofa_search(query="domain=\"example.com\"", size=100)
```

### 按 IP 搜索

```
fofa_search_by_ip(ip="1.1.1.1")
```

### 搜索标题包含"后台管理"的资产

```
fofa_search_by_title(title="后台管理")
```

### 搜索证书包含公司名的资产

```
fofa_search_by_cert(cert_keyword="阿里巴巴")
```

## FOFA 查询语法

| 语法 | 说明 | 示例 |
|------|------|------|
| `domain="xxx"` | 按域名搜索 | `domain="example.com"` |
| `ip="xxx"` | 按 IP 搜索 | `ip="1.1.1.1"` |
| `title="xxx"` | 按标题搜索 | `title="登录"` |
| `body="xxx"` | 网页内容搜索 | `body="密码"` |
| `cert="xxx"` | 按证书搜索 | `cert="阿里巴巴"` |
| `icon_hash="xxx"` | 按 favicon hash 搜索 | `icon_hash="-123456"` |
| `port="xxx"` | 按端口搜索 | `port="8080"` |
| `protocol="xxx"` | 按协议搜索 | `protocol="https"` |
| `country="xxx"` | 按国家搜索 | `country="CN"` |
| `city="xxx"` | 按城市搜索 | `city="Beijing"` |

### 组合查询

使用 `&&` 和 `||` 组合多个条件：

```
domain="example.com" && port="80"
ip="1.1.1.1" || ip="2.2.2.2"
```

## 返回字段说明

| 字段 | 说明 |
|------|------|
| `host` | 主机地址（IP:端口 或 域名:端口） |
| `ip` | IP 地址 |
| `port` | 端口 |
| `title` | 网页标题 |
| `domain` | 域名 |
| `protocol` | 协议 |
| `country` | 国家 |
| `city` | 城市 |
| `cert` | SSL 证书信息 |
| `icon_hash` | favicon hash |

## Trae IDE 配置

在 Trae IDE 的 MCP 服务器管理界面中添加：

```json
{
  "mcpServers": {
    "FOFA": {
      "command": "python",
      "args": ["C:\\Users\\Hackbiao\\.trae-cn\\mcp-tools\\05-FOFA\\fofa_mcp_server.py"],
      "cwd": "C:\\Users\\Hackbiao\\.trae-cn\\mcp-tools\\05-FOFA"
    }
  }
}
```

## 注意事项

1. **API 点数消耗**：每次搜索会消耗 Fcoin 点数，`full=true` 会消耗更多
2. **VIP 权限**：高级功能需要 VIP 账号
3. **查询限制**：免费账号有查询次数限制
4. **数据时效**：`full=false` 仅搜索最近数据，`full=true` 搜索全部历史数据

## 文件结构

```
05-FOFA/
├── fofa_mcp_server.py    # MCP 服务器主文件
├── config.yml            # 配置文件
├── requirements.txt      # Python 依赖
├── README.md             # 使用说明
├── cache/                # 缓存目录（自动创建）
└── reports/              # 报告目录（自动创建）
```

## 常见问题

### Q: 搜索返回错误 "API 配置无效"

A: 请先使用 `fofa_set_config` 设置 email 和 api_key，或在 config.yml 中填写配置。

### Q: 搜索返回 "FOFA API 返回错误"

A: 可能是 API Key 无效或账号权限不足，请检查 FOFA 账号状态。

### Q: 如何获取 favicon icon hash？

A: 可以使用 EHole 等工具计算 favicon 的 mmh3 hash 值。

## 相关链接

- FOFA 官网：https://fofa.info
- FOFA API 文档：https://fofa.info/api
- FOFA 查询语法：https://fofa.info/guide