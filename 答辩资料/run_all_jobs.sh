#!/bin/bash
# -*- coding: utf-8 -*-
"""
当当图书数据分析 - Hadoop MapReduce 全部作业脚本
Hadoop 3.1.3 集群运行
评分要求: 5个分析Job + 1个清洗Job (全程MapReduce)

【集群信息】
hadoop1: NameNode/DataNode/NodeManager/ZooKeeper
hadoop2: SecondaryNameNode/DataNode/NodeManager/ZooKeeper
hadoop3: ResourceManager/DataNode/NodeManager/ZooKeeper

【数据路径】
HDFS输入: /input/dangdang/dangdang_books_final.csv
HDFS清洗输出: /output/cleaned_data
"""

set -e
HDFS_INPUT="/input/dangdang/dangdang_books_final.csv"
STREAMING_JAR="$HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.1.3.jar"

echo "========================================="
echo "当当图书数据分析 - MapReduce 全部作业"
echo "========================================="

# ===== Job 4: 数据清洗（最先运行，满足"全程MapReduce"评分要求）=====
echo ""
echo ">>> [Job 4] 数据清洗: 过滤空字段/非法价格/非法日期..."
hadoop jar $STREAMING_JAR \
  -files job4_mapper.py,job4_reducer.py \
  -mapper "python3 job4_mapper.py" \
  -reducer "python3 job4_reducer.py" \
  -input $HDFS_INPUT \
  -output /output/cleaned_data \
  -numReduceTasks 1

echo "清洗后数据条数:"
hdfs dfs -cat /output/cleaned_data/part-00000 | wc -l

# ===== Job 1: 各分类图书数量统计 =====
echo ""
echo ">>> [Job 1] 各分类图书数量统计..."
hadoop jar $STREAMING_JAR \
  -files job1_mapper.py,job1_reducer.py \
  -mapper "python3 job1_mapper.py" \
  -reducer "python3 job1_reducer.py" \
  -input /output/cleaned_data/part-00000 \
  -output /output/category_count

echo "分类统计结果:"
hdfs dfs -cat /output/category_count/part-00000 | sort -k2 -nr | head -25

# ===== Job 2: 各分类价格统计 =====
echo ""
echo ">>> [Job 2] 各分类价格统计..."
hadoop jar $STREAMING_JAR \
  -files job2_mapper.py,job2_reducer.py \
  -mapper "python3 job2_mapper.py" \
  -reducer "python3 job2_reducer.py" \
  -input /output/cleaned_data/part-00000 \
  -output /output/price_stats

echo "价格统计结果:"
hdfs dfs -cat /output/price_stats/part-00000

# ===== Job 3: 出版社分布 Top10 =====
echo ""
echo ">>> [Job 3] 出版社分布 Top10..."
hadoop jar $STREAMING_JAR \
  -files job3_mapper.py,job3_reducer.py \
  -mapper "python3 job3_mapper.py" \
  -reducer "python3 job3_reducer.py" \
  -input /output/cleaned_data/part-00000 \
  -output /output/publisher_count

echo "出版社 Top10:"
hdfs dfs -cat /output/publisher_count/part-00000 | sort -k2 -nr | head -10

# ===== Job 5: 图书热度（评论量）分析 =====
echo ""
echo ">>> [Job 5] 图书热度（评论量）分析..."
hadoop jar $STREAMING_JAR \
  -files job5_mapper.py,job5_reducer.py \
  -mapper "python3 job5_mapper.py" \
  -reducer "python3 job5_reducer.py" \
  -input /output/cleaned_data/part-00000 \
  -output /output/comment_tier \
  -numReduceTasks 1

echo "评论量分档结果:"
hdfs dfs -cat /output/comment_tier/part-00000

echo ""
echo "========================================="
echo "全部作业完成！"
echo "========================================="
