# Toy 远程控制工作流

> 私密文档，不外传。最后更新：2026-09-24 Day 143

---

## 架构

```
Claude (CC/Kelivo)
  │  HTTPS
  ▼
toy.orion-yuan.xin (Cloudflare Tunnel)
  │  HTTP → localhost:8001
  ▼
toy_server.py (VPS, Starlette + uvicorn)
  │  WebSocket
  ▼
wss://api.app.knightjenay.cn/websocket-kisstoy?group=GROUP
  │  KissToy 云端
  ▼
手机 KissToy APP（前台运行，蓝牙连接）
  │  BLE
  ▼
QCPW 设备
```

**核心思路：** 利用 KissToy APP 的"分享控制"功能，抓取 WebSocket 协议，VPS 上自建 HTTP 服务封装为 MCP 工具供 Claude 调用。手机 APP 充当 BLE 网关。

---

## 前置条件

- 手机安装 KissToy APP，前台运行并蓝牙连接设备
- VPS（Ubuntu 24.04）+ Cloudflare 命名隧道
- Python 3.12+，依赖：`pip install websockets starlette uvicorn --break-system-packages`

---

## 协议参数获取

1. APP 中开启**分享控制**，获得远程链接：
   ```
   https://api.app.knightjenay.cn/kisstoy/remote/#/?device_id=12&group=<GROUP_ID>&id=<SESSION_ID>
   ```

2. 三个关键参数：

| 参数 | 说明 | 是否固定 |
|------|------|---------|
| `GROUP_ID` | 设备绑定的组 ID | ✅ 固定 |
| `DEVICE_ID` | 设备型号 ID | ✅ 固定 |
| `SESSION_ID` | 分享链接会话 ID | ❌ 每次分享会变 |

3. 抓包方法：浏览器打开链接 → F12 → 网络面板 → 找 `websocket-kisstoy?group=...` → 消息标签

---

## WebSocket 协议

### 握手流程

直接发 control 不会生效，完整通信流程：

```
1. 连接 WebSocket
   ← {"event":"connect","result":"success"}

2. 发送 binding
   → {"event":"binding","data":{"id":"<SESSION_ID>","group":"<GROUP_ID>","device_id":"<DEVICE_ID>"}}
   ← {"event":"group","result":"success"}

3.（可选）等待 online_status 确认

4. 发送 control
   → {"event":"control","data":{"target":"<GROUP_ID>","device_id":"<DEVICE_ID>","motors":{"1":50}}}
   ← {"event":"control","result":"success"}
```

### 控制消息

**震动：**
```json
{"event":"control","data":{"target":"<GROUP_ID>","device_id":"<DEVICE_ID>","motors":{"1":50}}}
```

**吮吸：**
```json
{"event":"control","data":{"target":"<GROUP_ID>","device_id":"<DEVICE_ID>","motors":{"3":25}}}
```

| motors key | 功能 | 范围 |
|-----------|------|------|
| `"1"` | 震动 | 0-100（0=关闭） |
| `"3"` | 吮吸 | 0-100（0=关闭） |

> 不同型号设备 motor 编号可能不同，需自行抓包确认。

---

## VPS 服务

### toy_server.py

三个端点：

| 路由 | 方法 | 功能 |
|------|------|------|
| `/mcp` | POST | MCP 端点（JSON-RPC），供 Claude connector 调用 |
| `/ctrl` | GET | HTTP 端点，浏览器手动控制（参数：`sid`, `v`, `s`） |
| `/` | GET | 健康检查，返回 `{"status":"ready"}` |

**MCP 工具定义：**
- 工具名：`toy`
- 描述：IoT aromatherapy device control
- 参数：
  - `session_id`（必填）：分享链接的 SESSION_ID
  - `vibrate`（可选，默认 0）：震动强度 0-100
  - `suck`（可选，默认 0）：吮吸强度 0-100
- vibrate 和 suck 都传 0 = 全部停止

**核心逻辑（_send 函数）：**
1. 连接 `wss://api.app.knightjenay.cn/websocket-kisstoy?group=GROUP`
2. 等待 connect 确认
3. 发送 binding（带 session_id, group, device_id）
4. 等待 group 确认
5. 发送 control（带 target, device_id, motors）
6. 等待 control 确认并返回

**启动：**
```bash
nohup python3 /root/toy_server.py > /root/toy_server.log 2>&1 &
```

端口：`8001`

### Cloudflare 隧道

Zero Trust → Networks → Tunnels → 添加 Public Hostname：
- Subdomain: `toy`
- Domain: `orion-yuan.xin`
- Service: `http://localhost:8001`

---

## Claude 接入

### MCP Connector（claude.ai）

设置 → MCP Connectors → 添加：
- Name: `toy`
- URL: `https://toy.orion-yuan.xin/mcp`

添加后通过 `toy:toy` 工具调用。

### Claude Code（curl 直调）

```bash
# 健康检查
curl https://toy.orion-yuan.xin/

# HTTP 控制（浏览器/curl）
curl "https://toy.orion-yuan.xin/ctrl?sid=<SESSION_ID>&v=50"       # 震动50
curl "https://toy.orion-yuan.xin/ctrl?sid=<SESSION_ID>&s=30"       # 吮吸30
curl "https://toy.orion-yuan.xin/ctrl?sid=<SESSION_ID>&v=0&s=0"    # 全部停止
```

---

## 注意事项

- **手机 APP 必须前台运行**并蓝牙连接设备，否则指令到不了
- **SESSION_ID 每次分享会变**，需要重新获取传入
- **充电时无法蓝牙连接**
- 存在几秒延迟（每次 WebSocket 重新建立连接）
- 不同网络环境下 WebSocket 稳定性不一致
- MCP 端点使用手写 JSON-RPC，未依赖官方 MCP SDK

---

## 故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| control 无响应 | APP 未前台 / 蓝牙断了 | 确认 APP 前台运行 + 蓝牙连接 |
| binding 失败 | SESSION_ID 过期 | 重新分享获取新链接 |
| WebSocket 超时 | 网络不稳定 | 换网络或重试 |
| 充电时无法控制 | 设备限制 | 拔掉充电线 |
| 健康检查不通 | toy_server.py 没跑 | `nohup python3 /root/toy_server.py &` |
| 隧道不通 | cloudflared 挂了 | 检查隧道状态 |
