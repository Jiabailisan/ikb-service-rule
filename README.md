# ikb-service-rule

适用于 [iKuai Bypass](https://github.com/joyanhui/ikuai-bypass) 的域名与 IP 订阅，主要采用 [MetaCubeX/meta-rules-dat](https://github.com/MetaCubeX/meta-rules-dat) 数据，结合历史兼容基线与直连清单，每日自动更新。

## 域名订阅

每行一个域名，去重并排序。

| 分组 | 内容 | 订阅地址 |
|---|---|---|
| Google | Google 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/google.txt) |
| Microsoft | Microsoft 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/microsoft.txt) |
| Apple | Apple 服务域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/apple.txt) |
| Other | 其他海外服务及相关依赖，涵盖社交、影音、AI 等 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/other.txt) |
| Direct | 国内软件镜像、Docker／GitHub 加速服务、公共 Tracker 和手工 PT 域名 | [订阅](https://raw.githubusercontent.com/Jiabailisan/ikb-service-rule/main/rules/direct.txt) |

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

上游分类含少量单标签条目（如 `google`、`apple`），部分 iKuai 固件会以「参数错误」拒绝整批规则。生成时已过滤此类条目并记录在 manifest，避免单条无效数据导致整组分片写入失败。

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

- [镜像清单](overrides/mirrors-direct.txt)：国内高校、云厂商、包仓库，以及面向国内访问的 Docker／GitHub 加速域名。
- [PT 补充清单](overrides/trackers-direct.txt)：手工维护 PT 站点与 Tracker 主机名。
- [公共 Tracker 源](https://cf.trackerslist.com/all.txt)：每日自动提取域名，与手工清单合并。

每行填写一个完整主机名，支持 `#` 注释。Tracker 仅保存主机名，announce 路径和 passkey 不入表；字面 IP 单独记录在 manifest。Direct 从四个代理组中精确移除同名域名。

在 IKB 中将 Direct 订阅设置到直连出口，其余四组设置到所需分流出口，名称使用裸名称即可。

历史兼容域名保存在 [基线](baseline/proxy.txt)，每次构建检查其完整保留于代理组或显式 Direct 中。