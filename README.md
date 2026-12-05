# ikb-service-rule

适用于 [iKuai Bypass](https://github.com/joyanhui/ikuai-bypass) 的域名与 IP 订阅，统一采用 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 数据，每日自动更新。

## 域名订阅

每行一个域名，去重并排序。

| 分组 | 内容 | 订阅地址 |
|---|---|---|
| Google | Google 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/google.txt) |
| Microsoft | Microsoft 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/microsoft.txt) |
| Apple | Apple 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/apple.txt) |
| Other | 其他海外服务及相关依赖，涵盖社交、影音、AI 等 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/other.txt) |

Other 基于 `geolocation-!cn`，补充 Spotify、Telegram、YouTube 和 `category-ai-!cn`，与三个独立服务组按完整域名精确去重。

## IP 订阅

每行一个 CIDR，按地址族分别生成并聚合网段。

| 分组 | IPv4 | IPv6 |
|---|---|---|
| CN | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/cn-v4.txt) | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/cn-v6.txt) |
| Google | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/google-v4.txt) | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/google-v6.txt) |
| Telegram | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/telegram-v4.txt) | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/ip/telegram-v6.txt) |

## 使用

将订阅地址填入 IKB 的域名分流、自定义 ISP 或对应 IP 分组配置，按需设置源地址和出口。IPv4、IPv6 使用各自对应的模块。

域名输出按完整主机名精确匹配设计，根域名不代表其子域。上游 `+.` 后缀条目仅输出基础域名，不自动枚举子域；显式子域完整保留。Apple 合并上游 AppleCN 的已知主机名。

## 自动更新

- 每日 **05:15（UTC+8）** 更新，支持 GitHub Actions 手动运行。
- 每次构建使用同一个上游提交，校验格式、去重并记录 SHA-256。
- 检测到空源、异常格式或条目骤减时停止发布，保留上一版。
- 分类数量、数据来源及校验信息见 [manifest](rules/manifest.json)。

## 开发

使用 Python 3.12，无第三方依赖：

```sh
python -m unittest discover -s tests -v
python scripts/build.py
```

## 来源

感谢 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 及其上游项目。规则数据遵循相应上游许可与归属要求。
## 直连表维护

编辑 `overrides/mirrors-direct.txt`（镜像站）与 `overrides/trackers-direct.txt`（Tracker），每行一个完整主机名，支持 # 注释。仅填写域名，避免加入URL、路径和passkey。提交后Actions自动生成 [Direct订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/direct.txt)，并从四个代理组中精确移除同名域名。镜像清单收录国内高校和云厂商软件镜像及包仓库。Tracker每日从 https://cf.trackerslist.com/all.txt 提取完整主机名，与手工补充合并。只发布域名，不发布announce路径；字面IPv4/IPv6单独记录在manifest，域名订阅不处理这些地址。公共Tracker列表不保证涵盖私有PT Tracker，可在手工清单补充域名。

旧代理域名基线保存在 `baseline/proxy.txt`，包含已核验的GFW与MyBypass有效条目快照；缺失项自动补入Other。异常的-del标记单独记录在来源清单。构建校验所有基线域名都保留在代理表或显式Direct中，避免覆盖回退。主分类和IP仍跟随MetaCubeX，历史基线作为兼容补充。
