# Dirsearch MCP Server 部署指南

## 快速开始

### 1. 安装依赖

```bash
cd C:\Users\Hackbiao\.trae-cn\mcp-tools\03-Dirsearch
pip install -r requirements_mcp.txt
```

### 2. 测试工具

```bash
python test_mcp_server.py
```

预期输出：
```
============================================================
Dirsearch MCP Server 测试
============================================================

[测试 1] 检查工具状态
------------------------------------------------------------
✅ dirsearch.py 存在
✅ single_403pass.py 存在
✅ reports 目录存在
✅ db 目录存在，字典数量：7

[测试 2] 获取可用字典
------------------------------------------------------------
  [1] 400_blacklist.txt (147 bytes)
  [2] 403_blacklist.txt (255 bytes)
  ...

[测试 3] 模拟扫描命令构建
------------------------------------------------------------
✅ 命令构建成功

[测试 4] 模拟 403 绕过命令构建
------------------------------------------------------------
✅ 403 绕过命令构建成功

============================================================
测试完成
============================================================
```

### 3. 启动 MCP 服务器

**方式 1：使用批处理文件（推荐）**

双击 `start_dirsearch_mcp.bat`

**方式 2：命令行启动**

```bash
python dirsearch_mcp_server.py
```

### 4. 在 Trae 中配置

在 Trae 的 MCP 配置中添加：

```json
{
  "name": "dirsearch-mcp",
  "command": "python",
  "args": ["C:\\Users\\Hackbiao\\.trae-cn\\mcp-tools\\03-Dirsearch\\dirsearch_mcp_server.py"],
  "env": {}
}
```

## 工具使用示例

### 示例 1：基础目录扫描

```
调用：dir_scan(url='http://example.com')
```

### 示例 2：启用 403 绕过

```
调用：dir_scan(url='http://example.com', enable_bypass=True)
```

### 示例 3：自定义扩展名和线程数

```
调用：dir_scan(url='http://example.com', extensions='php,asp', threads=20)
```

### 示例 4：使用代理

```
调用：dir_scan(url='http://example.com', proxy='http://127.0.0.1:8080')
```

### 示例 5：单个路径 403 绕过

```
调用：bypass_403(url='http://example.com', path='/admin')
```

### 示例 6：获取可用字典

```
调用：get_available_wordlists()
```

### 示例 7：检查工具状态

```
调用：check_dirsearch_status()
```

## 配置说明

### config.yml

```yaml
mcp:
  server_name: Dirsearch-MCP
  base_url: http://127.0.0.1:16183  # MCP 服务器地址

dirsearch:
  main_script: dirsearch.py           # 主程序
  bypass_script: single_403pass.py    # 403 绕过脚本
  reports_dir: reports                # 报告目录
  wordlists_dir: db                   # 字典目录
  default:
    threads: 10                        # 默认线程数
    timeout: 10                        # 默认超时时间
    max_recursion_depth: 0             # 默认递归深度
    extensions: php,asp,aspx,jsp,html,htm  # 默认扩展名
```

## 故障排除

### 问题 1：端口被占用

**错误信息：**
```
Address already in use
```

**解决方案：**
修改 `config.yml` 中的 `base_url`，使用其他端口：
```yaml
base_url: http://127.0.0.1:16184
```

### 问题 2：依赖安装失败

**错误信息：**
```
ModuleNotFoundError: No module named 'mcp'
```

**解决方案：**
```bash
pip install --upgrade pip
pip install -r requirements_mcp.txt
```

### 问题 3：扫描超时

**错误信息：**
```
扫描超时（5分钟）
```

**解决方案：**
1. 降低线程数：`threads=5`
2. 增加超时时间：`timeout=30`
3. 使用代理：`proxy='http://127.0.0.1:8080'`

### 问题 4：扫描无结果

**可能原因：**
1. 目标 URL 无法访问
2. 被 WAF 拦截
3. 字典不合适

**解决方案：**
1. 检查目标 URL 是否可访问
2. 使用代理避免被拦截
3. 尝试不同的字典文件

## 高级用法

### 1. 使用自定义字典

```bash
# 创建自定义字典
echo -e "admin\napi\nconfig\nbackup" > db/custom.txt

# 使用自定义字典扫描
dir_scan(url='http://example.com', wordlist='db/custom.txt')
```

### 2. 批量扫描

```python
# 在脚本中批量扫描
targets = [
    'http://example1.com',
    'http://example2.com',
    'http://example3.com',
]

for target in targets:
    result = dir_scan(url=target, threads=5)
    print(result)
```

### 3. 递归扫描

```bash
# 递归深度为 2
dir_scan(url='http://example.com', max_recursion_depth=2)
```

### 4. 自定义请求头

```bash
# 添加自定义请求头
dir_scan(
    url='http://example.com',
    headers='{"Authorization": "Bearer token123"}'
)
```

## 安全建议

1. **获得授权**：确保获得目标所有者的明确授权
2. **使用代理**：避免暴露真实 IP 地址
3. **控制速率**：降低线程数，避免对目标造成压力
4. **遵守法律**：遵守当地法律法规

## 性能优化

1. **线程数**：根据目标服务器性能调整，通常 10-20 为宜
2. **超时时间**：网络较差时增加超时时间
3. **字典选择**：使用合适的字典，避免不必要的扫描
4. **扩展名过滤**：只扫描需要的文件类型

## 文件结构

```
03-Dirsearch/
├── dirsearch.py              # 主程序
├── single_403pass.py         # 403 绕过脚本
├── dirsearch_mcp_server.py   # MCP 服务器
├── config.yml                # 配置文件
├── requirements_mcp.txt      # MCP 依赖
├── start_dirsearch_mcp.bat   # 启动脚本
├── test_mcp_server.py        # 测试脚本
├── example_usage.py          # 使用示例
├── tool_descriptor.json      # 工具描述
├── README_MCP.md             # MCP 文档
├── README.md                 # 原始文档
├── db/                       # 字典目录
│   ├── dicc.txt
│   ├── 400_blacklist.txt
│   ├── 403_blacklist.txt
│   └── ...
└── reports/                  # 报告目录
    └── *.json
```

## 更新日志

### v1.0.0 (2025-06-16)

- ✅ 创建 MCP 服务器
- ✅ 支持目录扫描
- ✅ 支持 403 绕过
- ✅ 支持 JS 查找
- ✅ 支持指纹识别
- ✅ 支持自定义字典
- ✅ 支持代理
- ✅ 完整的测试和文档

## 许可证

本项目基于 dirsearch 的 GPL-2.0 许可证。

## 参考项目

- [dirsearch](https://github.com/maurosoria/dirsearch)
- [dirsearch_bypass403](https://github.com/lemonlove7/dirsearch_bypass403)
- [MCP](https://modelcontextprotocol.io/)