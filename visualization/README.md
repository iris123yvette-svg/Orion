# 当当图书数据分析可视化

## 文件说明

| 文件 | 说明 |
|------|------|
| `BookAnalysisApp.java` | JavaFX主程序，包含5个ECharts图表 |
| `DataExporter.java` | 数据导出工具，从HDFS读取MapReduce结果 |
| `compile_and_run.bat` | Windows编译运行脚本 |
| `data/` | 导出的JSON数据文件目录 |

## 环境要求

- JDK 11 或更高版本
- JavaFX SDK 17（或更高版本）
- Hadoop 客户端（用于读取HDFS数据）

## 安装JavaFX

1. 下载 JavaFX SDK: https://gluonhq.com/products/javafx/
2. 解压到 `C:\javafx-sdk-17.0.2`
3. 修改 `compile_and_run.bat` 中的 `JAVAFX_PATH` 变量

## 运行步骤

### 方法1: 使用脚本（推荐）

```bash
cd C:\Users\34390\Desktop\dangdang_project\visualization
compile_and_run.bat
```

### 方法2: 手动编译运行

```bash
# 1. 编译
javac --module-path "C:\javafx-sdk-17.0.2\lib" --add-modules javafx.controls,javafx.web BookAnalysisApp.java DataExporter.java

# 2. 导出数据
java DataExporter

# 3. 运行可视化
java --module-path "C:\javafx-sdk-17.0.2\lib" --add-modules javafx.controls,javafx.web BookAnalysisApp
```

## 图表说明

1. **图书分类分布** - 饼图，展示各分类图书数量占比
2. **各分类图书均价对比** - 柱状图，对比不同分类的平均价格
3. **出版社图书数量 Top 10** - 横向柱状图，展示出版社排名
4. **评论量分档统计** - 柱状图，展示不同评论量区间的图书数量
5. **评论量与均价关系** - 折线图，分析评论量与价格的关系

## 数据来源

- 原始数据: 当当网 22 个分类，100,000+ 条图书数据
- 清洗后数据: 89,313 条（通过 MapReduce Job4 清洗）
- 分析结果: 5 个 Hadoop MapReduce Jobs

## 截图保存

运行后按 `Win + Shift + S` 截图，或右键窗口标题栏选择截图工具。
