# astrbot_plugin_5000choyen_api

单功能 5000choyen 生成插件（AstrBot）。

插件只做一件事：接收 `/5k` 指令，调用外部 HTTP API 生成图片并发送。这个仓库本身是 AstrBot 侧的薄适配层，不包含上游图片生成服务源码。

## 安装

```bash
cd /home/ubuntu/code/astrbot_plugin_5000choyen_api
python3 -m pip install --user -r requirements.txt
```

使用前需要先部署一个兼容的 5000choyen HTTP 服务，并在插件配置里填好 `api_endpoint`。

## 命令

- `/5k 顶部 底部`
- `/5k 顶部 | 底部`
- `/5000兆 顶部 底部`
- `/5k-help`

管理员命令：

- `/5k-reload`
- `/5000兆重载`
- `/5k重载`

说明：

- 使用 `|` 可以在上下两行文案中保留空格
- 如果只提供一段文字，会使用默认底部文案补全
- `/5k-help` 会返回当前配置的 API 地址

## 配置

- `api_endpoint`: 5000choyen API 地址，默认 `http://127.0.0.1:3000/api/5000choyen`
- `request_timeout_sec`: API 请求超时秒数，默认 `12`
- `default_top`: 默认顶部文案，默认 `5000兆`
- `default_bottom`: 默认底部文案，默认 `我都要`
- `is_compress_image`: 是否压缩输出图片，默认 `true`
- `max_output_px`: 输出图像最大边长，默认 `1200`

## 对接的 API

默认按 `Akegarasu/5000choyen-nodejs` 的响应格式处理：

- 优先支持 `data:image/png;base64,...` 字符串
- 也支持纯 base64
- 若返回 JSON，会尝试读取 `data`、`image`、`base64`、`b64` 字段
- 若服务直接返回 `image/*`，插件会原样读取二进制图片

## 验证

```bash
cd /home/ubuntu/code/astrbot_plugin_5000choyen_api
python3 -m unittest discover -s tests -v
```

## 许可

本仓库代码以 `MIT` 许可发布。

上游 `Akegarasu/5000choyen-nodejs` 服务仍是独立项目，其许可和部署责任以该仓库说明为准。
