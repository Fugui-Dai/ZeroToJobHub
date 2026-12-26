# MyBatis 与 MyBatis-Plus 实战精通（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`MyBatis 3.5.x · MyBatis-Plus 3.5.x` · 核验 `2026-12`）：[MyBatis 3 官方文档](https://mybatis.org/mybatis-3/) · [MyBatis-Plus 官方文档](https://baomidou.com/) · [PageHelper 文档](https://pagehelper.github.io/)
> *安全红线：**永远警惕 `${}` SQL 注入！** 动态表名/排序列必须做严格白名单校验，所有业务值一律使用 **`#{}`** 预编译占位符！*

> **课程拆分说明**：本课**独立聚焦 MyBatis / MyBatis-Plus 持久层**。如需先补 Java 语言请看 [《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)；如需整合 Spring Boot 请看 [《Spring Boot 实战》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)；老 100 课合集仍保留在 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。

## 阶段一：MyBatis 入门与安全铁律（第 1–6 课）

### 第 1 课 `【核心必学】` 为什么从 JDBC 升级到 MyBatis？（可控 SQL 的甜点）
手写原生 JDBC 就像“吃顿饭还得自己劈柴生火洗碗”——每查一张表都要手写取连接、拼 `PreparedStatement`、逐列 `rs.getString()`、层层 `finally` 关流，90% 都是重复样板代码；而 Hibernate/JPA 那种全自动 ORM 又像“盲盒预制菜”，遇到复杂多表统计时生成一长串低效 SQL，想调优都无从下手。**MyBatis 正好卡在“半自动甜点区”**：SQL 性能全由你亲手掌控，脏活累活（参数绑定、结果集自动封装成 Java 对象、连接归还）全交给框架！

**典型演进对比**：
```java
// 过去 JDBC：15 行样板代码才能把 ResultSet 塞进 User 对象
// 现在 MyBatis：接口定义一句话 + XML 里写清晰可控的 SQL
User findById(@Param("id") Long id);
```
- **适用判断**：国内高并发互联网、电商账务、复杂报表后台几乎清一色选 **MyBatis + MyBatis-Plus** 组合——既省 CRUD 体力，又能随时精细优化索引与执行计划。
- **新手踩坑点**：把 MyBatis 当成“不用学 SQL 的偷懒工具”，结果线上写出全表扫描慢查询，记住：**懂 SQL 才能发挥 MyBatis 的真正威力！**

### 第 2 课 `【核心必学】` 核心组件：`SqlSessionFactory`、`SqlSession` 与 Mapper 动态代理
很多人初学纳闷：“我只写了个 `UserMapper` 接口，根本没写 `implements UserMapper` 的实现类，怎么就能直接调方法查数据库？”秘密就在 **JDK 动态代理**！可以把 `SqlSessionFactory` 想成“总调度中心”（全局单例），每次请求领一张“单次工牌” `SqlSession`（线程不安全，用完必关），当你调用 `userMapper.selectById(1)` 时，代理对象拿着“接口全限定名 + 方法名”去 XML 字典里翻出对应 SQL 执行。

**三处必须严丝合缝的对应关系**：
```xml
<!-- UserMapper.xml：namespace 必须等于接口全类名，id 必须等于方法名 -->
<mapper namespace="com.demo.mapper.UserMapper">
  <select id="selectById" resultType="com.demo.entity.User">
    SELECT id, user_name, status FROM sys_user WHERE id = #{id}
  </select>
</mapper>
```
- 在 Spring Boot 中，`MapperScannerConfigurer`（`@MapperScan("com.demo.mapper")`）会自动把代理对象注册成 Bean，并由 `SqlSessionTemplate` 自动管理线程安全的 `SqlSession` 开关。
- **新手踩坑点**：① Mapper 接口里写了**方法重载**（同名不同参），XML 的 `id` 无法区分，启动立刻报重复定义；② 手动脱离 Spring 用原生 `SqlSession` 时忘了 `try-with-resources` 关闭，很快把数据库连接池抽干卡死。

### 第 3 课 `【核心必学】` 全课第一生死线：`#{}` vs `${}`！
这是 MyBatis 面试必考、生产环境最容易出 P0 安全事故的生死红线！把 **`#{}`** 想成“银行防弹玻璃里的递物槽”——无论用户往里塞多恶毒的字符，都会被 `PreparedStatement` 当成纯参数值放进 `?` 占位符，绝不会改变 SQL 结构；而 **`${}`** 则是“直接把陌生人传来的纸条贴进指令里执行”，攻击者输个 `' OR 1=1 --` 就能拖库甚至删表！

**正确安全用法示范**：
```java
// 仅当必须动态传排序列时，先在 Java 层做严格白名单映射！
private static final Map<String, String> SORT_WHITELIST = Map.of(
    "created", "created_at", "amount", "total_amount"
);
String safeCol = SORT_WHITELIST.getOrDefault(reqSort, "id");
String safeDir = "asc".equalsIgnoreCase(reqDir) ? "ASC" : "DESC";
// 只有校验通过后的内部常量，才允许在 XML 中写 ORDER BY ${safeCol} ${safeDir}
```
- 所有查询条件值、模糊搜索词、分页数**100% 一律使用 `#{}`**，模糊查询写成 `LIKE CONCAT('%', #{kw}, '%')`。
- **新手踩坑点**：图省事在模糊查询里写 `LIKE '%${kw}%'` 或在 `IN (${ids})` 里直接拼前端传来的逗号字符串，安全扫描一跑全是高危 SQL 注入漏洞！

### 第 4 课 `【核心必学】` XML 映射与驼峰自动转换
数据库建表规范用下划线（`user_name`、`create_time`），Java 实体类规范用小驼峰（`userName`、`createTime`），两套命名像“英式插座配美式插头”。不用傻傻给每个字段写 `AS userName` 别名，打开 MyBatis 的驼峰自动映射开关，转换器立刻自动对齐！

**核心配置与多参数写法**：
```yaml
# application.yml（MyBatis-Plus 用 mybatis-plus.configuration）
mybatis-plus:
  configuration:
    map-underscore-to-camel-case: true # 默认已开启，原生 MyBatis 需显式打开！
```
```java
// 多个参数务必全部显式加上 @Param，XML 里直接按名字取，清晰不出错！
List<User> listByRoleAndStatus(@Param("role") String role, @Param("status") Integer status);
```
- 当字段名实在和属性名完全对不上（如历史老表 `u_nm` → `userName`）时，再定义 `<resultMap>` 显式映射。
- **新手踩坑点**：① 多参数接口忘加 `@Param`，XML 里写 `#{role}` 直接报错 `Parameter 'role' not found. Available parameters are [arg1, arg0, param1, param2]`；② 误以为自定义 `resultMap` 也会自动把未声明的字段全部驼峰映射（遇到复杂嵌套映射时建议把关键列都显式写全）。

### 第 5 课 `【核心必学】` 主键回填（`useGeneratedKeys`）与 Oracle `selectKey`
向订单表插入一条新订单后，紧接着要插订单明细表——此时你急需刚生成的自增订单 `id`。如果不做主键回填，你还得再查一次库，既多一次网络往返又容易并发串号。开启主键回填就像“在窗口办完证，柜员当场把新生成的编号写回你手里的申请表”。

**MySQL/PG 与 Oracle 两种标准写法**：
```xml
<!-- 1. MySQL / PostgreSQL 自增主键（最常用） -->
<insert id="insertOrder" useGeneratedKeys="true" keyProperty="id">
  INSERT INTO t_order(order_no, amount) VALUES (#{orderNo}, #{amount})
</insert>

<!-- 2. Oracle 老库（通过序列 Sequence 提前拿 ID） -->
<insert id="insertOrderOracle">
  <selectKey keyProperty="id" resultType="long" order="BEFORE">
    SELECT seq_order.NEXTVAL FROM DUAL
  </selectKey>
  INSERT INTO t_order(id, order_no) VALUES (#{id}, #{orderNo})
</insert>
```
- **注意返回值误区**：`insertOrder(order)` 方法的 `int` 返回值是**受影响的行数（通常是 `1`）**，真正的新主键已被回填到入参对象 **`order.getId()`** 里了！
- **新手踩坑点**：① 新手误把 `int id = mapper.insertOrder(order)` 的返回值当成了新主键（永远拿到 `1`！）；② 使用 MyBatis-Plus 时实体主键漏标 `@TableId(type = IdType.AUTO)`，结果被自动填了一长串 19 位雪花算法 ID。

### 第 6 课 `【核心必学】` 开启 SQL 日志与参数打印排查
调数据库 Bug 不看真实发出去的 SQL，就像“闭着眼睛修水管”。开发阶段务必打开 MyBatis 日志输出，亲眼盯着终端里的 `Preparing:`（预编译 SQL）、`Parameters:`（真实参数与类型）和 `Total:`（返回行数），90% 的查不到数据、类型不匹配问题 3 秒现形！

**开发期一键配置（按环境隔离！）**：
```yaml
# 仅放在 application-dev.yml，切忌污染生产配置！
mybatis-plus:
  configuration:
    log-impl: org.apache.ibatis.logging.stdout.StdOutImpl
# 更推荐接入 Slf4j，按 Mapper 包路径精细控日志级别：
logging:
  level:
    com.demo.mapper: debug
```
- **生产红线**：线上环境必须把 Mapper 日志调回 `INFO/WARN`，**严禁打印全量 SQL 与明文敏感参数**（手机号、身份证、密码哈希写进磁盘日志不仅拖垮 IO，还直接违反数据安全合规）。
- **新手踩坑点**：① 把 `StdOutImpl` 写进了公共 `application.yml` 一起推到生产环境，高并发下 `System.out` 同步锁直接把吞吐打崩；② 只看 SQL 不看 `Parameters` 里的类型括号，比如 `123(String)` 拿去查 `BIGINT` 索引列引发隐式类型转换导致索引失效。

<details>
<summary>自测：模糊查询 LIKE 写成 '%${keyword}%' 有什么致命风险？正确安全写法是什么？</summary>
会直接触发 SQL 注入攻击！正确写法：WHERE name LIKE CONCAT('%', #{keyword}, '%')，并在业务层额外转义用户输入中的 % 与 _ 通配符。
</details>

## 阶段二：动态 SQL 与复杂结果映射（第 7–12 课）

### 第 7 课 `【核心必学】` `<if>`、`<where>` 与 `<trim>` 自动消 `AND`
后台管理列表页动辄七八个可选筛选项：今天只选了状态，明天只填了日期。要是手写 `WHERE 1=1` 拼条件虽能跑但难看且有时干扰优化器；用 MyBatis 的 **`<where>` 标签**就像“自带智能剪刀的排版员”——有条件才自动补 `WHERE`，并悄悄剪掉第一个条件开头多余的 `AND` 或 `OR`。

**必背避坑写法**：
```xml
<select id="searchOrders" resultType="Order">
  SELECT id, order_no, status FROM t_order
  <where>
    <!-- ✅ 字符串判非空且非空白 -->
    <if test="orderNo != null and orderNo != ''">AND order_no = #{orderNo}</if>
    <!-- ✅ 数值类型（Integer/Long/BigDecimal）绝不能写 != ''！只判 != null！ -->
    <if test="status != null">AND status = #{status}</if>
  </where>
</select>
```
- **底层真相**：`<where>` 本质上就是 `<trim prefix="WHERE" prefixOverrides="AND |OR ">` 的语法糖。
- **新手踩坑点**：全网头号经典隐形 Bug——给 `Integer status` 写了 `<if test="status != null and status != ''">`！MyBatis 底层 OGNL 表达式会把数字 **`0 == ''` 判定为 `true`**，导致前端传“待支付 `status=0`”时该条件被静默吞掉，把整张表全查出来了！

### 第 8 课 `【核心必学】` `<foreach>` 批量查询与空集合爆炸防坑
按一批用户 ID 查资料（`WHERE id IN (1, 2, 3)`）时，`<foreach>` 就像“自动穿串机”，按指定分隔符把集合元素拼成合法的括号列表。但机器最怕“空袋子”——如果上游传进来一个空 `List`（`ids.isEmpty()`），`<foreach>` 会直接拼出 **`WHERE id IN ()`**，数据库当场炸语法错误！

**双重防爆标准模板**：
```java
// 1. Java Service 层前置拦截（最省数据库往返！）
if (CollectionUtils.isEmpty(ids)) {
    return Collections.emptyList();
}
```
```xml
<!-- 2. XML 层加防御性判断，防止其他调用方绕过 Service 直接炸库 -->
<select id="listByIds" resultType="User">
  SELECT id, name FROM sys_user
  <where>
    <choose>
      <when test="ids != null and ids.size() > 0">
        id IN
        <foreach collection="ids" item="id" open="(" separator="," close=")">#{id}</foreach>
      </when>
      <otherwise>1 = 0</otherwise>
    </choose>
  </where>
</select>
```
- **数量上限提醒**：`IN (...)` 单次元素超过 **500–1000 个** 时（Oracle 甚至硬限 1000），务必按每批 500 条分片查询再合并！
- **新手踩坑点**：① 接口参数为单个 `List` 且未加 `@Param("ids")` 时，`<foreach collection="ids">` 会报错，必须加 `@Param("ids")` 或写 `collection="list"`；② 忘判空直接执行导致线上批量接口偶发 SQLSyntaxErrorException。

### 第 9 课 `【核心必学】` `<choose>`、`<set>` 与 `<sql>` 片段复用
实际业务常遇到三类刚需：“多选一分支逻辑”、“只更新前端改过的字段”、“十几条查询语句共用同一串 20 个列名”。MyBatis 用 **`<choose>`（等价 Java `switch`）**、**`<set>`（自动剔除末尾多余逗号）** 和 **`<sql>` + `<include>`** 帮你把 XML 写得像模块代码一样清爽。

**三合一实战示范**：
```xml
<!-- 1. 抽离复用字段，坚决告别 SELECT * ！ -->
<sql id="BaseCols">id, order_no, user_id, status, amount</sql>

<!-- 2. <set> 自动去掉最后一个赋值语句尾部的逗号 -->
<update id="updateSelective">
  UPDATE t_order
  <set>
    <if test="status != null">status = #{status},</if>
    <if test="remark != null">remark = #{remark},</if>
  </set>
  WHERE id = #{id}
</update>
```
- `<choose><when test="...">...</when><otherwise>...</otherwise></choose>` 保证多个条件里**最多只命中第一条成立的分支**，适合“优先按手机号查，其次按邮箱查，否则按默认排序”的场景。
- **新手踩坑点**：① `<set>` 里所有 `<if>` 都不成立时，会拼出非法 SQL `UPDATE t_order WHERE id = 1` 报错（调用前务必校验至少有一个变更字段，或固定更新 `update_time = NOW()`）；② 贪图省事写 `SELECT *`，数据库一加个大字段 `TEXT` 备注列，全系统查询网络流量瞬间暴涨！

### 第 10 课 `【核心必学】` `resultMap` 与关联查询（`association` / `collection`）
一张订单下面挂着 1 个收货地址（一对一 `association`）和 N 件商品明细（一对多 `collection`）。`resultMap` 就像“快递拆箱拼装说明书”，教你把数据库里扁平的表格行组装成带嵌套对象和子列表的树形 Java VO。

**警惕“1 + N 查询风暴”**：
```xml
<resultMap id="OrderDetailMap" type="OrderVO">
  <id property="id" column="o_id"/>
  <result property="orderNo" column="order_no"/>
  <!-- 嵌套结果映射：1 次 JOIN 查完内存组装，避免 N+1 次数据库交互！ -->
  <collection property="items" ofType="OrderItemVO">
    <id property="itemId" column="i_id"/>
    <result property="skuName" column="sku_name"/>
  </collection>
</resultMap>
```
- **两种写法天壤之别**：若在 `<collection select="findItemsByOrderId" column="id"/>` 里写子查询，查 100 条订单会触发 **1 次主查 + 100 次子查 = 101 次数据库 IO**（高并发瞬间打挂库！）；要么用单次 JOIN 嵌套结果，要么在 Java 里“查出 100 个订单 ID → 1 次 `IN` 批量查全部明细 → 内存 `Map` 组装”（2 次 SQL 搞定且天然兼容分页！）。
- **新手踩坑点**：多表 JOIN 时两张表都有 `id` 列却没起别名（如 `o.id AS o_id, i.id AS i_id`），MyBatis 无法区分导致嵌套集合只剩 1 条数据或主子 ID 串乱！

### 第 11 课 `【核心必学】` 跨库踩坑（MySQL vs Oracle `jdbcType`）
项目平时在本地 MySQL 跑得欢天喜地，一交付政企/银行客户切到 Oracle 库立刻炸出 **`无效的列类型: 1111`**！原因很简单：当你传一个 `null` 参数时，MySQL 驱动宽容地用 `JdbcType.OTHER`（编号 1111）也能猜过去，而 Oracle 驱动像“严苛的档案管理员”，不告诉它这个 `null` 属于什么列类型就拒绝入库！

**两种一劳永逸的解法**：
```xml
<!-- 写法 1：在可空字段上显式标明 jdbcType -->
INSERT INTO t_order(id, remark) VALUES (#{id}, #{remark, jdbcType=VARCHAR})
```
```yaml
# 写法 2（推荐全局兜底！）：把 MyBatis 默认空值类型改为 NULL
mybatis-plus:
  configuration:
    jdbc-type-for-null: 'null'
```
- **其他常见跨库差异**：MySQL 用 `LIMIT` 分页、Oracle 12c+ 用 `OFFSET ... FETCH`（老版本用 `ROWNUM`）；MySQL `CONCAT` 支持多参、Oracle `CONCAT` 只接受 2 个参数（拼接建议用 `||` 或在 XML 里配置 `databaseIdProvider` 区分库方言）。
- **新手踩坑点**：给数值列写错了 `jdbcType=VARCHAR` 或拼错大写（如写成 `varchar` 小写报错），记住 `jdbcType` 必须严格对应 `java.sql.Types` 里的全大写枚举名（`VARCHAR`、`BIGINT`、`DECIMAL`、`TIMESTAMP`）。

### 第 12 课 `【进阶精通】` 批量写入高性能姿势（`ExecutorType.BATCH`）
导入 5 万条 Excel 数据，如果在 `for` 循环里调 5 万次 `mapper.insert(row)`，相当于“寄 5 万件快递，每送 1 件快递员就单独开一次货车往返”，光网络来回延迟就耗掉 2 分钟！改用 **`ExecutorType.BATCH` 批处理模式** 或 **分批多值 `INSERT`**，把快递打包成每车 1000 件整车拉走，速度直接飙升 **10–30 倍**！

**生产级双保险配置**：
```properties
# 关键！MySQL JDBC URL 必须加上此参数，否则 BATCH 驱动层面仍是逐条发送！
jdbc:mysql://host:3306/db?rewriteBatchedStatements=true
```
```java
// MyBatis-Plus Service 层内置批量保存（底层已封装 BATCH + 按 1000 条分批提交！）
orderService.saveBatch(orderList, 1000);
```
- **为什么必须控制每批 500–1000 条**：单条多值 `INSERT` 如果一次塞 5 万行，极易撑破 MySQL 的 `max_allowed_packet` 上限并造成大事务长锁阻塞线上业务。
- **新手踩坑点**：① 开了 `ExecutorType.BATCH` 却忘了在连接串加 `rewriteBatchedStatements=true`，压测一看耗时毫无变化；② 在同一个 `BATCH` 会话里先插入一条记录又立刻去 `select` 它，因为还没 `flushStatements()` 落库导致查不到！

<details>
<summary>自测：在 MyBatis 动态 SQL 里写 &lt;if test="status != null and status != ''"&gt;，当 Java 传入 Integer status = 0 时会发生什么？</summary>
MyBatis 使用的 OGNL 表达式引擎会把数字 0 与空字符串 '' 的比较判为相等（0 != '' 返回 false），导致该条件被静默忽略！数值类型（Integer、Long、BigDecimal 等）在动态判断中只能写 status != null，绝不能加 != ''。
</details>

## 阶段三：缓存陷阱、插件与 MyBatis-Plus（第 13–19 课）

### 第 13 课 `【核心必学】` 一级缓存（`SqlSession` 级）与二级缓存的生产坑
缓存就像“书桌上的便签纸”：查过的答案抄在纸上，下次不用跑图书馆。MyBatis 的**一级缓存**贴在单次 `SqlSession` 桌上（默认开启）；**二级缓存**贴在同一个 Mapper `namespace` 的全办公室白板上（跨请求共享）。听起来很美，但在现代微服务里开二级缓存却是**顶级踩坑源**！

**为什么生产环境强烈建议关闭二级缓存**：
1. **多实例脑裂**：A 节点改了订单表清了本地缓存，B 节点 JVM 内存里的二级缓存毫不知情，继续返回旧金额；
2. **多表联查脏读**：`OrderMapper` 里联查了 `sys_user` 表，当 `UserMapper` 更新用户名时，`OrderMapper` 的二级缓存不会自动失效！
```yaml
mybatis-plus:
  configuration:
    cache-enabled: false          # 明确关闭二级缓存，跨服务缓存统一交给 Redis！
    local-cache-scope: statement  # 如遇同一事务内外部改库需读最新值，可降级为语句级
```
- **新手踩坑点**：在同一个 `@Transactional` 方法里连查两次同一条记录，中间别人（或另起新事务）改了库，因为命中了一级缓存导致第二次查出来的还是旧值，误以为“数据库事务出 Bug 了”。

### 第 14 课 `【进阶精通】` 分页原理（拦截器 `PageHelper` / MP `PaginationInnerInterceptor`）
千万别把 10 万条数据全查到 Java 内存里再 `subList` 假分页（JVM 当场 OOM）！MyBatis 分页插件的原理像“过安检时自动贴条码”——通过实现 `Interceptor` 接口拦截即将执行的 SQL，自动帮你拆成两条真物理 SQL：先发一条 `SELECT COUNT(1)` 算总条数，再给原 SQL 拼上 `LIMIT offset, size` 只取当前页。

**MyBatis-Plus 标准拦截器注册**：
```java
@Configuration
public class MybatisPlusConfig {
    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
        // 务必指定 DbType，否则每页查询都要解析方言损耗性能！
        interceptor.addInnerInterceptor(new PaginationInnerInterceptor(DbType.MYSQL));
        return interceptor;
    }
}
```
- **PageHelper 经典串线程防坑**：`PageHelper.startPage(1, 20)` 把分页参数塞进了当前线程的 **`ThreadLocal`**，如果后面因为某个 `if` 判断直接 `return` 没执行查询，这个残留的分页参数会污染**下一个复用该线程池线程的无辜请求**！原则：`startPage()` 下一行必须紧贴查询语句，中间零分支！
- **新手踩坑点**：用了 MyBatis-Plus 的 `selectPage()` 却忘了注册 `PaginationInnerInterceptor`，结果查出全表数据且 `total` 永远为 `0`！

### 第 15 课 `【核心必学】` 职场提效：`MyBatis-Plus` Lambda 条件构造器
手写普通 `QueryWrapper` 时写 `.eq("user_name", name)` 就像“盲打电话号码”——哪天重构把字段改名成 `nickname`，或者手滑少打个下划线，编译一路绿灯，上线一运行直接炸 `Unknown column`！**`LambdaQueryWrapper`** 利用 Java 方法引用，把列名检查提前到了**编译期**，改字段名 IDE 自动联动重构，彻底告别拼写低级错！

**优雅链式查询模板**：
```java
List<User> list = userMapper.selectList(
    Wrappers.<User>lambdaQuery()
        .select(User::getId, User::getUserName, User::getStatus) // 按需查列，拒用 SELECT *
        .eq(User::getStatus, 1)
        .likeRight(StringUtils.hasText(kw), User::getUserName, kw) // 只有 kw 非空才拼接条件！
        .between(start != null && end != null, User::getCreateTime, start, end)
        .orderByDesc(User::getId)
);
```
- **隐藏提效绝招**：所有条件方法的第一个参数都支持传布尔值 `condition`（如 `StringUtils.hasText(kw)`），比外层写一堆 `if (...) { wrapper.eq(...); }` 干净十倍！
- **新手踩坑点**：用 `.or()` 拼接混合条件时忘记加括号优先级，写成 `.eq(A).eq(B).or().eq(C)` 变成 `(A AND B) OR C` 查出越权数据！正确做法用嵌套 Lambda：`.eq(A).and(w -> w.eq(B).or().eq(C))`。

### 第 16 课 `【核心必学】` MyBatis-Plus 逻辑删除、自动填充与乐观锁 `@Version`
做企业级系统有三大高频脏活：删数据不能真 `DELETE`（留审计追踪）、每张表都要填 `create_time / update_time`、高并发改库存怕后提交的把先提交的覆盖掉。MyBatis-Plus 用三个内置能力像“流水线自动化机械臂”一样一次全包圆！

**三大能力标准标注**：
```java
@TableName("t_product")
public class Product {
    @TableId(type = IdType.AUTO)
    private Long id;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;   // 配合实现 MetaObjectHandler 自动注入
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;
    @TableLogic
    private Integer deleted;            // 删除自动改 UPDATE deleted=1，查询自动拼 deleted=0
    @Version
    private Integer version;            // 配合 OptimisticLockerInnerInterceptor 防并发覆盖
}
```
- **乐观锁执行原理**：更新时自动变成 `UPDATE t_product SET stock=9, version=2 WHERE id=1 AND version=1`，如果被别人抢先改了，影响行数为 `0`，业务层即可重试或提示“已被他人修改”。
- **新手踩坑点**：① **逻辑删除 + 唯一索引冲突**——给 `email` 建了唯一索引，逻辑删掉一条后重新注册同邮箱直接报唯一键冲突（解法：联合唯一索引 `UNIQUE(email, deleted)`，删时把 `deleted` 置为 `id` 或时间戳）；② 用自定义 XML 写查询时，**`@TableLogic` 不会自动帮你拼 `deleted = 0`**，必须手动补上！

### 第 17 课 `【核心必学】` 复杂 SQL 回归 XML！
很多新手迷上 MyBatis-Plus 后走火入魔，哪怕 4 张表关联加 `GROUP BY` 和子查询，也硬要用 `apply("EXISTS (SELECT ...)")` 往 Java 代码里塞，写得像一团没人敢碰的意大利面！老师傅定下的**团队黄金边界**：**单表常规 CRUD、简单条件筛选用 MyBatis-Plus 省 80% 体力；凡涉及 2 张以上表联查、聚合统计报表、复杂 `CASE WHEN` 或需要精细索引调优的 SQL，老老实实写回 MyBatis XML！**

**为什么复杂 SQL 必须回 XML**：
1. **可读性与评审**：XML 里能完整排版缩进、加注释，Code Review 和 DBA 审核一眼看清索引命中情况；
2. **无缝衔接动态条件**：直接复制出来替换参数就能扔进数据库客户端跑 `EXPLAIN` 分析执行计划；
3. **混用极顺畅**：你的 `OrderMapper extends BaseMapper<Order>` 同时拥有 MP 全部单表方法和你在 `OrderMapper.xml` 里写的自定义复杂查询，两不耽误！
- **新手踩坑点**：把复杂 SQL 用拼接字符串写在 `@Select("SELECT ... " + "WHERE ...")` 注解里，既不好换行维护，又极易在换行处少敲一个空格导致关键字粘连报语法错。

### 第 18 课 `【核心必学】` 常见 `BindingException` 5 秒排查
`org.apache.ibatis.binding.BindingException: Invalid bound statement (not found): com.demo.mapper.OrderMapper.selectStats`——这绝对是 MyBatis 新手见得最多的红字报错！翻译成大白话就是：“我拿着你的工牌去仓库找对应 SQL 说明书，翻遍柜子没找到！”别慌，按下面 **4 步 5 秒定位法** 逐一打勾，100% 药到病除：

**5 秒排查清单**：
1. **看编译产物（最常翻车！）**：打开 `target/classes` 目录，确认 `OrderMapper.xml` 真的被打进去了（如果 XML 放在 `src/main/java` 下而 Maven 没配 `<resources>` 过滤，打包时会被直接忽略！）；
2. **核对 YAML 扫描路径**：`mybatis-plus.mapper-locations: classpath*:/mapper/**/*.xml` 路径拼写是否与 `resources/mapper` 目录一致；
3. **核对 `namespace` 与 `id`**：XML 的 `namespace` 是否与 Mapper 接口**全类名一字不差**，标签 `id` 是否与方法名完全一致；
4. **看启动类注解**：是否加了 `@MapperScan("com.demo.mapper")` 或在接口上标了 `@Mapper`。
- **新手踩坑点**：在 `resources` 下建多层目录时错用点号建成了单个文件夹 `mapper.order` 而不是层级目录 `mapper/order`，结果通配符怎么扫都扫不到！

### 第 19 课 `【进阶精通】` 源码执行链路速记（面试加分）
懂了 MyBatis 内部怎么流转一条 SQL，不仅面试能秒杀对手，写自定义数据脱敏、多租户、SQL 耗时监控插件也像开了透视挂。把整个执行链路记成一条**“餐厅上菜 5 人流水线”**：

```text
SqlSession（前台经理，对外接单）
  └─▶ Executor（厨师长，管事务与一级/二级缓存调度）
        └─▶ StatementHandler（掌勺主厨，负责创建 PreparedStatement 与执行 SQL）
              ├─▶ ParameterHandler（配菜员，把 Java 参数按 #{ } 塞进 ? 占位符）
              └─▶ ResultSetHandler（摆盘员，把数据库 ResultSet 映射成 Java 对象）
```
- **插件拦截的秘密**：MyBatis 的 `Interceptor` 本质上是动态代理包装上面这 4 大核心对象（`Executor`、`StatementHandler`、`ParameterHandler`、`ResultSetHandler`）。比如分页插件就是拦截 `StatementHandler.prepare` 或 `Executor.query`，在发往数据库前偷偷改写 SQL！
- **新手踩坑点**：面试时把 `SqlSession` 记成支持拦截插件的 4 大对象之一（错！插件只能拦截后面那 4 位核心干活组件）。

<details>
<summary>自测：为什么在 Spring Cloud 多台服务器部署的微服务项目里，不推荐直接开启 MyBatis 自带的二级缓存？</summary>
二级缓存默认存在单机 JVM 内存中，A 机器更新了数据无法通知 B 机器缓存失效，多表联查更易产生难以排查的脏读。跨节点缓存应统一使用 Redis。
</details>

## 阶段四：性能审计与通关实战（第 20–22 课）

### 第 20 课 `【核心必学】` 多表联查防分页错乱（`collection` + `LIMIT` 巨坑）
这是老手也会栽跟头的经典暗坑：产品要“每页查 10 笔订单，并附带每笔订单下的所有商品明细”。你自信地把 `t_order LEFT JOIN t_order_item` 扔进分页插件加 `LIMIT 10`，结果前端反馈：“第一页怎么只返回了 3 笔订单？！”原因很残酷：**数据库是按连接后的明细总行数截断 10 行的**，这 10 行明细折叠合并完可能刚好只属于 3 笔主订单！

**工业界唯一正道——“两步法”查询**：
```java
// 第 1 步：只对主表做干净的单表分页，稳稳拿到准确的 10 条主订单 + 真实 total！
Page<Order> page = orderMapper.selectPage(new Page<>(pageNum, 10), wrapper);
List<Long> orderIds = page.getRecords().stream().map(Order::getId).toList();
if (orderIds.isEmpty()) return emptyResult;

// 第 2 步：1 次 IN 批量查出这 10 笔订单的全部明细，在内存中按 orderId 分组回填！
Map<Long, List<OrderItem>> itemMap = itemMapper.selectList(
    Wrappers.<OrderItem>lambdaQuery().in(OrderItem::getOrderId, orderIds)
).stream().collect(Collectors.groupingBy(OrderItem::getOrderId));
```
- **额外红利**：彻底消灭了大表 JOIN 产生的临时表排序开销，总 SQL 次数恒定为 2 次，无论每页 10 条还是 50 条都不触发 N+1！
- **新手踩坑点**：遇到这种分页少条数时，盲目把 `pageSize` 放大或把全表查回内存手动分页，数据量一过 10 万直接拖垮线上内存。

### 第 21 课 `【求职考证】` MyBatis 面试高频 5 问
背概念容易被面试官一追问就露底，记住这 5 道最高频考题的**“底层机制 + 实战反例”**答法，从容拿下持久层面试环节：

1. **`#{}` vs `${}` 区别**：`#{}` 走 `PreparedStatement` 预编译防注入；`${}` 是纯字符串拼接，仅在表名/排序列动态场景配合严格白名单才能用。
2. **一/二级缓存与分布式坑**：一级缓存是 `SqlSession` 级（同一事务内生效），二级缓存是 `namespace` 级；微服务多节点下二级缓存会导致跨机脏读与多表更新不失效，线上应关闭并改用 Redis。
3. **N+1 问题怎么解**：避免 `<collection select="..."/>` 嵌套子查询；不分页场景用单次 `JOIN` 结果映射，分页场景一律用“主表分页 + 批量 `IN` 内存回填”两步法。
4. **`BindingException` 排查顺序**：查 `target/classes` 是否打进 XML → 查 `mapper-locations` → 查 `namespace/id` 拼写 → 查 `@MapperScan`。
5. **MyBatis-Plus 适用边界**：单表 CRUD 优先 `LambdaQueryWrapper` 防字段拼错，多表复杂统计坚决回归 XML，绝不在 Java 里硬拼长串 SQL 字符串。
- **新手踩坑点**：被问到“如何用 MyBatis-Plus 把某字段改成 `NULL`”时答 `updateById`，忘了默认策略会忽略 `null` 属性，正解是 `LambdaUpdateWrapper.set(Col, null)`！

### 第 22 课 `【通关实战】` 搭建 Spring Boot + MyBatis-Plus 订单查询模块
纸上得来终觉浅，把整门课的攻防技巧浓缩进一个可直接放进真实项目的**订单查询与统计模块**，按下面 4 步搭建并验收：

**模块清单与核心防线**：
1. **单表分页查询（`LambdaQueryWrapper`）**：注册 `PaginationInnerInterceptor(DbType.MYSQL)`，支持按订单状态（验证传 `0` 生效！）、创建时间区间、订单号右模糊 `likeRight`（走索引）分页查询，禁止返回多余敏感列；
2. **防注入动态排序**：前端传 `sortField` 与 `sortDir`，经 `Map` 白名单严格校验映射后，再传给 XML 的 `ORDER BY ${safeCol} ${safeDir}`；
3. **多表报表回归 XML**：在 `OrderMapper.xml` 编写“按日期与状态聚合订单总额”的统计 SQL，并支持批量状态列表 `<foreach>` 查询（入参为空列表时不报错）；
4. **安全置空与乐观锁**：提供“清空订单备注”接口（使用 `LambdaUpdateWrapper.set(Order::getRemark, null)`）和带 `@Version` 的库存/状态并发更新。
- **新手踩坑点**：① 写动态模糊查询写成 `.like(kw)` 生成 `'%kw%'` 导致最左前缀索引失效，订单号前缀查询优先用 `.likeRight(kw)`；② 忘记在生产配置文件关闭 `StdOutImpl` 明文 SQL 日志。

<details>
<summary>自测：为什么一对多（如订单 LEFT JOIN 订单明细）的联表查询不能直接套用分页插件（LIMIT）？正确做法是什么？</summary>
数据库执行 LIMIT 是按连接后的子表明细总行数截断的，折叠成主表订单对象后实际返回的主表条数会小于期望的 pageSize 且总条数失真。正确做法是“两步法”：先对主表单独分页查出当页订单与主表 ID 列表，再用 1 条 IN 查询批量拉取对应明细并在内存中按 orderId 分组回填。
</details>

## 附录
### 附录 A 常见异常速查
- **`Invalid bound statement (not found)`**：XML 没打进 `target/classes` 或 `namespace/id` 拼错。
- **`TooManyResultsException`**：返回对象但 SQL 查出 >1 行（查脏数据或加条件）。
- **`ORA-无效的列类型 1111`**：Oracle 传 `null` 补 `jdbcType=...`。

### 附录 B 5 大生产红线
1. 任何用户输入用 `${}` 拼接 SQL。
2. 未判空直接进 `<foreach>`。
3. 多表 `collection` 联查直接套分页插件。
4. 分布式环境盲开 MyBatis 二级缓存。
5. `if test` 对数字 `0` 误判成 `!= ''`。

## 附录 C：MyBatis 与 MyBatis-Plus 生产安全代码模板

### 1. 参数化防注入铁律：`#{}` vs `${}`
```xml
<!-- ✅ 安全：预编译占位符 -->
<select id="findByEmail" resultType="User">
  SELECT id, email, name FROM users WHERE email = #{email}
</select>
<!-- ❌ 致命：字符串直拼，允许 SQL 注入！${} 仅能配合白名单校验动态列名/排序方向！ -->
```

### 2. 修复经典 `<if test>` 数字 `0` 误判坑！
```xml
<!-- ❌ 当 status == 0 时，OGNL 把 0 == '' 判为 true 导致条件被静默跳过！ -->
<if test="status != null and status != ''">AND status = #{status}</if>
<!-- ✅ 数值类型只判 != null！ -->
<if test="status != null">AND status = #{status}</if>
```

### 3. MyBatis-Plus `LambdaQueryWrapper` + 乐观锁更新
```java
// 编译器检查字段名，杜绝手写列名拼错！
var page = userMapper.selectPage(
    new Page<>(1, 20),
    Wrappers.<User>lambdaQuery()
            .eq(User::getStatus, 1)
            .likeRight(StringUtils.hasText(kw), User::getName, kw) // 左模糊走索引，避免 '%kw%'
            .orderByDesc(User::getId)
);
```
> **⚠️ 大坑**：`updateById` 默认忽略 `null` 字段；想把某字段明确清空为 `NULL`，必须用 `LambdaUpdateWrapper.set(User::getRemark, null)`！

## 老师傅压箱底：实战绝招与随身工具箱

### 一、一线老师傅 3 条保命 / 提效绝招
1. 任何外部参数一律用 **`#{}` 预编译占位符**，绝不拿 `${}` 拼用户输入；动态 `<if test>` **判断数值类型绝不要写 `!= ''`**（否则传 `0` 会被静默丢弃！）。
2. MyBatis-Plus `updateById()` 默认跳过 `null` 字段——真想清空某备注列时务必用 `LambdaUpdateWrapper.set(Entity::getRemark, null)`！
3. 严禁对千万级表无分页全量 `selectList(null)` 直接把 JVM 堆 OOM 炸翻；开启 `PaginationInnerInterceptor` 并确认加上了 `LIMIT`！

### 二、新人最常「交学费」翻车复盘 & 标准救火顺序
> ⚠️ 翻车现场：分页查询没注册 `PaginationInnerInterceptor` 导致全表查爆内存，或 `updateById` 静默忽略了你想置为 `null` 的字段。救火顺序：① 打开 SQL 日志确认是否出现 `LIMIT`；② 检查拦截器注册顺序（多租户在前、分页在后）；③ 需要置空字段用 `LambdaUpdateWrapper.set(col, null)`。

### 三、随身工具箱与老手组合口诀
- MyBatisX 插件（IDEA 里 Mapper 接口 ↔ XML 瞬间双向跳转 + 生成 CRUD）
- p6spy（开发测试环境打印带真实参数的完整 SQL 与耗时，排查神快）
- MyBatis-Plus Generator（按表结构自动生成 Entity/Mapper/Service 骨架）

> **组合用法口诀**：日常单表用 `LambdaQueryWrapper`（防拼写字段名错）→ 复杂连表手写 XML + `ResultMap` → 上线前 EXPLAIN 验证生成的真实 SQL。

### 四、「一招验真」带徒弟自检
- **通关动作**：写出一条使用 `LambdaUpdateWrapper` 把指定用户邮箱置为 `null` 且带 `tenant_id` 或逻辑删除条件的安全更新语句，并说明它防住了什么坑。
