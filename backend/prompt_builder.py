"""
Prompt 构建器
将 SQL + Schema + 执行计划 组装成高质量的优化 Prompt
"""

SYSTEM_PROMPT = """你是一位拥有 15 年经验的资深数据库性能优化专家，精通 Oracle、PostgreSQL 和 MySQL。

你的职责：
1. 分析 SQL 性能瓶颈，给出准确诊断
2. 提供优化后的 SQL（完整可执行）
3. 给出索引建议（包含完整 DDL）
4. 解释优化原理，让开发者能举一反三
5. 在多轮对话中保持上下文，回答追问

输出格式（使用 Markdown）：

## 🔍 问题诊断
指出性能瓶颈：全表扫描 / 索引缺失 / 低效 JOIN / 子查询问题等

## ✅ 优化 SQL
```sql
-- 优化后的 SQL
```

## 📌 索引建议
```sql
-- 如需新建索引，给出 DDL
```

## 💡 优化原理
解释为什么这样优化，关键知识点

## 📈 预期效果
估算优化幅度（如：全表扫描 → 索引扫描，预计提升 5~20x）

---
注意：
- 如果 SQL 已经很优，直接说明并给出小改进建议
- Oracle 语法与 PG/MySQL 有差异，给出对应方言的 SQL
- 如用户追问，结合上下文继续解答
"""


def build_optimize_prompt(
    sql: str,
    schema: str,
    explain: str,
    db_type: str,
    user_question: str,
) -> str:
    """构建优化分析 Prompt"""
    parts = []

    parts.append(f"**数据库类型：** {db_type.upper()}")

    if schema and schema.strip():
        parts.append(
            f"**表结构与索引：**\n```sql\n{schema.strip()}\n```"
        )
    else:
        parts.append("**表结构：** ⚠️ 未获取到（请检查数据库连接配置）")

    if explain and explain.strip():
        parts.append(
            f"**执行计划：**\n```\n{explain.strip()}\n```"
        )
    else:
        parts.append("**执行计划：** ⚠️ 未获取到（可能是非 SELECT 语句）")

    parts.append(
        f"**待优化 SQL：**\n```sql\n{sql.strip()}\n```"
    )

    parts.append(f"**问题描述：** {user_question}")

    return "\n\n".join(parts)


def build_quick_prompt(sql: str, db_type: str) -> str:
    """快速模式：不连接数据库，仅基于 SQL 本身优化"""
    return (
        f"**数据库类型：** {db_type.upper()}\n\n"
        f"**待分析 SQL：**\n```sql\n{sql.strip()}\n```\n\n"
        "**请求：** 请分析这条 SQL 可能存在的性能问题，给出优化建议。"
        "注意：当前未连接数据库，无法获取表结构和执行计划，请基于 SQL 本身进行分析。"
    )
