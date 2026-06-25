================================================================================
【渗透实战踩坑经验库】—— 每次渗透任务结束后积累，持续完善提示词
================================================================================

每条记录格式:
  [日期][严重度] 标题
    场景: 什么操作触发了问题
    表现: 问题的具体表现/输出
    根因: 为什么会出现
    解决: 怎么处理/规避
    建议: 如何改进提示词流程避免再次发生

================================================================================
[2026-06-24][高] SPA fallback 导致 Dirsearch/js_scan 命中误报——状态码200不等于真实资源
================================================================================
  场景: 对 Vue/React SPA 站点执行目录扫描和 JS 分析，如 Dirsearch 发现 118 个 200 响应端点、js_scan 发现 .js.map 文件 200 可访问
  表现:
    - Dirsearch 发现 `/api/swagger-ui.html`、`/api/druid/index.html`、`/api/v2/api-docs` 等全部返回 200
    - `.js.map` 文件请求也返回 200
    - 但实际内容是 SPA 壳 (`<!DOCTYPE html><html...`) 而非目标资源
  根因: SPA 的 historyApiFallback / SPA 路由兜底机制：任何不匹配静态文件的路径都被路由到 `index.html`（Vue.js webpack、Nginx try_files、或 Spring Cloud Gateway 统一包装）
  解决:
    - 目录扫描后必须对每个 200 响应做内容验证，判断是真实资源还是 SPA 壳/网关包装
    - 比较 Content-Type（真实 .map 文件应为 application/json 或 application/octet-stream，而非 text/html）
    - 比较响应体大小（1663B = 本案例 SPA 壳特征大小；小于 100B 或等于 SPA 壳大小 = 可疑）
    - 比较 Content-Length（真实 Actuator env 应有大量 JSON 数据，27B = Gateway 包装）
  建议: 在步骤 4.5（目录枚举）和步骤 5（JS扫描）中增加「二次内容验证」子步骤：
    - 命中 200 后，对响应体做指纹比对：与首页 `index.html` 的 body 前 200 字符做哈希比对
    - 若匹配 → 标注"疑似 SPA 壳/网关包装(需Yakit精验)"
    - 若 Content-Type 为 text/html 且响应体以 `<!DOCTYPE html>` 开头 → 非真实资源
    - 仅 Content-Type 匹配预期（如 application/json、image/jpeg）才作为真实命中

================================================================================
[2026-06-24][高] Spring Cloud Gateway 统一包装导致 Actuator/Druid/Swagger 看似暴露实则被拦截
================================================================================
  场景: 目标使用 Spring Cloud Gateway 作为 API 网关，所有 `/api/*` 请求经过 Gateway 处理
  表现:
    - Dirsearch 发现 `/api/actuator/env`、`/api/actuator/heapdump` 等全部返回 200
    - Yakit 验证发现响应体均为 `{"code":-1,"success":false}`（27B）
    - 非真实的 Actuator 数据
  根因: Gateway 层拦截了 Actuator 请求，返回统一错误格式
  解决: 通过 Yakit http_fuzzer 逐一发包验证，确认返回的 JSON 结构是否为真实数据
  建议: 在提示词中增加「Gateway 拦截识别」子步骤：
    - 发现 `/api/actuator/*` 系列 200 响应时，必须用 Yakit 获取响应体
    - 若响应体为固定长度（如 27B）且格式为 `{"code":-1,"success":false}` → Gateway 已拦截
    - 降级为「信息级别：端点可探测但被 Gateway 拦截，需路径穿越/走私绕过」
    - 若响应体 > 1KB 且包含真实 JSON 数据 → 确认信息泄露漏洞

================================================================================
[2026-06-24][高] POC 扫描零命中——配置型漏洞（非CVE）需要人工分析
================================================================================
  场景: 目标有 50+ Spring Boot Actuator 端点暴露、AES 密钥硬编码、密码 Base64 传输等严重漏洞，但 TscanPlus poc_scan 返回 0 条命中
  表现: poc_scan 配置 `poc_level="mid"`，返回 `{"poccheck":[]}`
  根因: TscanPlus 的 POC 库主要覆盖 CVE 漏洞（如 Struts2 RCE、Log4j 等），配置型漏洞（如 Actuator 暴露、密钥硬编码）不在其检测范围内
  解决: 
    - 配置型漏洞不依赖 POC 扫描，而是依赖步骤 4.5（目录枚举）、步骤 5（JS扫描）发现
    - 必须用 Yakit http_fuzzer 手动精验
  建议: 在步骤 7 提示词中增加说明：「POC 扫描仅覆盖 CVE 类漏洞，配置型/设计型漏洞已在步骤 4.5-5 中通过目录枚举和 JS 扫描发现。步骤 7 零命中不代表无漏洞。」

================================================================================
[2026-06-24][中] Dirsearch/FOFA 启动报错 "ERROR: Input redirection is not supported"
================================================================================
  场景: 用 `C:\Users\Hackbiao\.trae-cn\mcp-tools\mcp_auto.bat start dirsearch` 启动 SSE 服务
  表现: 报错 "ERROR: Input redirection is not supported, exiting the process immediately."
  根因: Dirsearch/FOFA 的 Python SSE server 启动时尝试读取 stdin，`start /min python ...` 方式启动时 stdin 不可用导致报错
  解决: 创建与 Enscan 相同的 VBS 包装脚本（`start-dirsearch.vbs`、`start-fofa.vbs`），用 `wscript` 后台启动，不依赖 stdin
  已修复文件:
    - `C:\Users\Hackbiao\.trae-cn\mcp-tools\mcp_auto.bat` — Dirsearch/FOFA 启动改为 VBS
    - `C:\Users\Hackbiao\.trae-cn\mcp-tools\03-Dirsearch\start-dirsearch.vbs` — 新建
    - `C:\Users\Hackbiao\.trae-cn\mcp-tools\05-FOFA\start-fofa.vbs` — 新建
  建议: 提示词中已包含 `mcp_auto.bat` 启停说明，此问题已通过修复工具脚本解决，提示词无需额外改动

================================================================================
[2026-06-24][中] PowerShell TLS 兼容性问题——Invoke-WebRequest 无法访问部分 HTTPS 站点
================================================================================
  场景: 用 PowerShell `Invoke-WebRequest` 下载 HTML 或发包到 `https://oa.xmsei.cn:8088`
  表现: `基础连接已经关闭: 发送时发生错误`，添加 TLS12 设置无效
  根因: 该站点的 TLS 配置与 PowerShell 5.x 的底层 .NET Framework SSL 实现不兼容
  解决: 改用 Python + ssl.create_default_context() + check_hostname=False + verify_mode=CERT_NONE
  建议: 提示词中「步骤5-通道③」的 PowerShell 下载脚本需要增加 Python 备选方案：
    - 优先 Python (`urllib.request.urlopen` with SSL context bypass)
    - PowerShell 作为备选（可能失败）
    - 或直接在提示词中默认使用 Python 做 HTTP 下载/发包

================================================================================
[2026-06-24][低] Yakit http_fuzzer 工具参数格式——raw request string 需要完整 HTTP 报文
================================================================================
  场景: 初次调用 Yakit `http_fuzzer` 时传入简化格式参数
  表现: `empty request is not allowed` 错误
  根因: Yakit 的 `http_fuzzer` 要求 `request` 参数必须是完整的原始 HTTP 报文格式（含请求行、Headers、空行）
  解决: 使用标准 HTTP 报文格式：
    ```
    GET /api/actuator/env HTTP/1.1
    Host: oa.xmsei.cn:8088
    Accept: application/json

    ```
  建议: 提示词中步骤 7 增加 Yakit http_fuzzer 的 request 参数格式示例

================================================================================
[2026-06-24][低] 命令过长导致 PowerShell 执行失败——超过 32000 字符限制
================================================================================
  场景: 内联 Python 脚本过长，通过 `python -c "..."` 执行
  表现: `Error: Command too long (32356 chars after encoding, limit: 32000)`
  根因: PowerShell/Win32 对命令行参数有约 32KB 长度限制
  解决: 将脚本写入 `.py` 文件，然后用 `python script.py` 执行
  建议: 提示词中应提示「超过 20 行的 Python 脚本写入文件执行，不要用 -c」

================================================================================
[2026-06-24][高] Agent 只发现不利用——暴露文档/接口被收集但未做深度利用
================================================================================
  场景: 渗透测试 `http://172.16.12.99:8082/` 时，发现了大量攻击面（Swagger API 文档、Actuator 端点、Druid 监控、隐藏注册接口），但仅记录到报告，没有尝试利用
  表现:
    - `/v2/api-docs` 泄露 281KB 完整 Swagger 文档（39 个业务模块），仅记录了漏洞，未从中提取所有未认证接口并批量测试
    - `/sys/user/register` 存在用户名枚举漏洞（admin 已确认存在），仅验证了 admin 一个用户，未批量枚举所有可能用户名
    - `/sys/login` 接口参数已知（username/password/captcha/checkKey），未获取验证码图片完成登录尝试
    - `/sys/randomImage/{key}` 验证码接口可无认证调用且图片可解码，未用 OCR 识别验证码完成登录链
    - `/actuator/httptrace` 泄露 76KB 请求历史，仅作为漏洞列出，未从中提取实际请求路径、Token、认证信息
    - Swagger 文档中包含 GET 接口（如 `/administrativeDivision/list` 等分页查询），未测试参数注入
  根因: Agent 当前行为模式是"发现→验证存在性→记录报告"，缺少"发现→利用→扩大战果→横向穿透"的闭环。碰到认证门槛（JWT/验证码）就停下，没有尝试绕过。
  解决:
    - 每条发现的漏洞/接口必须走完"发现→Yakit验证→尝试利用→记录利用结果"的完整链
    - 优先级: 信息泄露类漏洞（Swagger/Actuator/httptrace）→ 先从中提取可操作信息（未认证接口/Token/内部路径）→ 再深度利用
    - 认证类障碍不应直接放弃: 验证码→尝试OCR/数学暴力猜解; JWT→尝试无认证调用接口白名单路径
    - Swagger 文档不应只做"文档泄露"漏洞，应作为攻击蓝图：提取所有无认证标记的接口 → 逐条测试 → 提取所有 GET 分页接口 → 测试越权/注入
  建议: 在提示词中增加「漏洞利用闭环检查」：
    - 发现信息泄露 → 必须执行"从泄露信息中提取下一步攻击路径"子步骤
    - 发现未认证接口 → 必须批量测试所有同类型接口（不只是验证一个）
    - 发现认证接口+匿名可获取凭证要素（如验证码图片）→ 必须尝试完成认证链路
    - 记录漏洞时增加「利用状态」字段：已利用/已尝试利用但失败(原因)/待利用(障碍说明)

================================================================================
[2026-06-24][通用] 经验总结——渗透测试中「200状态码」不等于「漏洞确认」
================================================================================
  核心教训:
    1. SPA fallback 路由 → 200 返回的是 index.html 壳
    2. Gateway 统一拦截 → 200 返回的是 {"code":-1,"success":false}
    3. API docs 被拦截 → 200 但无实际文档数据
    4. .js.map → 200 但是 SPA 壳不是真实 Source Map

  必须建立的验证链路:
    Dirsearch/js_scan 命中 200
      → Yakit http_fuzzer 实际发送请求
        → 检查 Content-Type
        → 检查 Content-Length（是否固定极小值如 27B）
        → 检查响应体前 200 字符（与 index.html 比对）
        → 确认是否为真实资源内容
          ✅ 真实 → 记录漏洞
          ❌ SPA壳/网关包装 → 标注"误报/需进一步绕过"

