import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.stream.*;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

/**
 * 当当图书数据分析 — Java 本地版
 * 读取 dangdang_books_final.csv，完成 3 个分析任务，结果保存为 TXT
 * 编译: javac -encoding UTF-8 当当图书Java分析.java
 * 运行: java -cp . 当当图书Java分析
 */
public class 当当图书Java分析 {

    static final int COL_NAME      = 0;
    static final int COL_PRICE     = 1;
    static final int COL_ORIGINAL  = 2;
    static final int COL_DISCOUNT  = 3;
    static final int COL_COMMENT   = 4;
    static final int COL_AUTHOR    = 5;
    static final int COL_PUBLISHER = 6;
    static final int COL_DATE      = 7;
    static final int COL_CATEGORY  = 8;

    static final String CSV_PATH  = "C:\\Users\\34390\\Desktop\\资料\\dangdang_books_final.csv";
    static final String OUT_PATH  = "C:\\Users\\34390\\Desktop\\当当图书分析结果.txt";

    static List<String[]> rows = new ArrayList<>();
    static Set<String> categories  = new LinkedHashSet<>();
    static Set<String> publishers = new LinkedHashSet<>();
    static Map<String, Integer>   categoryCount    = new LinkedHashMap<>();
    static Map<String, Double>    categoryPriceSum = new LinkedHashMap<>();
    static Map<String, Integer>   publisherCount   = new LinkedHashMap<>();
    static int    totalBooks = 0;
    static double priceSum   = 0;
    static int    hotBooks   = 0;

    // 拼音 -> 中文映射表
    static final Map<String, String> CATEGORY_CN = new LinkedHashMap<>();
    static {
        CATEGORY_CN.put("xiaoshuo",  "小说");
        CATEGORY_CN.put("wenxue",   "文学");
        CATEGORY_CN.put("keji",     "科技");
        CATEGORY_CN.put("lishi",    "历史");
        CATEGORY_CN.put("sanwen",   "散文");
        CATEGORY_CN.put("lvyou",    "旅游");
        CATEGORY_CN.put("meishi",   "美食");
        CATEGORY_CN.put("meirong",  "美容");
        CATEGORY_CN.put("qinggan",  "情感");
        CATEGORY_CN.put("shenghuo", "生活");
        CATEGORY_CN.put("ertong",   "儿童");
        CATEGORY_CN.put("jingguan", "经管");
        CATEGORY_CN.put("jiaoyu",   "教育");
        CATEGORY_CN.put("jiaju",    "家居");
        CATEGORY_CN.put("manhua",   "漫画");
        CATEGORY_CN.put("waiwen",   "外文");
        CATEGORY_CN.put("kaoyan",   "考研");
        CATEGORY_CN.put("chubanwu", "出版物");
        CATEGORY_CN.put("guoxue",   "国学");
        CATEGORY_CN.put("zhuanji",  "传记");
        CATEGORY_CN.put("qingchun", "青春");
        CATEGORY_CN.put("yinyue",   "音乐");
    }

    static String toChinese(String pinyin) {
        return CATEGORY_CN.getOrDefault(pinyin, pinyin);
    }

    // ========== 数据加载 ==========
    static void loadData() throws IOException {
        try (BufferedReader br = new BufferedReader(
                new InputStreamReader(new FileInputStream(CSV_PATH), StandardCharsets.UTF_8))) {
            br.readLine(); // 跳过表头
            String line;
            while ((line = br.readLine()) != null) {
                if (line.trim().isEmpty()) continue;
                String[] fields = parseCsv(line);
                if (fields.length <= COL_CATEGORY) continue;

                String category   = safe(fields[COL_CATEGORY]);
                String priceStr  = safe(fields[COL_PRICE]);
                String commentStr = safe(fields[COL_COMMENT]);
                String publisher = safe(fields[COL_PUBLISHER]);

                totalBooks++;
                categories.add(category);
                categoryCount.put(category,
                        categoryCount.getOrDefault(category, 0) + 1);

                try {
                    double p = Double.parseDouble(priceStr);
                    priceSum += p;
                    categoryPriceSum.put(category,
                            categoryPriceSum.getOrDefault(category, 0.0) + p);
                } catch (Exception ignore) {}

                publishers.add(publisher);
                publisherCount.put(publisher,
                        publisherCount.getOrDefault(publisher, 0) + 1);

                try {
                    int cc = Integer.parseInt(commentStr.trim());
                    if (cc >= 10000) hotBooks++;
                } catch (Exception ignore) {}

                rows.add(new String[]{category, priceStr, commentStr, publisher});
            }
        }
        System.out.println("加载完成，共 " + totalBooks + " 条有效记录");
    }

    // ========== 输出：数据概览 ==========
    static void writeOverview(PrintWriter out) {
        out.println("当当图书数据分析结果");
        out.println("生成时间: " + LocalDateTime.now()
                .format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")));
        out.println();
        out.printf("  图书总数:       %d%n", totalBooks);
        out.printf("  分类数:         %d%n", categories.size());
        out.printf("  出版社数:       %d%n", publishers.size());
        out.printf("  平均价格:       ¥%.2f%n", priceSum / Math.max(totalBooks, 1));
        out.printf("  热门图书(≥1万): %d%n", hotBooks);
        out.println();
    }

    // ========== Job1: 分类图书数量统计 ==========
    static void writeJob1(PrintWriter out) {
        out.println("========== Job1: 各分类图书数量 ==========");
        categoryCount.entrySet().stream()
                .sorted((a, b) -> b.getValue().compareTo(a.getValue()))
                .forEach(e -> out.printf("  %-20s %d%n",
                        toChinese(e.getKey()), e.getValue()));
        out.println();
    }

    // ========== Job2: 分类平均价格 ==========
    static void writeJob2(PrintWriter out) {
        out.println("========== Job2: 各分类平均价格 ==========");
        categoryCount.entrySet().stream()
                .sorted((a, b) -> b.getValue().compareTo(a.getValue()))
                .forEach(e -> {
                    String cat = e.getKey();
                    double avg = categoryPriceSum
                            .getOrDefault(cat, 0.0) / e.getValue();
                    out.printf("  %-20s 均价: ¥%.2f  (共%d条)%n",
                            toChinese(cat), avg, e.getValue());
                });
        out.println();
    }

    // ========== Job3: 出版社数量 Top10 ==========
    static void writeJob3(PrintWriter out) {
        out.println("========== Job3: 出版社图书数量 Top10 ==========");
        publisherCount.entrySet().stream()
                .sorted((a, b) -> b.getValue().compareTo(a.getValue()))
                .limit(10)
                .forEach(e -> out.printf("  %-20s %d%n",
                        e.getKey(), e.getValue()));
        out.println();
    }

    // ========== CSV 行解析 ==========
    static String[] parseCsv(String line) {
        List<String> result = new ArrayList<>();
        boolean inQuotes = false;
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (c == '"') { inQuotes = !inQuotes; }
            else if (c == ',' && !inQuotes) {
                result.add(sb.toString());
                sb = new StringBuilder();
            } else { sb.append(c); }
        }
        result.add(sb.toString());
        return result.toArray(new String[0]);
    }

    static String safe(String s) {
        return (s == null) ? "" : s.trim();
    }

    // ========== 主程序 ==========
    public static void main(String[] args) {
        try {
            long start = System.currentTimeMillis();
            loadData();

            try (PrintWriter out = new PrintWriter(
                    new OutputStreamWriter(
                            new FileOutputStream(OUT_PATH),
                            StandardCharsets.UTF_8))) {

                writeOverview(out);
                writeJob1(out);
                writeJob2(out);
                writeJob3(out);

                long end = System.currentTimeMillis();
                out.printf("%n完成！耗时 %d ms%n", end - start);
            }

            System.out.println("结果已保存至: " + OUT_PATH);

        } catch (Exception e) {
            System.out.println("错误: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
