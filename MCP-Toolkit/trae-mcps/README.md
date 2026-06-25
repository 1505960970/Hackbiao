# Trae IDE MCP 工具描述缓存

## 目录说明

此目录包含 Trae IDE 从各 MCP 服务器运行时自动获取的工具描述 JSON 缓存。

## 目录命名规范

```
trae-mcps/
└── s_<项目名>-<8位hash>/        # 项目命名空间
    └── <agent类型>/              # search / solo_agent / custom_<24位hash>
        └── mcp_<服务器名>/       # 每个 MCP 服务器
            ├── SERVER_METADATA.json
            └── tools/            # 每个工具一个 JSON
                ├── tool_name_1.json
                └── tool_name_2.json
```

## 工作原理

1. Trae IDE 连接 MCP 服务器
2. 发送 `tools/list` JSON-RPC 请求
3. 将返回的工具描述缓存到此目录
4. 供 AI 智能体 (`search`, `solo_agent`, `SpaceX`) 直接调用

## 缓存文件示例

当前缓存了以下 MCP 服务器的工具描述：

| MCP 服务器 | 工具数 | 缓存位置 |
|-----------|--------|---------|
| mcp_Enscan-mcp-server | 4 | `s_<proj>/<agent>/mcp_Enscan-mcp-server/tools/` |
| mcp_Fine-ICP | 4 | `s_<proj>/<agent>/mcp_Fine-ICP/tools/` |
| mcp_TscanPlus-mcp-server | 9 | `s_<proj>/<agent>/mcp_TscanPlus-mcp-server/tools/` |
| mcp_Yakit-mcp-server | 44 | `s_<proj>/<agent>/mcp_Yakit-mcp-server/tools/` |

## 注意

- 此目录内容由 Trae IDE 自动生成和维护，**不需要手动创建**
- 部署到新 PC 时，Trae 会自动从 MCP 服务器重新拉取工具描述
- 不同 agent 类型有独立的工具缓存副本
