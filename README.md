# astrbot_plugin_5000choyen_api

单功能 5000choyen 生成插件（AstrBot）。

插件只做一件事：接收 `/5k` 指令，调用 HTTP API 生成图片并发送。

## 命令

- `/5k 顶部 底部`
- `/5k 顶部 | 底部`（支持空格）
- `/5000兆 顶部 底部`
- `/5k-help`

## 配置

- `api_endpoint`: 5000choyen API 地址（默认 `http://127.0.0.1:3000/api/5000choyen`）
- `request_timeout_sec`: 请求超时秒数
- `default_top` / `default_bottom`: 默认文案
- `is_compress_image` / `max_output_px`: 输出图片压缩设置

## 对接的 API

默认按 `Akegarasu/5000choyen-nodejs` 的响应格式处理：

- 优先支持 `data:image/png;base64,...` 字符串
- 也支持纯 base64
- 若返回 JSON，会尝试读取 `data/image/base64/b64` 字段

## 说明

该仓库是 `GPL-3.0` 许可；当前插件只是 HTTP 调用它的服务，不包含其源码。
