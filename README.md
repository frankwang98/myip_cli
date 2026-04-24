# MyIP CLI

跨平台 IP 地址查询工具，支持本地 IP、公网 IP、DNS 检测、网络连通性、域名解析等功能。

## 安装

```bash
# 方式1: 通过 pip 安装
pip install myip-cli

# 方式2: 直接运行
python -m myip [命令]

# 方式3: 本地开发安装
pip install -e .
```

## 使用

```bash
# 查看本地IP (IPv4/IPv6)
myip local
myip local --json

# 查看公网IP
myip public
myip public --json

# 检测DNS服务器 (并行检测，速度更快)
myip dns
myip dns --json

# 检测网络连通性
myip connect

# 域名解析
myip resolve github.com
myip resolve baidu.com --json

# 完整检测
myip all
```

## 选项

| 选项 | 说明 |
|------|------|
| `-j, --json` | JSON 格式输出 |
| `-v, --version` | 查看版本 |

## 特性

- **并行检测**: DNS 和网络连通性检测使用并行请求，响应更快
- **跨平台**: 支持 Windows、Linux、macOS

## 依赖

- Python 3.8+
- requests >= 2.28.0