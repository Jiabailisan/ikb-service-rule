# ikb-service-rule

为 **iKuai Bypass（IKB）** 发布可直接订阅的裸域名与 CIDR 文本。数据统一来自 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat)，由 GitHub Actions 定时生成；路由器无需部署转换器。

## 分流定位

爱快负责将命中流量送入 OpenWrt，Clash/Mihomo 决定最终直连或代理。域名分为 Google、Microsoft、Apple、Other；IP 分为 CN、Google、Telegram。Apple 使用完整集合，AppleCN 等最终例外由 Clash 处理。本仓库只发布数据，不修改路由器配置。

## 订阅地址

| 域名组 | 地址 |
|---|---|
| Google | https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/google.txt |
| Microsoft | https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/microsoft.txt |
| Apple | https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/apple.txt |
| Other | https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/other.txt |

| IP组 | IPv4 | IPv6 |
|---|---|---|
| CN | [cn-v4.txt](rules/ip/cn-v4.txt) | [cn-v6.txt](rules/ip/cn-v6.txt) |
| Google | [google-v4.txt](rules/ip/google-v4.txt) | [google-v6.txt](rules/ip/google-v6.txt) |
| Telegram | [telegram-v4.txt](rules/ip/telegram-v4.txt) | [telegram-v6.txt](rules/ip/telegram-v6.txt) |

IP订阅使用Raw地址前缀 `https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/` 加表内路径。IPv4与IPv6分别导入相应模块；有IPv6数据不等于现有IKB运行模式已实现IPv6分流。

## Other包含什么

以 `geolocation-!cn` 为基础，补入 Spotify、Telegram、YouTube、`category-ai-!cn`，再扣除Google/Microsoft/Apple已覆盖的域名及子域。允许部分国内服务或共享依赖进入Clash再判断，不做复杂的CN集合减法。Other不是所有未命中流量的默认路由。Games与Entertainment整类只参与覆盖审计，不自动并入，因为包含大量国内业务；并非合并整个geosite。

## IKB接入示例

将以下段落合并进已有配置；保留现有登录、代理、定时、容量等设置。

```yaml
stream-domain:
  - tag: SvcGoogle
    interface: wan2
    src-addr: 192.168.50.2-192.168.50.254
    url: https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/google.txt
  - tag: SvcMS
    interface: wan2
    src-addr: 192.168.50.2-192.168.50.254
    url: https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/microsoft.txt
  - tag: SvcApple
    interface: wan2
    src-addr: 192.168.50.2-192.168.50.254
    url: https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/apple.txt
  - tag: SvcOther
    interface: wan2
    src-addr: 192.168.50.2-192.168.50.254
    url: https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/other.txt
```

接口与源范围需按实际网络调整。IP数据可用于自定义ISP或IP分组，但出口/负载规则应另行配置：CN直连、Google/Telegram送OpenWrt。替换旧IP分类前先处理负载规则引用；更改tag也需核对旧表残留。避免未备份直接全量清理。

## 自动更新与校验

- 每日UTC21:15（台北/北京时间05:15），支持Actions手动运行；计划任务可能延迟。
- 所有源固定同一个上游提交，记录源与输出SHA-256。
- 域名转换`+.`格式、去重排序；IP严格校验并按同类同地址族无损聚合。
- 拒绝未知格式与空源；单组较上一版减少超过30%时中止。
- 只有完整任务成功才提交输出，失败保留远端上一版。
- [manifest](rules/manifest.json)记录分类数量、来源、IP交集和覆盖差异。

## 匹配语义与已知边界

裸域名转换会丢失精确与后缀匹配的区别，不等价于无损导出完整geosite；未实现全部classical正则/关键词规则的转换。固件域名匹配、单标签域名接收、API请求大小与IPv6转发路径需在部署时验证。规则数量不等于服务完整度，数据文件本身不保证最终出口。

## 开发

仅Python标准库，建议Python3.12：
```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
PYTHONDONTWRITEBYTECODE=1 python3 scripts/build.py
```

工作流需要仓库Contents写权限以提交生成结果。无需存储路由器账号或API密钥，不要上传实际设备配置。

## 数据来源与许可

所有规则来源于MetaCubeX/meta-rules-dat及其引用数据，来源链接与固定提交见manifest。数据及衍生产物遵循相应上游许可与归属要求；本仓库不对上游数据重新授权。
