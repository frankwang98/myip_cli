#!/usr/bin/env python3
"""
MyIP CLI - 跨平台IP多功能查询工具
支持: Windows / Linux / macOS
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import socket
import sys
from datetime import datetime
import time

# 尝试导入可选库
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


# ============ 核心功能实现 ============

def get_local_ip():
    """获取本地IP地址"""
    result = {"ipv4": None, "ipv6": None}

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        # 不实际发送数据，只建立连接获取本地IP
        s.connect(("8.8.8.8", 80))
        result["ipv4"] = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    try:
        s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
        s.settimeout(3)
        s.connect(("2001:4860:4860::8888", 80))
        result["ipv6"] = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    return result


def get_public_ip():
    """通过DNS获取公网IP (最快)"""
    import subprocess

    # 使用 DNS 查询方式，最快
    methods = [
        ("nslookup myip.opendns.com resolver1.opendns.com", "myip.opendns.com"),
        ("nslookup whoami.akamai.com ns1.akamai.com", "whoami.akamai.com"),
    ]

    for cmd, _ in methods:
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=3
            )
            # 解析 IP 地址
            for line in result.stdout.split("\n"):
                if "Address:" in line and "#" not in line:
                    ip = line.split("Address:")[1].strip()
                    if ip and ip[0].isdigit():
                        return ip
        except Exception:
            continue

    # 备用: API 方式
    apis = [
        ("https://api.ipify.org?format=json", "ip"),
        ("https://ipapi.co/json/", "ip"),
    ]

    for url, key in apis:
        try:
            resp = requests.get(url, timeout=3)
            data = resp.json()
            return data.get(key)
        except Exception:
            continue

    return None


# def query_ip_info(ip: str = None):
#     """查询IP详细信息"""
#     target = ip if ip else get_public_ip()
#     if not target:
#         return {"error": "无法获取公网IP"}

#     url = f"https://ipapi.co/{target}/json/"

#     try:
#         resp = requests.get(url, timeout=10)
#         data = resp.json()

#         result = {
#             "ip": data.get("ip"),
#             "version": data.get("ip_version"),
#             "city": data.get("city"),
#             "region": data.get("region"),
#             "country": data.get("country"),
#             "country_code": data.get("country_code"),
#             "continent_code": data.get("continent_code"),
#             "latitude": data.get("latitude"),
#             "longitude": data.get("longitude"),
#             "timezone": data.get("timezone"),
#             "offset": data.get("utc_offset"),
#             "isp": data.get("org"),
#             "asn": data.get("asn"),
#             "currency": data.get("currency"),
#             "currency_name": data.get("currency_name"),
#         }
#         return result
#     except Exception as e:
#         return {"error": str(e)}


def check_dns():
    """检查常用DNS服务器状态 (并行)"""
    dns_servers = {
        "Google": ("8.8.8.8", "8.8.8.8"),
        "Cloudflare": ("1.1.1.1", "1.1.1.1"),
        "Quad9": ("9.9.9.9", "9.9.9.9"),
        "OpenDNS": ("208.67.222.222", "208.67.222.222"),
        "AliDNS": ("223.6.6.6", "223.6.6.6"),
    }

    def _check_one(name, primary):
        """检测单个DNS服务器"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(3)
            s.connect((primary, 53))
            s.close()
            return (name, "✓ 可用")
        except Exception:
            return (name, "✗ 不可用")

    results = {}
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(_check_one, name, primary)
            for name, (primary, _) in dns_servers.items()
        ]
        for future in as_completed(futures):
            name, status = future.result()
            results[name] = status

    return results


def check_connectivity():
    """检查网络可用性 (并行)"""
    targets = [
        ("Google", "https://www.google.com"),
        ("GitHub", "https://github.com"),
        ("Cloudflare", "https://cloudflare.com"),
        ("Baidu", "https://www.baidu.com"),
    ]

    def _check_one(name, url):
        """检测单个网站"""
        try:
            resp = requests.get(url, timeout=3, allow_redirects=True)
            status = f"✓ ({resp.status_code})" if resp.status_code < 500 else f"✗ ({resp.status_code})"
            return (name, status)
        except Exception:
            return (name, "✗ 失败")

    results = {}
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(_check_one, name, url) for name, url in targets]
        for future in as_completed(futures):
            name, status = future.result()
            results[name] = status

    return results


def resolve_domain(domain: str):
    """DNS域名解析"""
    try:
        result = socket.getaddrinfo(domain, None)
        ips = set()
        for family, _, _, _, sockaddr in result:
            ips.add(sockaddr[0])
        return {"domain": domain, "ips": list(ips)}
    except socket.gaierror as e:
        return {"domain": domain, "error": str(e)}


# ============ 格式化输出 ============

def format_json(data: dict) -> str:
    """JSON格式化输出"""
    return json.dumps(data, ensure_ascii=False, indent=2)


def format_table(data: dict, title: str = None) -> str:
    """表格形式输出"""
    lines = []
    if title:
        lines.append(f"┌─ {title} {'─' * (40 - len(title))}┐")

    for key, value in data.items():
        key_cn = {
            "ipv4": "IPv4",
            "ipv6": "IPv6",
            "ip": "IP地址",
            "version": "版本",
            "city": "城市",
            "region": "省份/地区",
            "country": "国家",
            "country_code": "国家代码",
            "continent_code": "大洲代码",
            "latitude": "纬度",
            "longitude": "经度",
            "timezone": "时区",
            "offset": "UTC偏移",
            "isp": "ISP",
            "asn": "ASN",
            "currency": "货币",
            "currency_name": "货币名称",
            "domain": "域名",
            "ips": "解析结果",
            "error": "错误",
        }.get(key, key)

        lines.append(f"│ {key_cn}: {value}")

    if title:
        lines.append("└" + "─" * 42 + "┘")

    return "\n".join(lines)


# ============ CLI 命令 ============

def cmd_local(args):
    """本地IP查询"""
    info = get_local_ip()
    if args.json:
        print(format_json(info))
    else:
        print(format_table(info, "📍 本地 IP"))


def cmd_public(args):
    """公网IP查询"""
    ip = get_public_ip()
    if args.json:
        print(json.dumps({"public_ip": ip}, ensure_ascii=False, indent=2))
    else:
        print(format_table({"public_ip": ip}, "🌐 公网 IP"))


# def cmd_info(args):
    """IP信息查询"""
    info = query_ip_info(args.ip)
    if args.json:
        print(format_json(info))
    else:
        print(format_table(info, f"ℹ️  IP 信息: {args.ip or '公网IP'}"))


def cmd_dns(args):
    """DNS检测"""
    results = check_dns()
    if args.json:
        print(format_json(results))
    else:
        print(format_table(results, "🔌 DNS 服务器状态"))


def cmd_connect(args):
    """网络连通性检测"""
    results = check_connectivity()
    if args.json:
        print(format_json(results))
    else:
        print(format_table(results, "🌍 网络可用性检测"))


def cmd_resolve(args):
    """域名解析"""
    result = resolve_domain(args.domain)
    if args.json:
        print(format_json(result))
    else:
        if "ips" in result:
            print(format_table({"解析结果": ", ".join(result["ips"])}, f"🔎 DNS: {args.domain}"))
        else:
            print(format_table(result, f"🔎 DNS: {args.domain}"))


def cmd_all(args):
    """完整检测"""
    print("=" * 50)
    print(f"🕐 检测时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    # 本地IP
    local_ip = get_local_ip()
    print(format_table(local_ip, "📍 本地 IP"))
    print()

    # 公网IP
    public_ip = get_public_ip()
    if public_ip:
        print(format_table({"public_ip": public_ip}, "🌐 公网 IP"))
        print()

    # DNS
    dns_results = check_dns()
    print(format_table(dns_results, "🔌 DNS 检测"))
    print()

    # 网络连通性
    conn_results = check_connectivity()
    print(format_table(conn_results, "🌍 网络连通性"))
    print("=" * 50)


# ============ 主入口 ============

def main():
    # 检查依赖
    if not REQUESTS_AVAILABLE:
        print("❌ 错误: 请先安装 requests 库", file=sys.stderr)
        print("   pip install requests", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(
        prog="ipdisp",
        description="MyIP CLI - 跨平台IP多功能查询工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  ipdisp local                 查看本地IP
  ipdisp public               查看公网IP
  ipdisp dns                  检测DNS
  ipdisp connect              检测网络连通性
  ipdisp resolve github.com  域名解析
  ipdisp all                  完整检测
        """
    )

    parser.add_argument("-j", "--json", action="store_true", help="JSON格式输出")
    parser.add_argument("-v", "--version", action="version", version="%(prog)s 1.1.0")

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # local
    p_local = subparsers.add_parser("local", help="查看本地IP")
    p_local.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # public
    p_public = subparsers.add_parser("public", help="查看公网IP")
    p_public.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # info (暂时禁用)
    # p_info = subparsers.add_parser("info", help="查看IP详细信息")
    # p_info.add_argument("ip", nargs="?", help="要查询的IP地址")
    # p_info.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # dns
    p_dns = subparsers.add_parser("dns", help="检测DNS服务器")
    p_dns.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # connect
    p_connect = subparsers.add_parser("connect", help="检测网络连通性")
    p_connect.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # resolve
    p_resolve = subparsers.add_parser("resolve", help="域名解析")
    p_resolve.add_argument("domain", help="要解析的域名")
    p_resolve.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    # all
    p_all = subparsers.add_parser("all", help="完整检测")
    p_all.add_argument("-j", "--json", action="store_true", help="JSON格式输出")

    args = parser.parse_args()

    if not args.command:
        # 默认执行完整检测
        cmd_all(args)
    else:
        # 执行对应命令
        commands = {
            "local": cmd_local,
            "public": cmd_public,
            "dns": cmd_dns,
            "connect": cmd_connect,
            "resolve": cmd_resolve,
            "all": cmd_all,
        }
        commands[args.command](args)


if __name__ == "__main__":
    main()