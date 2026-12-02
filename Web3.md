## <font style="color:rgb(0,0,0);">数字货币交易所</font>
**<font style="color:rgb(0,0,0);">技术栈：</font>**<font style="color:rgb(0,0,0);">Java 11,SpringCloud Alibaba, Nacos, Sentinel, Redis + RocketMQ, Seata, MySql, Web3j </font>

**<font style="color:rgb(0,0,0);">项目描述：</font>**<font style="color:rgb(0,0,0);">这是一个基于微服务架构构建的高可用、高并发的数字货币交易平台。除币币交易外，后期主 导接入了永续合约交易系统，支持多币种合约与最高100倍杠杆，为全球用户提供现货与衍生品一站式交 易服务。 </font>

**<font style="color:rgb(0,0,0);">项目亮点与个人贡献： </font>**

**<font style="color:rgb(0,0,0);">核心交易与支付模块：</font>**<font style="color:rgb(0,0,0);">独立负责会员、财务及支付网关服务。设计并实现了用户多币种资产账户体系与 </font>

<font style="color:rgb(0,0,0);">统一的支付订单流程，处理用户充值、提现与内部资金划转。 </font>

**<font style="color:rgb(0,0,0);">支付清结算与对账：</font>**<font style="color:rgb(0,0,0);">负责每日清结算系统的开发，自动化处理交易手续费归集、资金费用结算等任务， </font>

<font style="color:rgb(0,0,0);">并通过异步对账核心，核对链上充值记录与系统入账记录，保障资金零差错。 </font>

**<font style="color:rgb(0,0,0);">多层次实时风控引擎：</font>**<font style="color:rgb(0,0,0);">主导设计并实现了一套从用户层到系统层的实时风控体系。 </font>

**<font style="color:rgb(0,0,0);">1）用户层：</font>**<font style="color:rgb(0,0,0);">基于 Redis 实现毫秒级保证金率计算，实时监控用户仓位风险。通过风险校验拦截器 </font>

<font style="color:rgb(0,0,0);">，在下单、加仓等关键操作前进行预检查。 </font>

**<font style="color:rgb(0,0,0);">2）业务层：</font>**<font style="color:rgb(0,0,0);">开发自动强平服务。当价格波动触发强平时，通过 Kafka 驱动强平工作流，采用“减 </font>

<font style="color:rgb(0,0,0);">仓 -> 强平”的阶梯式平仓策略，在市场流动性枯竭时优先尝试减仓，再将剩余仓位送入强平引擎，将 </font>

<font style="color:rgb(0,0,0);">穿仓损失降低了约40%。 </font>

**<font style="color:rgb(0,0,0);">3）系统层：</font>**<font style="color:rgb(0,0,0);">集成Drools规则引擎，将黑名单地址、异常交易行为模式（如高频小额试单、自成交 </font>

<font style="color:rgb(0,0,0);">）等风控规则配置化、动态化，实现风险策略的快速迭代与热更新。 </font>

**<font style="color:rgb(0,0,0);">核心交易模块开发：</font>**<font style="color:rgb(0,0,0);">独立负责会员与财务服务，设计并实现了用户资产账户体系与统一的保证金风控体 </font>

<font style="color:rgb(0,0,0);">系，有效防止了并发场景下的资产超卖与透支。 </font>

**<font style="color:rgb(0,0,0);">永续合约引擎开发：</font>**<font style="color:rgb(0,0,0);">负责永续合约交易后端核心模块，包括订单撮合、实时风险与强平引擎开发。通 </font>

<font style="color:rgb(0,0,0);">过 Redis 实现毫秒级仓位盈亏计算，并利用 RocketMQ 可靠消息驱动强平流程，成功将强平触发至执行 的延迟控制在100毫秒内。 </font>

**<font style="color:rgb(0,0,0);">性能优化实践：</font>**<font style="color:rgb(0,0,0);">针对高频查询场景，引入 JetCache 实现本地+远程多级缓存，将用户资产与合约仓位 </font>

<font style="color:rgb(0,0,0);">查询响应时间从50ms降低至5ms以内。 </font>

**<font style="color:rgb(0,0,0);">分布式事务落地：</font>**<font style="color:rgb(0,0,0);">在资金划转与合约资金费用结算场景中，成功落地 Seata AT模式，保证了跨服务资 </font>

<font style="color:rgb(0,0,0);">金操作的数据一致性。</font>

<font style="color:rgb(0,0,0);"></font>

## NFT 盲盒发行与二级市场交易系统
技术栈：Java 8、Spring Cloud、Redis、Elasticsearch、Web3j、Kafka

项目背景：提供 NFT 盲盒发售、二级市场交易、属性/稀有度检索等能力，包含链上数据同步、搜索检索与活动级高并发承载。

**项目职责：**

- 负责链上事件抓取与索引链路：基于 Web3j 扫描 Transfer 等事件，结合 tokenURI 抓取 IPFS 元数据，完成数据清洗建模并写入 Elasticsearch。

- 负责盲盒发售链路的并发控制与削峰：库存扣减、请求排队、顺序化处理与失败兜底。

- 负责交易监控与风控告警：监听市场合约成交事件，识别异常模式并输出告警与运营指标。

**项目亮点：**

- 链上/链下数据融合检索：将链上所有权与链下元数据统一建模到 ES，支持属性筛选等复杂查询，查询延迟稳定在毫秒级。

- 高并发抢购抗压：Redis Lua 脚本实现库存扣减原子化，Kafka 削峰填谷并顺序消费，成功支撑单次活动超 5 万人的瞬时并发请求。

- 风控与可观测：实时监听 OrderMatched 等事件，对同地址频繁买卖等异常行为报警，为运营提供风控抓手与审计依据。
