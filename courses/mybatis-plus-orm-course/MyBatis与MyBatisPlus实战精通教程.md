# MyBatis 与 MyBatis-Plus 实战精通（22 课 + 2 附录）

> **官方权威文档直链**（适配基线：`MyBatis 3.5.x · MyBatis-Plus 3.5.x` · 核验 `2026-12`）：[MyBatis 3 官方文档](https://mybatis.org/mybatis-3/) · [MyBatis-Plus 官方文档](https://baomidou.com/) · [PageHelper 文档](https://pagehelper.github.io/)
> *安全红线：**永远警惕 `${}` SQL 注入！** 动态表名/排序列必须做严格白名单校验，所有业务值一律使用 **`#{}`** 预编译占位符！*

> **课程拆分说明**：本课**独立聚焦 MyBatis / MyBatis-Plus 持久层**。如需先补 Java 语言请看 [《Java SE 核心语言》](../java-core-se-course/Java_SE核心语言零基础到进阶_JDK21教程.html)；如需整合 Spring Boot 请看 [《Spring Boot 实战》](../springboot-zero-to-job/SpringBoot从零到求职完整教程.html)；老 100 课合集仍保留在 [《Java 与 MyBatis（100 课合集）》](../java-mybatis-handbook/Java_MyBatis_零基础到求职全套教程.html)。

## 阶段一：MyBatis 入门与安全铁律（第 1–6 课）
### 第 1 课 `【核心必学】` 为什么从 JDBC 升级到 MyBatis？（可控 SQL 的甜点）
JDBC 样板代码繁琐；JPA/Hibernate 全自动有时难调复杂 SQL；**MyBatis 让你亲手掌控每一条 SQL 性能，同时自动完成对象映射！**
### 第 2 课 `【核心必学】` 核心组件：`SqlSessionFactory`、`SqlSession` 与 Mapper 动态代理
记住：MyBatis 靠 JDK 动态代理自动给 `UserMapper` 接口生成实现类——`Mapper` 接口全限定名必须对应 XML 的 `namespace`！
### 第 3 课 `【核心必学】` **全课第一生死线：`#{}` vs `${}`！**
- **`#{id}`**：生成 `PreparedStatement` 预编译占位符 `?`，**100% 防 SQL 注入！**
- **`${orderCol}`**：**纯文本字符串硬拼接，极度危险！** 仅当必须传动态列名/排序方向时，**先在 Java 代码里做严格 `Set` 白名单匹配！**
### 第 4 课 `【核心必学】` XML 映射与驼峰自动转换
开启 `map-underscore-to-camel-case: true`，`user_name` 自动映射 `userName`；多参数方法记得加 `@Param("name")`。
### 第 5 课 `【核心必学】` 主键回填（`useGeneratedKeys`）与 Oracle `selectKey`
MySQL/PG 直接 `useGeneratedKeys="true" keyProperty="id"`；Oracle 老库用 `<selectKey>`。
### 第 6 课 `【核心必学】` 开启 SQL 日志与参数打印排查
开发期开启 `StdOutImpl` 或 Slf4j DEBUG，亲眼看见真实发送的 SQL 与耗时；**生产环境关闭明文敏感参数打印！**

<details>
<summary>自测：模糊查询 LIKE 写成 '%${keyword}%' 有什么致命风险？正确安全写法是什么？</summary>
会直接触发 SQL 注入攻击！正确写法：WHERE name LIKE CONCAT('%', #{keyword}, '%')，并在业务层额外转义用户输入中的 % 与 _ 通配符。
</details>

## 阶段二：动态 SQL 与复杂结果映射（第 7–12 课）
### 第 7 课 `【核心必学】` `<if>`、`<where>` 与 `<trim>` 自动消 `AND`
`<where>` 智能去掉开头多余 `AND`/`OR`；**注意别写 `if test="str != ''"` 导致数字 `0` 被误判为空字符串！**（数值类型只判 `!= null`！）。
### 第 8 课 `【核心必学】` `<foreach>` 批量查询与空集合爆炸防坑
`WHERE id IN (...)` 如果传入空 `List`，会拼出非法 SQL `IN ()` 直接炸语法错！**调用前必须判空！**
### 第 9 课 `【核心必学】` `<choose>`、`<set>` 与 `<sql>` 片段复用
### 第 10 课 `【核心必学】` **`resultMap` 与关联查询（`association` / `collection`）**
一对一/一对多嵌套映射；**当心“嵌套查询导致 1 + N 次 SQL 风暴”**（先查 1 次订单列表，再循环发 100 次 SQL 查明细！）。
### 第 11 课 `【核心必学】` 跨库踩坑（MySQL vs Oracle `jdbcType`）
Oracle 插入 `null` 值时常要求显式写 `#{remark, jdbcType=VARCHAR}` 否则报 `无效的列类型: 1111`！
### 第 12 课 `【进阶精通】` 批量写入高性能姿势（`ExecutorType.BATCH`）
10 万行导入别循环 `insert` 10 万次，用 `BATCH` 执行器或单条多值 `INSERT` 提升 10–30 倍！

## 阶段三：缓存陷阱、插件与 MyBatis-Plus（第 13–19 课）
### 第 13 课 `【核心必学】` 一级缓存（`SqlSession` 级）与二级缓存的**生产坑**
**微服务/分布式部署下强烈建议关闭二级缓存！** 多实例之间内存不共享，极易读到脏数据；缓存统一交给 **Redis** 管理！
### 第 14 课 `【进阶精通】` 分页原理（拦截器 `PageHelper` / MP `PaginationInnerInterceptor`）
**防串线程坑**：`PageHelper.startPage()` 依赖 `ThreadLocal`，必须紧挨着目标查询执行，**绝不能中间插条件判断跳过查询否则污染下一次请求！**
### 第 15 课 `【核心必学】` **职场提效：`MyBatis-Plus` Lambda 条件构造器**
强烈优先用 **`Wrappers.lambdaQuery(User.class).eq(User::getStatus, 1)`**——编译期查列名，重构改字段绝不会悄悄写错字符串！
### 第 16 课 `【核心必学】` MyBatis-Plus 逻辑删除、自动填充与乐观锁 `@Version`
### 第 17 课 `【核心必学】` **复杂 SQL 回归 XML！**
单表 CRUD 用 MyBatis-Plus 省 80% 体力；**多表联查、统计报表、复杂调优 SQL 老老实实写回 MyBatis XML！**
### 第 18 课 `【核心必学】` 常见 `BindingException` 5 秒排查
核对 4 处：Mapper 接口扫描注解、XML 文件路径、`namespace` 全名、`id` 方法名完全一致！
### 第 19 课 `【进阶精通】` 源码执行链路速记（面试加分）
`SqlSession → Executor → StatementHandler → ParameterHandler → ResultSetHandler`。

<details>
<summary>自测：为什么在 Spring Cloud 多台服务器部署的微服务项目里，不推荐直接开启 MyBatis 自带的二级缓存？</summary>
二级缓存默认存在单机 JVM 内存中，A 机器更新了数据无法通知 B 机器缓存失效，多表联查更易产生难以排查的脏读。跨节点缓存应统一使用 Redis。
</details>

## 阶段四：性能审计与通关实战（第 20–22 课）
### 第 20 课 `【核心必学】` 多表联查防分页错乱（`collection` + `LIMIT` 巨坑）
一对多 `LEFT JOIN` 直接做分页，条数按子表行算会少返主表记录！正确做法：**先分页查主表 ID，再批量查子表回填！**
### 第 21 课 `【求职考证】` MyBatis 面试高频 5 问
`#{}` vs `${}`、一级/二级缓存、N+1 问题、`BindingException`、MP 适用边界。
### 第 22 课 `【通关实战】` 搭建 Spring Boot + MyBatis-Plus 订单查询模块
单表分页用 `LambdaQueryWrapper`，按时间+状态统计报表写 XML，并加一条“空 List 入参不炸 `<foreach>` + 排序字段白名单”单测！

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
