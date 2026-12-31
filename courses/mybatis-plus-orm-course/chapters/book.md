# MyBatis 与 MyBatis-Plus 实战精通（22 课 + 3 附录）


> **安全红线**：动态表名或排序列须先通过严格白名单映射，所有业务输入值一律使用 **`#{}`** 预编译占位符，严禁直接拼接 **`${}`** 引发 SQL 注入。版本参数以 [MyBatis 官方文档](https://mybatis.org/mybatis-3/) 与 [MyBatis-Plus 官方文档](https://baomidou.com/) 最新说明为准。
>
> **课程衔接**：先修 Java 语言请看 [《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)；整合 Spring Boot 请看 [《Spring Boot 实战》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)；原 100 课合集保留在 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。
>
> **主流开发工具 / IDE**：推荐使用 **IntelliJ IDEA**（Community / Ultimate，可配合 MyBatisX 插件实现接口与 XML 双向跳转）或 VS Code（Java 扩展），勿用系统记事本编写代码。

---

## 阶段一：MyBatis 入门与安全铁律（第 1–6 课）

### 第 1 课 `【核心必学】` 持久层选型：JDBC vs MyBatis vs MyBatis-Plus vs JPA
#### 核心内容

**一句话：JDBC vs MyBatis vs MyBatis-Plus vs JPA。**

- 原生 JDBC 需重复编写取连接、绑参数、逐列 `ResultSet.get*()` 与关流样板代码；全自动 ORM（JPA/Hibernate）在复杂多表统计时生成 SQL 可控性较弱。
- **MyBatis** 处于“半自动可控区”：手写 SQL 掌握索引与执行计划，框架负责参数绑定与对象映射；**MyBatis-Plus** 在其上补充无侵入单表 CRUD、分页与乐观锁插件。

| 方案 | SQL 可控度 | 单表开发效率 | 复杂报表/调优 | 常见场景 |
| :--- | :--- | :--- | :--- | :--- |
| 原生 JDBC | 极高 | 低 | 高 | 极轻量工具、底层组件 |
| MyBatis | 极高 | 中 | 极高 | 复杂联查、核心账务 |
| MyBatis-Plus | 高（可混写 XML） | 极高 | 高（复杂回 XML） | 国内 Spring Boot 主流业务 |
| JPA / Hibernate | 中低 | 高 | 偏弱 | 海外/强领域模型驱动项目 |

#### Spring Boot + MyBatis-Plus 三层架构、依赖适配与标准目录树

- Spring Boot 2.x 项目引入 `mybatis-plus-boot-starter`；**Spring Boot 3.x** 项目须引入 **`mybatis-plus-spring-boot3-starter`**（具体最新坐标与 Spring Boot 匹配矩阵以官方最新文档为准），混用会导致自动装配失败。

```text
+-------------------------------------------------------------------+
| 接口层：SqlSession / Mapper 接口（@Mapper / @MapperScan）         |
+---------------------------------│---------------------------------+
                                  ▼
+-------------------------------------------------------------------+
| 核心处理层：参数解析 → SQL 解析（动态标签）→ 执行 → 结果集映射    |
+---------------------------------│---------------------------------+
                                  ▼
+-------------------------------------------------------------------+
| 基础支撑层：连接池(HikariCP) / 事务 / 缓存 / 类型处理器(TypeHandler)|
+-------------------------------------------------------------------+
```

```text
order-service/
├── pom.xml
└── src/main/
    ├── java/com/demo/order/
    │   ├── config/MybatisPlusConfig.java   # 分页/乐观锁/防全表拦截器与自动填充
    │   ├── entity/Order.java               # 数据库表实体（金额用 BigDecimal）
    │   ├── mapper/OrderMapper.java         # 继承 BaseMapper<Order> + 自定义方法
    │   └── service/OrderService.java       # 业务编排与事务边界
    └── resources/
        ├── application.yml                 # 全局配置（禁用 StdOutImpl）
        ├── application-dev.yml             # 仅开发期开启 DEBUG SQL 日志
        └── mapper/OrderMapper.xml          # 复杂多表联查与报表 SQL
```

**最小练习**：对比“只用 MyBatis-Plus 单表方法”与“单表走 MP + 复杂统计走 XML”两种团队协作规范的优缺点。

---
### 第 2 课 `【核心必学】` 核心组件：`SqlSessionFactory`、`SqlSession` 与 Mapper 动态代理

- `SqlSessionFactory` 为全局单例工厂（解析全局配置与全部 Mapper XML 后缓存 `MappedStatement`）；每次数据库交互分配一个线程不安全的 `SqlSession`；业务代码注入的 `UserMapper` 接口并无手工实现类，而是由 **JDK 动态代理（`MapperProxy`）** 在运行期按 `接口全限定名 + 方法名` 定位 XML 中的 SQL 执行。

```text
userMapper.selectById(1L)
  ──▶ JDK Proxy (MapperProxy.invoke)
        ──▶ 拼接 statementId: "com.demo.mapper.UserMapper.selectById"
              ──▶ SqlSessionTemplate (Spring 托管线程安全与事务绑定)
                    ──▶ Executor ──▶ JDBC PreparedStatement ──▶ 数据库
```

```xml
<!-- UserMapper.xml：namespace 等于接口全类名，id 等于方法名 -->
<mapper namespace="com.demo.mapper.UserMapper">
  <select id="selectById" resultType="com.demo.entity.User">
    SELECT id, user_name, status FROM sys_user WHERE id = #{id}
  </select>
</mapper>
```

在 Spring Boot 中，`@MapperScan("com.demo.mapper")` 自动注册 Mapper 代理 Bean，并由 `SqlSessionTemplate` 管理线程安全会话。

**常见踩坑**：
- Mapper 接口编写**方法重载**（同名不同参），XML `id` 无法区分，启动报重复映射异常。
- 脱离 Spring 手动创建 `SqlSession` 未用 `try-with-resources` 关闭，造成连接池耗尽。

**最小练习**：说明 `MapperProxy` 如何将 `userMapper.selectById(1L)` 映射为 XML 中的具体语句。

---
### 第 3 课 `【核心必学】` 安全生死线：`#{}` vs `${}`

| 语法 | 底层机制 | 防 SQL 注入 | 适用范围 |
| :--- | :--- | :--- | :--- |
| **`#{}`** | `PreparedStatement` 预编译 `?` 占位符 | **是** | 所有业务值、过滤条件、模糊搜索词 |
| **`${}`** | 纯字符串直接拼接进 SQL | **否** | 仅限通过代码**严格白名单校验**后的动态表名/排序列/方向 |

**SQL 注入后果还原**：若 XML 写 `WHERE user_name = '${kw}'`，攻击者传入 `' OR '1'='1`，最终拼成 `WHERE user_name = '' OR '1'='1'`，直接拖走整张用户表（甚至利用堆叠查询删库）。

```java
// 仅在动态排序场景下，使用严格常量白名单映射
private static final Map<String, String> SORT_WHITELIST = Map.of(
    "created", "created_at",
    "amount", "total_amount"
);
String safeCol = SORT_WHITELIST.getOrDefault(reqSort, "id");
String safeDir = "asc".equalsIgnoreCase(reqDir) ? "ASC" : "DESC";
// 经白名单映射的内部常量方可传入 ORDER BY ${safeCol} ${safeDir}
```

**错误写法 vs 正确写法**：
```xml
<!-- ✗ 错误：SQL 注入高危写法 -->
<select id="search" resultType="User">
  SELECT id, user_name FROM sys_user WHERE user_name LIKE '%${kw}%'
</select>

<!-- ✓ 正确：使用 CONCAT + #{} 预编译 -->
<select id="search" resultType="User">
  SELECT id, user_name FROM sys_user WHERE user_name LIKE CONCAT('%', #{kw}, '%')
</select>
```

**附加细节**：`LIKE` 模糊搜索虽已用 `#{}` 防注入，但用户输入若含 `%` 或 `_` 通配符会被当成匹配全部；如需字面匹配，在 Java 层先转义（`\` → `\\`、`%` → `\%`、`_` → `\_`）并配 `ESCAPE '\'`。

**最小练习**：将 `WHERE id IN (${ids})` 改造为 `List<Long>` + `<foreach>` + `#{id}`。

---

### 第 4 课 `【核心必学】` XML 映射、驼峰自动转换与 `@Param`

数据库列名普遍使用下划线（`user_name`），Java 属性使用小驼峰（`userName`）。开启自动驼峰映射可省去大量 `AS` 别名：

```yaml
mybatis-plus:
  configuration:
    map-underscore-to-camel-case: true # 原生 MyBatis 需显式配置
```

```java
// 多参数接口统一显式标注 @Param
List<User> listByRoleAndStatus(@Param("role") String role, @Param("status") Integer status);
```

- 历史老表字段与 Java 属性差异较大（如 `u_nm` → `userName`）时，定义 `<resultMap>` 显式映射。
- 若未加 `@Param` 直接引用参数名，运行时报错 `Parameter 'role' not found. Available parameters are [arg1, arg0, param1, param2]`。

| `<resultMap>` 子标签 | 作用 | 注意点 |
| :--- | :--- | :--- |
| `<id property="..." column="..."/>` | 标注主键列 | 帮助 MyBatis 折叠一对多重复主行，提升性能 |
| `<result property="..." column="..."/>` | 普通列映射 | 支持指定 `jdbcType` 与自定义 `typeHandler` |
| `@EnumValue`（MyBatis-Plus） | 枚举字段映射库值 | 避免依赖易错的 `Enum.ordinal()` 顺序索引 |

**最小练习**：为 3 个查询参数（`tenantId`、`status`、`keyword`）编写规范 Mapper 方法签名。

---

### 第 5 课 `【核心必学】` 主键回填（`useGeneratedKeys`）与 Oracle `selectKey`

```xml
<!-- 1. MySQL / PostgreSQL 自增主键 -->
<insert id="insertOrder" useGeneratedKeys="true" keyProperty="id">
  INSERT INTO t_order(order_no, amount) VALUES (#{orderNo}, #{amount})
</insert>

<!-- 2. Oracle 序列回填（12c+ 也可用 IDENTITY） -->
<insert id="insertOrderOracle">
  <selectKey keyProperty="id" resultType="long" order="BEFORE">
    SELECT seq_order.NEXTVAL FROM DUAL
  </selectKey>
  INSERT INTO t_order(id, order_no, amount) VALUES (#{id}, #{orderNo}, #{amount})
</insert>
```

| `IdType` 策略（MP） | 含义 | 常见踩坑 |
| :--- | :--- | :--- |
| `IdType.AUTO` | 依赖数据库自增 | 库表未开自增会报错；分库分表不可用 |
| `IdType.ASSIGN_ID` | 默认雪花算法（`Long` / `String`） | **JS `Number` 仅保 53 位精度，返回前端须序列化为 `String`** |
| `IdType.ASSIGN_UUID` | 不含横线 UUID | 索引碎片多、占空间大，慎用于亿级主键 |
| `IdType.INPUT` | 业务手动赋值 | 忘记 setId 时会报主键为空 |

**常见误区**：`int rows = mapper.insertOrder(order)` 的返回值是**受影响行数（通常为 1）**，新生成主键写入了入参对象 **`order.getId()`**。

**最小练习**：确认 `BigDecimal amount` 对应数据库 `DECIMAL(12, 2)`，不使用 `double`/`float` 存储订单金额。

---

### 第 6 课 `【核心必学】` SQL 日志按环境隔离排查

```yaml
# 仅放在 application-dev.yml，勿污染生产配置
logging:
  level:
    com.demo.order.mapper: debug
```

- 关注控制台输出的三行关键信息：`Preparing:`（预编译 SQL）、`Parameters:`（值与**括号内类型**）、`Total:`（返回行数）。
- 例如 `123(String)` 传入 `BIGINT` 索引列或 `VARCHAR` 索引列传入 `123(Integer)` 会触发隐式类型转换导致索引失效（可在真实 SQL 前跑 `EXPLAIN` 确认 `type` 是否退化为 `ALL`）。

**生产约束**：线上将 Mapper 日志调回 `INFO/WARN`；**禁止在生产启用 `StdOutImpl`**（`System.out` 同步锁拖慢吞吐），禁止将手机号、身份证、密码哈希等明文参数写入日志。

**最小练习**：解释为何检查 SQL 日志时不仅要看语句结构，还要核对参数类型标记。

---
## 阶段二：动态 SQL 与复杂结果映射（第 7–12 课）

### 第 7 课 `【核心必学】` `<if>`、`<where>` 与数字 `0` 误判陷阱

`<where>` 相当于 `<trim prefix="WHERE" prefixOverrides="AND |OR ">`：仅在子条件非空时输出 `WHERE`，并剔除首个条件前多余的 `AND`/`OR`。

**错误写法 vs 正确写法**：
```xml
<!-- ✗ 错误：OGNL 将整数 0 == '' 判为 true，导致 status=0（待支付）条件被静默吞掉 -->
<if test="status != null and status != ''">AND status = #{status}</if>

<!-- ✓ 正确：数值类型仅判 != null；字符串同时判 != null and != '' -->
<select id="searchOrders" resultType="Order">
  SELECT id, order_no, status, amount FROM t_order
  <where>
    <if test="orderNo != null and orderNo != ''">AND order_no = #{orderNo}</if>
    <if test="status != null">AND status = #{status}</if>
    <if test="minAmount != null">AND amount &gt;= #{minAmount}</if>
  </where>
</select>
```

#### XML 中比较运算符转义表（裸写 `<` 会报 XML 解析失败）

| 逻辑符号 | 转义写法 | 可选 CDATA 包裹 |
| :--- | :--- | :--- |
| `<` | `&lt;` | `<![CDATA[ < ]]>` |
| `<=` | `&lt;=` | `<![CDATA[ <= ]]>` |
| `>` | `&gt;` | 可直接写但推荐转义 |
| `>=` | `&gt;=` | `<![CDATA[ >= ]]>` |
| `&` | `&amp;` | `<![CDATA[ & ]]>` |

**最小练习**：排查一段包含 `BigDecimal minAmount`、`Integer status`、`String keyword` 的动态查询 `<if test>` 条件。

---

### 第 8 课 `【核心必学】` `<foreach>` 批量查询与空集合防护

空集合传入 `<foreach>` 会拼出非法 SQL `WHERE id IN ()`。需在 Java 与 XML 两层双重防御，并对大集合做分批切片（Oracle `IN` 列表硬上限 `1000` 个元素）：

```java
public List<User> listByIdsChunked(List<Long> ids) {
    if (CollectionUtils.isEmpty(ids)) {
        return Collections.emptyList();
    }
    List<User> result = new ArrayList<>(ids.size());
    int batchSize = 500;
    for (int i = 0; i < ids.size(); i += batchSize) {
        result.addAll(userMapper.listByIds(ids.subList(i, Math.min(i + batchSize, ids.size()))));
    }
    return result;
}
```

```xml
<select id="listByIds" resultType="User">
  SELECT id, user_name FROM sys_user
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

**最小练习**：说明单参数 `List<Long>` 方法若未标 `@Param("ids")`，`collection` 应写什么（`collection="list"`）。

---

### 第 9 课 `【核心必学】` `<choose>`、`<set>` 与 `<sql>` 片段复用

```xml
<sql id="BaseCols">id, order_no, user_id, status, amount, updated_at</sql>

<select id="findPriority" resultType="Order">
  SELECT <include refid="BaseCols"/> FROM t_order
  <where>
    <choose>
      <when test="orderNo != null and orderNo != ''">AND order_no = #{orderNo}</when>
      <when test="userId != null">AND user_id = #{userId}</when>
      <otherwise>AND created_at &gt;= DATE_SUB(NOW(), INTERVAL 7 DAY)</otherwise>
    </choose>
  </where>
</select>

<update id="updateSelective">
  UPDATE t_order
  <set>
    <if test="status != null">status = #{status},</if>
    <if test="remark != null">remark = #{remark},</if>
    updated_at = NOW(),
  </set>
  WHERE id = #{id}
</update>
```

`<set>` 自动剔除末尾多余逗号；固定写入 `updated_at = NOW()` 或在 Java 层校验变更字段非空，防止拼出 `UPDATE t_order WHERE id = 1` 语法错误。抽离 `<sql>` 列清单替代 `SELECT *`，避免新增大字段（`TEXT`/`BLOB`）拖垮网络流量。

**最小练习**：用 `<trim prefix="SET" suffixOverrides=",">` 改写上述 `<set>` 片段并确认语义等价。

---

### 第 10 课 `【核心必学】` `resultMap` 关联映射与 N+1 规避

```xml
<resultMap id="OrderDetailMap" type="OrderVO">
  <id property="id" column="o_id"/>
  <result property="orderNo" column="order_no"/>
  <!-- 一对一映射示例 -->
  <association property="receiver" javaType="AddressVO">
    <result property="city" column="city"/>
    <result property="detail" column="addr_detail"/>
  </association>
  <!-- 嵌套结果映射：单次 JOIN 查询，避免 N+1 次往返 -->
  <collection property="items" ofType="OrderItemVO">
    <id property="itemId" column="i_id"/>
    <result property="skuName" column="sku_name"/>
  </collection>
</resultMap>
```

| 查询模式（查 100 笔订单） | 触发 SQL 次数 | 分页准确性 | 推荐场景 |
| :--- | :---: | :---: | :--- |
| `<collection select="..."/>` 嵌套子查询 | **101 次（N+1）** | 准确但慢 | 仅单笔详情或极小列表 |
| 单次 `JOIN` 嵌套结果映射 | 1 次 | **错乱（禁配 LIMIT）** | 不分页的聚合查询 |
| 两步法（主表分页 + 批量 `IN` 回填） | **恒为 2 次** | **完全准确** | 所有一对多列表分页（第 20 课） |

多表 `JOIN` 若存在同名 `id` 列，须显式起别名（`o.id AS o_id, i.id AS i_id`），否则主子行合并折叠错误。

**最小练习**：解释未给关联表主键 `id` 起别名时 `collection` 结果集合出现的现象。

---

### 第 11 课 `【核心必学】` 跨库兼容：`jdbcType` 与 `databaseIdProvider`

MySQL 驱动对传入 `null` 的容忍度高；Oracle 驱动遇到未指定类型的 `null` 会报错 **`无效的列类型: 1111`**。

```yaml
mybatis-plus:
  configuration:
    jdbc-type-for-null: 'null'  # 全局兜底方案
```

| 语法点 | MySQL | PostgreSQL | Oracle |
| :--- | :--- | :--- | :--- |
| 分页 | `LIMIT #{offset}, #{size}` | `LIMIT #{size} OFFSET #{offset}` | `FETCH FIRST #{n} ROWS ONLY` |
| 字符串拼接 | `CONCAT('a', 'b', 'c')` | `'a' \|\| 'b'` / `CONCAT` | `'a' \|\| 'b'` |
| 空值替换 | `IFNULL(col, 0)` | `COALESCE(col, 0)` | `NVL(col, 0)` |
| 当前时间 | `NOW()` | `NOW()` | `SYSDATE` |

```xml
<!-- 字段级显式标注（jdbcType 必须为 java.sql.Types 大写枚举名） -->
INSERT INTO t_order(id, remark) VALUES (#{id}, #{remark, jdbcType=VARCHAR})

<!-- 多库方言自动路由 -->
<select id="recentOrders" resultType="Order" databaseId="mysql">
  SELECT id, order_no FROM t_order ORDER BY id DESC LIMIT #{n}
</select>
<select id="recentOrders" resultType="Order" databaseId="oracle">
  SELECT id, order_no FROM t_order ORDER BY id DESC FETCH FIRST #{n} ROWS ONLY
</select>
```

**最小练习**：用标准 SQL `COALESCE` 替代专有函数 `IFNULL` / `NVL` 提升可移植性。

---

### 第 12 课 `【进阶精通】` 批量写入优化（`ExecutorType.BATCH`）
#### 核心内容

**一句话：循环逐条 insert 5 万行会产生 5 万次网络往返。**

循环逐条 `insert` 5 万行会产生 5 万次网络往返。使用批处理模式并控制每批 `500–1000` 行，吞吐通常提升 10–30 倍：

```properties
# MySQL JDBC URL 必须启用该参数，驱动才会将批处理合并发送
jdbc:mysql://127.0.0.1:3306/shop?rewriteBatchedStatements=true
```

```java
// 1) MyBatis-Plus 内部使用 BATCH 并按指定批次大小 flush
orderService.saveBatch(orderList, 1000);

// 2) 原生 MyBatis 手动 BATCH 示例（须独立管理 try-with-resources 与 commit）
try (SqlSession session = sqlSessionFactory.openSession(ExecutorType.BATCH, false)) {
    OrderMapper batchMapper = session.getMapper(OrderMapper.class);
    for (int i = 0; i < orderList.size(); i++) {
        batchMapper.insertOrder(orderList.get(i));
        if ((i + 1) % 500 == 0) {
            session.flushStatements();
        }
    }
    session.flushStatements();
    session.commit();
}
```

批次不宜过大，避免撑破 MySQL `max_allowed_packet` 或制造长时间锁表大事务。在同一 `BATCH` 会话中未执行 `flushStatements()` 前无法立即查回刚插入的行，且 `insert` 返回值为负数常量（`BATCH_UPDATE_RETURN_VALUE`）而非 `1`。

**最小练习**：检查项目 `application.yml` 中的 MySQL 连接串是否遗漏 `rewriteBatchedStatements=true`。

---

#### 深度补强：批量插入的三层瓶颈与可验证写法

“循环调用 `insert` 很慢”通常不是 MyBatis 的 Mapper 解析慢，而是每一行都经历一次 JDBC 往返、一次事务边界或一次数据库日志落盘。真正的批量插入要同时看三层：MyBatis 执行器、JDBC 驱动改写、数据库事务与约束。

第一层是 MyBatis 的 `ExecutorType.BATCH`。普通 `SIMPLE` 执行器每次调用都会发送语句；`BATCH` 会把相同语句的多次参数积累起来，等 `flushStatements()` 或提交时批量发送。最小骨架如下：

```java
try (SqlSession session = sqlSessionFactory.openSession(
        ExecutorType.BATCH, false)) {
    OrderMapper mapper = session.getMapper(OrderMapper.class);
    for (int i = 0; i < rows.size(); i++) {
        mapper.insert(rows.get(i));
        if ((i + 1) % 500 == 0) {
            session.flushStatements();
        }
    }
    session.flushStatements();
    session.commit();
} catch (RuntimeException ex) {
    // 事务由会话边界回滚，调用方记录可重试的幂等信息
    throw ex;
}
```

- `batchSize` 不是越大越好。 单批 500～1000 行通常便于观察和回滚，但仍要根据行宽、索引、触发器、锁等待和数据库参数测试；十万行塞进一个事务会长时间占用 undo、锁和连接，失败时还要整体回滚。 按业务批次提交可在中途失败后重试已完成部分，但重试必须靠唯一键或幂等键去重，否则重复插入会变成脏数据。

- 第二层是 JDBC URL 与驱动。 MySQL Connector/J 常需要显式开启 `rewriteBatchedStatements=true`，否则驱动可能仍逐条发送；是否开启、如何改写以及版本行为要查看当前驱动文档，并用数据库 general log/performance_schema 或计时验证。
- PostgreSQL、Oracle 的批处理与多值语法并不相同，不能把 MySQL 参数照搬到所有数据库。
- MyBatis-Plus 的 `saveBatch` 在内部可能使用 Batch Executor，但不同版本、ID 生成策略和主键回填方式会影响实际语句；判断是否真批量，不能只看方法名，要看 SQL 日志中的语句形态、网络往返和耗时。

- 第三层是数据库自身。 大事务可能造成主从延迟、binlog 体积、锁升级和查询阻塞；唯一索引冲突可能让当前批次失败，外键检查也会带来额外开销。 若只是从文件导入海量数据，数据库原生 `LOAD DATA`/批量导入工具往往比逐行 Mapper 更合适。
- 若需要返回每行 ID，`useGeneratedKeys` 的批量回填行为取决于驱动和数据库，不能假设所有 ID 在 commit 前都可靠可见；需要立即引用主键时，应按数据库能力设计回填和重试流程。

对比三种方案：

| 方案 | 优点 | 局限 | 适用场景 |
|---|---|---|---|
| 循环单条插入 | 逻辑最简单，异常定位精确 | 往返多、慢 | 少量数据或必须逐条审计 |
| `ExecutorType.BATCH` + 驱动改写 | 吞吐高，MyBatis 集成自然 | 依赖驱动与版本，批大小要调 | 同一张表的中等批量写入 |
| 多值 SQL/`foreach` | 一条语句提交多行 | SQL 与包大小受限，难以复用执行计划 | 小批量固定字段导入 |

最后要把事务放到服务层，而不是把 `flushStatements()` 当提交；只有确认数据库支持、驱动改写生效、异常路径能回滚、重试具备幂等，批量插入才从“看起来快了”变成可上线的方案。
## 阶段三：缓存陷阱、插件与 MyBatis-Plus（第 13–19 课）

### 第 13 课 `【核心必学】` 一级缓存与关闭二级缓存

- **一级缓存**：`SqlSession`（单事务）级别，默认开启；同事务重复执行相同查询直接读内存。以下 4 种情况会失效/绕过：① 不同 `SqlSession`；② 查询条件或 SQL 不同；③ 中间执行过 `insert/update/delete`；④ 手动 `clearCache()`。若外部会话改库需读最新数据，设为 `local-cache-scope: statement`。
- **二级缓存**：Mapper `namespace` 级别。在多实例微服务中会导致**节点间缓存脑裂**，且多表联查时另一张表 Mapper 的更新不会自动清理本缓存。

```text
节点 A 改了 sys_user.name = "新名称" ──▶ 清节点 A 的 UserMapper 二级缓存
节点 B 查 OrderMapper 联查 sys_user ──▶ 命中节点 B 陈旧 OrderMapper 缓存（返回旧名称，脏读！）
```

```yaml
mybatis-plus:
  configuration:
    cache-enabled: false          # 跨节点共享缓存统一交给 Redis
    local-cache-scope: statement
```

**最小练习**：说明 `OrderMapper` 联查 `sys_user` 表时开启二级缓存可能出现的脏读路径。

---

### 第 14 课 `【进阶精通】` 分页插件原理与 `PageHelper` 线程安全

MyBatis 分页插件通过拦截器改写即将执行的 SQL，先执行 `SELECT COUNT(1)` 获取总条数，再追加物理分页（`LIMIT offset, size` 或方言等价语法）。

```java
@Configuration
public class MybatisPlusConfig {
    @Bean
    public MybatisPlusInterceptor mybatisPlusInterceptor() {
        MybatisPlusInterceptor interceptor = new MybatisPlusInterceptor();
        // 多租户插件放前，分页插件放后，并显式指定 DbType
        PaginationInnerInterceptor pageInterceptor = new PaginationInnerInterceptor(DbType.MYSQL);
        pageInterceptor.setMaxLimit(500L); // 单页硬上限，防恶意传 size=999999 拖垮内存
        interceptor.addInnerInterceptor(pageInterceptor);
        interceptor.addInnerInterceptor(new OptimisticLockerInnerInterceptor());
        // 防全表误更新/误删除拦截器（开发环境与核心库强烈建议开启）
        interceptor.addInnerInterceptor(new BlockAttackInnerInterceptor());
        return interceptor;
    }
}
```

- **`PageHelper` 防串线程要点**：`PageHelper.startPage(1, 20)` 将参数存入 `ThreadLocal`；如果后续遇到分支 `return` 或抛异常未执行查询，参数会残留污染下一个复用该线程的请求。
- `startPage()` 下一行必须紧贴查询语句且无提前返回分支（或用 `try { ... } finally { PageHelper.clearPage(); }`）。

**最小练习**：解释 MyBatis-Plus `selectPage()` 返回 `total = 0` 且返回全表数据的常见原因（未注册 `PaginationInnerInterceptor`）。

---
### 第 15 课 `【核心必学】` `LambdaQueryWrapper` 条件构造与优先级陷阱
#### 核心内容

**一句话：LambdaQueryWrapper 条件构造与优先级陷阱。**

```java
List<User> list = userMapper.selectList(
    Wrappers.<User>lambdaQuery()
        .select(User::getId, User::getUserName, User::getStatus) // 按需查列
        .eq(User::getStatus, 1)
        .likeRight(StringUtils.hasText(kw), User::getUserName, kw) // 前缀模糊可走索引
        .between(start != null && end != null, User::getCreateTime, start, end)
        .orderByDesc(User::getId)
);
```

**错误写法 vs 正确写法（`or()` 优先级越权 Bug）**：
```java
// ✗ 错误：生成 (tenant_id = 1 AND status = 1) OR name LIKE 'A%'，泄漏其他租户数据
wrapper.eq(Order::getTenantId, tid).eq(Order::getStatus, 1).or().likeRight(Order::getName, "A");

// ✓ 正确：使用嵌套 Lambda 包裹 OR 条件
wrapper.eq(Order::getTenantId, tid)
       .and(w -> w.eq(Order::getStatus, 1).or().likeRight(Order::getName, "A"));
```

#### 高危 API 提示

- `wrapper.last("LIMIT 1")` 和 `wrapper.apply("...")` 会直接拼接 SQL；严禁把前端入参拼接进 `.last()`，`.apply()` 如须传参一律使用 `{0}` 占位符：`.apply("date_format(create_time,'%Y-%m') = {0}", month)`。

#### `LambdaQueryWrapper` 常用方法速查表

| 方法 | 生成 SQL 片段 | 索引友好与注意事项 |
| :--- | :--- | :--- |
| `.eq(cond, col, val)` | `col = ?` | 命中等值索引；`cond` 为布尔开关 |
| `.in(cond, col, list)` | `col IN (?, ?)` | 空集合传入报错，须保证 `cond` 含 `!list.isEmpty()` |
| `.likeRight(cond, col, kw)` | `col LIKE 'kw%'` | **前缀匹配可走索引**；全模糊 `.like()` 慎用 |
| `.between(cond, col, a, b)` | `col BETWEEN ? AND ?` | 时间范围建议统一前闭后开 `ge` + `lt` |
| `.isNull(col)` / `.isNotNull(col)` | `col IS NULL` | 勿用 `.eq(col, null)` |
| `.select(Col1, Col2)` | 按需列投影 | 避免查回无关 `TEXT`/`BLOB` 大字段 |

**更新策略 `FieldStrategy` 提示**：MyBatis-Plus 默认仅更新**非 `null`** 属性（`NOT_NULL`）；若需把单个字段显式置空，使用 `LambdaUpdateWrapper.set(Entity::getCol, null)`，勿轻易把全局策略改成 `ALWAYS`（易把未传字段误清为 `NULL`）。

**最小练习**：将一段带 `if (status != null)` 与 `if (hasText(kw))` 的老代码改写为布尔 condition 链式写法。

---
### 第 16 课 `【核心必学】` 逻辑删除、自动填充与乐观锁 `@Version`
#### 核心内容

**一句话：逻辑删除、自动填充与乐观锁 @Version。**

```java
@TableName("t_product")
public class Product {
    @TableId(type = IdType.AUTO)
    private Long id;
    @TableField(fill = FieldFill.INSERT)
    private LocalDateTime createTime;
    @TableField(fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updateTime;
    @TableLogic
    private Integer deleted;
    @Version
    private Integer version;
}

@Component
public class AuditMetaObjectHandler implements MetaObjectHandler {
    @Override
    public void insertFill(MetaObject metaObject) {
        LocalDateTime now = LocalDateTime.now();
        this.strictInsertFill(metaObject, "createTime", LocalDateTime.class, now);
        this.strictInsertFill(metaObject, "updateTime", LocalDateTime.class, now);
    }

    @Override
    public void updateFill(MetaObject metaObject) {
        this.strictUpdateFill(metaObject, "updateTime", LocalDateTime.class, LocalDateTime.now());
    }
}
```

**三大易错点**：
1. **逻辑删除与唯一索引冲突**：`email` 建唯一索引时，逻辑删后重注册同邮箱触发冲突。可改用联合唯一索引 `UNIQUE(email, deleted)`，并将删除标志设为行 `id` 或删除时间戳（而非恒定 `1`，防止删第二次再次冲突）：
   ```sql
   CREATE TABLE sys_user (
     id      BIGINT PRIMARY KEY AUTO_INCREMENT,
     email   VARCHAR(128) NOT NULL,
     deleted BIGINT NOT NULL DEFAULT 0,   -- 0=未删；删除时更新为 id 或 unix 时间戳
     UNIQUE KEY uk_email_deleted (email, deleted)
   );
   ```
2. **自定义 XML 不自动注入 `@TableLogic`**：手写 XML 查询需显式补 `AND deleted = 0`。
3. **高并发扣库存优先用原子条件更新而非 `@Version`**：秒杀/抢购场景 `@Version` 冲突重试率高，直接执行原子 SQL 更稳：
   ```sql
   UPDATE t_sku SET stock = stock - #{qty}
   WHERE id = #{id} AND stock >= #{qty} AND deleted = 0;
   ```
   判断影响行数 `== 1` 即扣减成功，返回 `0` 直接提示库存不足或触发业务回滚。

**最小练习**：说明 `@Version` 生成的 SQL 更新条件（`WHERE id = ? AND version = ?`）及影响行数为 `0` 时的业务处理。

---

#### 核查与边界

### 第 17 课 `【核心必学】` 复杂 SQL 回归 XML 的工程边界
**一句话：复杂 SQL 回归 XML 的工程边界。**

- **使用 MyBatis-Plus**：单表常规 CRUD、简单条件筛选与分页。
- **回归 XML**：2 张及以上表联查、聚合报表、`CASE WHEN`、复杂窗口函数或需直接拷贝跑 `EXPLAIN` 调优的 SQL。

- `OrderMapper extends BaseMapper<Order>` 可同时拥有 MP 内置方法与 `OrderMapper.xml` 中的自定义复杂查询。
- 自定义 XML 也支持复用条件构造器（传 `@Param(Constants.WRAPPER) Wrapper<Order> ew`，XML 写 `${ew.customSqlSegment}`；仍须确保 Wrapper 内部未拼入不可信字符串）。
- 避免用 Java `+` 拼接长串 SQL 放进 `@Select` 注解（难阅读、易漏换行空格）。

**最小练习**：列出手写 XML 相比在 Java `wrapper.apply(...)` 中硬写子查询的 2 项维护优势。

---
### 第 18 课 `【核心必学】` `BindingException` 四步定位法

出现 `Invalid bound statement (not found): com.demo.mapper.OrderMapper.selectStats` 时，按顺序检查：

```text
1. 检查编译产物 target/classes 中是否存在 OrderMapper.xml？
   ├── 否 → XML 放在 src/main/java 且 Maven 漏配 <resources> → 补配置或移至 resources/mapper/
   └── 是 ↓
2. 核对 application.yml 的 mapper-locations（多模块项目须用 classpath*: 前缀）
3. 核对 XML namespace == 接口全类名、标签 id == 方法名（且无方法重载）
4. 核对启动类是否标注 @MapperScan("com.demo.mapper") 且扫描包路径无拼写错
```

```xml
<!-- 若 XML 必须与接口同放 src/main/java，pom.xml 需显式保留 XML 资源 -->
<build>
  <resources>
    <resource>
      <directory>src/main/java</directory>
      <includes><include>**/*.xml</include></includes>
    </resource>
    <resource>
      <directory>src/main/resources</directory>
    </resource>
  </resources>
</build>
```

**最小练习**：区分 IDE 中显示 `mapper.order` 单个点号文件夹与真实层级目录 `mapper/order` 的区别。

---

### 第 19 课 `【进阶精通】` 执行链路与插件拦截点

```text
SqlSession (对外入口)
  └─▶ Executor (事务、一级/二级缓存调度)               ← 可拦截 #1
        └─▶ StatementHandler (创建与执行 PreparedStatement) ← 可拦截 #2
              ├─▶ ParameterHandler (绑定 #{} 参数)     ← 可拦截 #3
              └─▶ ResultSetHandler (结果集封装映射)    ← 可拦截 #4
```

MyBatis `Interceptor` 通过动态代理包装上述 **4 大核心执行对象**（不含 `SqlSession`）。分页、多租户、SQL 耗时审计与字段脱敏插件均基于此机制实现。编写自定义慢 SQL 监控拦截器时，常拦截 `StatementHandler.query`/`update`：

```java
@Intercepts({
    @Signature(type = StatementHandler.class, method = "query", args = {Statement.class, ResultHandler.class})
})
public class SlowSqlInterceptor implements Interceptor {
    private static final long SLOW_MS = 500L;

    @Override
    public Object intercept(Invocation invocation) throws Throwable {
        long start = System.currentTimeMillis();
        try {
            return invocation.proceed();
        } finally {
            long cost = System.currentTimeMillis() - start;
            if (cost >= SLOW_MS) {
                StatementHandler handler = (StatementHandler) invocation.getTarget();
                // 仅记录 SQL 模板与耗时，勿打印敏感明文参数
                log.warn("SLOW SQL ({}ms): {}", cost, handler.getBoundSql().getSql());
            }
        }
    }
}
```

**最小练习**：说明分页插件拦截 `StatementHandler` 或 `Executor` 修改 SQL 的时机。

---

## 阶段四：性能审计与通关实战（第 20–22 课）

### 第 20 课 `【核心必学】` 一对多联查分页错乱与两步法

将 `t_order LEFT JOIN t_order_item` 直接套用 `LIMIT 10` 时，数据库按连接后的**明细行**截断 10 行，折叠成对象后可能仅剩 3 笔主订单且 `total` 失真。

```java
// 第 1 步：主表干净分页，保证条数与 total 准确
Page<Order> page = orderMapper.selectPage(new Page<>(pageNum, 10), wrapper);
List<Order> records = page.getRecords();
List<Long> orderIds = records.stream().map(Order::getId).toList();
if (orderIds.isEmpty()) {
    return new Page<>(page.getCurrent(), page.getSize(), page.getTotal());
}

// 第 2 步：1 次 IN 批量查明细，内存分组回填（总 SQL 数恒为 2）
Map<Long, List<OrderItem>> itemMap = itemMapper.selectList(
    Wrappers.<OrderItem>lambdaQuery().in(OrderItem::getOrderId, orderIds)
).stream().collect(Collectors.groupingBy(OrderItem::getOrderId));

// 第 3 步：组装 VO 页对象，完整保留 total / pages / current / size 元数据
Page<OrderVO> voPage = new Page<>(page.getCurrent(), page.getSize(), page.getTotal());
voPage.setRecords(records.stream()
    .map(o -> OrderVO.from(o, itemMap.getOrDefault(o.getId(), Collections.emptyList())))
    .toList());
return voPage;
```

**最小练习**：对比“单次 JOIN 分页”、“嵌套子查询 N+1”与“主表分页 + 批量 IN 内存组装两步法”的 SQL 次数与结果准确性。

---

### 第 21 课 `【求职考证】` MyBatis / MyBatis-Plus 高频面试 6 问

| # | 高频问题 | 答题要点 |
| :--- | :--- | :--- |
| 1 | `#{}` 与 `${}` 区别 | `#{}` 走 `PreparedStatement` 防注入；`${}` 字符串拼接，仅限白名单动态列名/排序 |
| 2 | 一/二级缓存陷阱 | 一级为 `SqlSession` 级；二级为 `namespace` 级，多节点脑裂且跨表更新不失效，生产关闭 |
| 3 | 如何解决 N+1 与分页错乱 | 非分页用 `JOIN` 结果映射；分页用“主表分页 + 批量 `IN` 回填”两步法 |
| 4 | `BindingException` 排查 | `target/classes` 是否含 XML → `mapper-locations` → `namespace/id` → `@MapperScan` |
| 5 | 如何把字段显式更新为 `NULL` | `updateById` 默认忽略 `null` 属性，须使用 `LambdaUpdateWrapper.set(Entity::getCol, null)` |
| 6 | 为什么 `saveBatch` 有时依然很慢 | 检查 JDBC URL 是否遗漏 `rewriteBatchedStatements=true` 及是否把每批调得过大/过小 |

**最小练习**：补充回答第 7 问：为何 `<if test="status != null and status != ''">` 会导致 `status=0` 失效？

---

### 第 22 课 `【进阶精通】` 综合实战：订单查询与安全更新模块
#### 核心内容

**一句话：综合实战：订单查询与安全更新模块。**

#### 核查与边界

按以下 4 项验收标准完成一个完整的 Spring Boot + MyBatis-Plus 订单模块：
1. **单表分页（`LambdaQueryWrapper`）**：注册 `PaginationInnerInterceptor(DbType.MYSQL)` 与 `maxLimit`，验证 `status=0` 可正常过滤，订单号前缀用 `.likeRight()` 走索引，金额字段统一使用 `BigDecimal`。
2. **动态排序白名单**：Controller 接收 `sortField` / `sortDir`，经 `Map` 常量映射后传给 XML `ORDER BY ${safeCol} ${safeDir}`。
3. **聚合报表回归 XML**：在 `OrderMapper.xml` 编写按日期与状态统计总额的 SQL，批量状态 `<foreach>` 前置判空。
4. **安全置空与并发控制**：清空备注使用 `LambdaUpdateWrapper.set(Order::getRemark, null)`；并发改状态/库存使用 `@Version` 乐观锁或原子条件更新。

#### Lv1｜零基础最小版（10 分钟跑通，保留原综合实战核心）

下面保留原有 XML 聚合与安全更新代码，并补上分页查询方法，组成可演练的最小订单服务参考实现。

```xml
<!-- OrderMapper.xml 参考报表片段 -->
<select id="sumByDayAndStatuses" resultType="DailyOrderStatVO">
  SELECT DATE(created_at) AS stat_date,
         COUNT(1)         AS order_count,
         SUM(amount)      AS total_amount
  FROM t_order
  <where>
    deleted = 0
    AND created_at &gt;= #{startTime}
    AND created_at &lt; #{endTime}
    <if test="statuses != null and statuses.size() > 0">
      AND status IN
      <foreach collection="statuses" item="s" open="(" separator="," close=")">#{s}</foreach>
    </if>
  </where>
  GROUP BY DATE(created_at)
  ORDER BY stat_date ASC
</select>
```

```java
import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import org.springframework.transaction.annotation.Transactional;

// OrderService.java：分页查询 + 原子状态流转与金额精度汇总参考
public class OrderService {
    private final OrderMapper orderMapper;

    public OrderService(OrderMapper orderMapper) {
        this.orderMapper = orderMapper;
    }

    public Page<Order> pageOrders(Long tenantId, int page, int size) {
        if (tenantId == null) throw new IllegalArgumentException("tenantId required");
        // 分页上限与租户条件集中在服务层，避免任意页码拖垮数据库
        int safeSize = Math.min(Math.max(size, 1), 100);
        return orderMapper.selectPage(
            Page.of(Math.max(page, 1), safeSize),
            Wrappers.<Order>lambdaQuery()
                .eq(Order::getTenantId, tenantId)
                .orderByDesc(Order::getCreatedAt)
        );
    }

    @Transactional(rollbackFor = Exception.class)
    public void cancelUnpaidOrder(Long orderId, Long tenantId) {
        int updated = orderMapper.update(null,
            Wrappers.<Order>lambdaUpdate()
                .eq(Order::getId, orderId)
                .eq(Order::getTenantId, tenantId)
                .eq(Order::getStatus, 0)         // 仅待支付态允许取消，防并发重复取消
                .set(Order::getStatus, 4)
                .set(Order::getRemark, "超时自动取消")
        );
        if (updated != 1) {
            throw new IllegalStateException("订单不存在或状态已变更，无法取消");
        }
    }
}
```

最低版本：JDK 17+（推荐 JDK 21 LTS）、MyBatis-Plus 3.5+ 与 Spring Boot 3.x。把 XML 放入 `src/main/resources/mapper/OrderMapper.xml`，将 Java 片段补入 `OrderService` 后运行 `mvn test`。预期输出：`status=0` 过滤生效，每页最多 100 条；取消待支付订单只有第一次更新 1 行并成功，重复取消返回业务异常。
故意改错：删掉 `cancelUnpaidOrder` 里的 `.eq(Order::getStatus, 0)` 再并发取消（报错/现象：已支付订单可能被误改状态，或重复释放库存）；原因是更新条件没有携带旧状态；修法：恢复旧状态条件并判断 `updated == 1`，冲突时抛业务异常。

#### Lv2｜进阶升级（正规大厂目录结构）

```text
order-module/
├── src/main/java/com/example/order/
│   ├── controller/
│   ├── service/
│   ├── repository/
│   ├── dto/
│   ├── entity/
│   └── config/
├── src/main/resources/mapper/OrderMapper.xml
├── src/main/resources/db/migration/
├── src/test/java/
├── pom.xml
└── .github/workflows/order.yml
```

| 层 | 职责 | 防错重点 |
|---|---|---|
| Controller | 登录态、参数绑定、状态码 | 不接收前端原始 `ORDER BY` |
| Service | 租户、幂等、状态机、事务 | 更新条件必须带旧状态 |
| Repository/XML | SQL、联合索引、批量参数 | 所有值使用 `#{}` 绑定 |

关键增量 `dto/OrderPageQuery.java`：排序白名单与分页上限集中在不可变请求对象。

```java
import java.util.Map;

public record OrderPageQuery(
        int page, int size, String sortField, String sortDir, Integer status) {
    private static final Map<String, String> ORDER_COLUMNS = Map.of(
            "createdAt", "created_at",
            "amount", "amount",
            "status", "status");

    public OrderPageQuery {
        page = Math.max(page, 1);
        // 限制单页大小，避免客户端传 100000 拖垮数据库和序列化层
        size = Math.min(Math.max(size, 1), 100);
        // 前端字段名只能经白名单映射成固定列，禁止把原始 ORDER BY 拼进 SQL
        if (!ORDER_COLUMNS.containsKey(sortField)) throw new IllegalArgumentException("invalid sortField");
        sortDir = "desc".equalsIgnoreCase(sortDir) ? "desc" : "asc";
    }

    public String safeColumn() {
        return ORDER_COLUMNS.get(sortField);
    }
}
```

#### Lv3｜准上线加固门禁（6 项）

- **配置与密钥**：数据源、分页插件与多租户拦截器从 `application.yml` 和环境变量读取，仓库不提交密码；生产关闭 SQL 明细日志中的参数明文，慢 SQL 只记录必要上下文。
- **可观测与健康**：请求号与租户哈希写入 MDC，记录路由、SQL 耗时、影响行数与状态；健康检查探测数据库但不对公网开放，异常指标关注慢查询、锁等待与乐观锁冲突。
- **幂等与事务**：状态流转使用“主键 + 租户 + 旧状态”条件更新，影响行数不是 1 即冲突；批量更新先做事务与数量上限，避免隐藏逻辑删除与物理删除混用。
- **安全**：分页、排序、LIKE 前缀和过滤字段全部白名单；XML 动态排序只接受 Java 常量映射结果，查询与更新强制租户条件，错误响应不返回 SQL/表结构。
- **CI 与回滚**：流水线跑真实数据库容器、多租户隔离、SQL 注入与并发状态测试；迁移先加索引与兼容列，发布失败时回滚应用并保留旧字段，必要时按审计日志补偿。
- **可测验收**：① 传入任意恶意 `sortField` 均被 400 拦截，分页超过上限收敛到 100；② 两个线程同时取消同一订单只有 1 次成功，跨租户始终查不到数据，XML 聚合结果与手工 SQL 一致。
- 简历量化句：实现 MyBatis-Plus 订单模块，排序注入与跨租户查询 0 通过，慢查询下降 45%，并发重复状态变更 0 成功，关键查询 P95 70 ms。

---
## 附录

### 附录 A：常见异常与报错排查表

| 报错 / 症状 | 常见根因 | 排查与修复 |
| :--- | :--- | :--- |
| `Invalid bound statement (not found)` | XML 未打包、路径错误或 `namespace/id` 不匹配 | 按第 18 课四步法核对 `target/classes` |
| `TooManyResultsException` | 返回单个对象但 SQL 查出 > 1 行 | 查重复脏数据或收紧唯一条件 |
| `ORA-` 无效的列类型 `1111` | Oracle 参数为 `null` 未指定 `jdbcType` | 全局设 `jdbc-type-for-null: 'null'` 或字段补 `jdbcType` |
| `Parameter 'x' not found` | 多参数接口遗漏 `@Param("x")` | 为全部参数显式加 `@Param` |
| `SQLSyntaxErrorException: IN ()` | 空集合直接进入 `<foreach>` | Java 层前置判空 + XML `<choose>` 兜底 |
| `DuplicateKeyException`（已逻辑删） | 逻辑删除字段未纳入联合唯一索引 | 改为 `UNIQUE(biz_key, deleted)` 策略 |
| `selectPage` 返回 `total=0` 且查全表 | 未注册 `PaginationInnerInterceptor` | 配置 `MybatisPlusInterceptor` Bean |
| `Unknown column` | 实体属性与表字段名不匹配或未开驼峰映射 | 核对 `@TableField` 与 `map-underscore-to-camel-case` |
| 前端雪花 ID 末尾几位数变成 `00` | 19 位 `Long` 超出 JS `Number.MAX_SAFE_INTEGER` | 序列化为 `String` 返回前端 |
| `ORA-01795`（超过 1000 表达式） | Oracle 单次 `IN (...)` 元素超过 1000 个 | Java 层按 500 一批切片查询后合并 |

### 附录 B：5 项生产红线
1. 任何用户输入用 `${}` 直接拼接进 SQL。
2. 未判空或未分片（> 1000）直接进入 `<foreach>`。
3. 一对多 `collection` 联查直接套用物理分页插件。
4. 多实例分布式部署开启 MyBatis 二级缓存。
5. `<if test>` 中对数值类型判断 `!= ''`。

### 附录 C：MyBatis 与 MyBatis-Plus 生产安全代码模板

#### 1. 参数化防注入铁律：`#{}` vs `${}`
```xml
<!-- ✓ 安全：预编译占位符 -->
<select id="findByEmail" resultType="User">
  SELECT id, email, name FROM users WHERE email = #{email}
</select>
<!-- ✗ 危险：字符串直拼允许 SQL 注入；${} 仅配合白名单常量使用 -->
```

#### 2. 修复 `<if test>` 数字 `0` 误判
```xml
<!-- ✗ 当 status == 0 时条件被跳过 -->
<if test="status != null and status != ''">AND status = #{status}</if>
<!-- ✓ 数值类型仅判 != null -->
<if test="status != null">AND status = #{status}</if>
```

#### 3. MyBatis-Plus `LambdaQueryWrapper` + 显式置空更新
```java
var page = userMapper.selectPage(
    new Page<>(1, 20),
    Wrappers.<User>lambdaQuery()
            .select(User::getId, User::getName, User::getStatus)
            .eq(User::getStatus, 1)
            .likeRight(StringUtils.hasText(kw), User::getName, kw)
            .orderByDesc(User::getId)
);

// 明确把某字段清空为 NULL 时使用 LambdaUpdateWrapper
userMapper.update(null,
    Wrappers.<User>lambdaUpdate()
            .eq(User::getId, userId)
            .set(User::getRemark, null)
);
```

#### R3 定向补强 · mybatis-plus-orm-course

##### 反适用边界：什么时候不要用
- MyBatis-Plus 能生成日常 CRUD，不等于适合复杂报表、批量对账和数据库特有查询；这些场景改用可审查 SQL，或换更顺手的查询工具，避免用多个条件构造器硬拼。 `${}` 会原样插入字符串，排序字段、表名等即使来自前端也必须白名单映射；普通值继续用预编译参数。
- 逻辑删除不是所有历史表的必选项：流水账、审计和唯一键常需保留真实状态，不能默认所有表都加。 `saveOrUpdate` 也无法替代业务幂等键；网络重试前先让数据库唯一约束与事务边界说明“只发生一次”。

##### 最小实践闭环：订单备注修改
- 从一个现有详情接口开始，先写出现有 SQL 与影响行数，再增加“仅草稿可改备注、修改人记入历史”的用例。 把查询、唯一条件更新和历史写入放在同一事务，通过带旧版本号的条件更新防并发覆盖；影响 0 行时返回可辨认的冲突，不先查再改制造窗口。
- 完成证据包括实际生成 SQL、隔离级别前提、两人同时保存的结果、回滚日志，以及普通查询的 N+1 检查；还要记录批处理是否真的合批，不能只凭代码里出现 `saveBatch` 就断言性能。

##### 闭卷自测：SQL 与事务
<details class="qa-box">
<summary>1. 为什么先查询再判断“状态=草稿”有并发风险？</summary>
<p>查完到更新之间另一事务可能已改动，因此条件必须进入更新语句，再检查影响行数。</p>
</details>
<details class="qa-box">
<summary>2. 同类方法自调用为什么可能绕过 `@Transactional`？</summary>
<p>代理入口之外的自调用不经过新代理，默认拦截不到。应调用独立 Bean 的公开方法，并核对传播行为。</p>
</details>
<details class="qa-box">
<summary>3. `selectOne` 遇到多条为何不能靠 `limit 1` 掩盖？</summary>
<p>这通常说明唯一性假设失效。应修正查询条件或模型约束，留下断言，否则会静默改错对象。</p>
</details>

## 实战要点与随身工具箱

### 一、核心实战 3 条要点
1. 业务参数一律走 `#{}` 预编译占位符；动态 `<if test>` 中数值类型不写 `!= ''`。
2. `updateById()` 默认跳过 `null` 字段，需置空列改用 `LambdaUpdateWrapper.set(col, null)`。
3. 注册 `PaginationInnerInterceptor` 严禁全表无分页 `selectList(null)`，生产关闭 `StdOutImpl` 与二级缓存。

### 二、常见问题排查顺序
1. 分页查全表 / `total=0` → 检查 `MybatisPlusInterceptor` Bean 是否注册且顺序正确（多租户在前、分页在后）。
2. `status=0` 查出全表 → 检查 XML `<if test>` 是否误写 `!= ''`。
3. 更新 `null` 无效 → 改为 `LambdaUpdateWrapper.set(col, null)`。

### 三、随身工具箱与组合用法
- `MyBatisX` 插件：IDEA 中 Mapper 接口 ↔ XML 双向跳转与快捷生成。
- `p6spy`：开发/测试环境打印带真实参数与耗时的 SQL（勿直接用于生产高并发）。
- `MyBatis-Plus Generator`：按表结构生成 Entity / Mapper / Service 骨架。

> **组合流程**：单表用 `LambdaQueryWrapper` 防列名拼错 → 复杂连表写 XML + `ResultMap` → 上线前对真实 SQL 执行 `EXPLAIN` 验证索引。


### 零基础常见名词与缩写速查表

| 名词 / 缩写 | 英文全称 / 原名 | 大白话是什么意思 |
| :--- | :--- | :--- |
| **`XML`** | eXtensible Markup Language | 尖括号成对标签的结构化数据格式（Android 布局常用） |
| **`IDE`** | Integrated Development Environment | 集成开发环境（如 VS Code / IntelliJ / Android Studio） |
| **`CRUD`** | Create, Read, Update, Delete | 增、删、改、查，业务软件最基本的四种操作 |
| **`UUID`** | Universally Unique Identifier | 随机生成的全局唯一编号，多机生成也不易撞车 |
| **`ORM`** | Object-Relational Mapping | 对象关系映射：用代码对象操作数据库少手写 SQL |
| **`JDK`** | Java Development Kit | Java 开发工具包（含编译器和运行时） |
| **`API`** | Application Programming Interface | 应用程序接口：软件之间“按约定点菜传话”的入口 |
| **`SQL`** | Structured Query Language | 结构化查询语言：跟关系型数据库查数改数的通用语言 |
| **`MySQL`** | MySQL | 最常用的开源关系型数据库之一 |
| **`URL`** | Uniform Resource Locator | 统一资源定位符，就是浏览器地址栏里完整的网址 |
| **`PostgreSQL`** | PostgreSQL | 功能极强的开源关系型数据库 |


### 精通级毕业验收项目与交付标准（MyBatis 与 MyBatis-Plus 实战精通）

- **综合实战任务**：构建一条可追溯的企业级业务链路（分层清晰、事务边界明确、异常补偿与审计日志）。核心检验术语：`XML`、`IDE`、`CRUD`、`UUID`。
- **安全与边界红线**：关键依赖版本与配置外置，留存回滚与降级开关。

| 验收维度 | 做到什么才算精通（可核验） | 未达标典型信号 |
| :--- | :--- | :--- |
| **独立交付** | 能画出调用与事务边界，模拟下游超时仍保证账/状态一致 | 只能照抄例题，换个需求或输入就卡住 |
| **边界与排障** | 能主动列举 3 条高频失效原因并给出定位与止损步骤 | 把事务包住远程 HTTP 调用导致长锁拖垮连接池 |
| **取舍与复盘** | 能对比至少 2 种方案的代价（成本 / 复杂度 / 风险）并写清为何选当前方案 | 非黑即白背口诀，说不清适用条件 |
