# MyIP CLI

## 安装

```bash
# 方式1: 通过 pip 安装
pip install myip-cli

# 方式2: 直接运行
python myip_cli.py [命令]
```

## 使用

```bash
# 查看本地IP
myip local

# 查看公网IP
myip public

# 查看公网IP详细信息
myip info

# 查看指定IP信息
myip info 8.8.8.8

# 检测DNS服务器
myip dns

# 检测网络连通性
myip connect

# 域名解析
myip resolve github.com

# 完整检测 (默认)
myip all
```

## 选项

- `-j, --json`: JSON格式输出
- `-v, --version`: 查看版本

## 依赖

- Python 3.8+
- requests

## 平台支持

- Windows
- Linux
- macOS