import java.io.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.*;

/**
 * 数据导出工具 - 从HDFS读取MapReduce结果并导出为JSON
 * 供JavaFX可视化使用
 */
public class DataExporter {
    
    // HDFS WebUI地址（如果配置了）
    private static final String HDFS_NAMENODE = "http://hadoop1:9870";
    
    /**
     * 从本地文件或HDFS读取数据
     */
    public static List<String> readFromHDFS(String hdfsPath) throws IOException {
        List<String> lines = new ArrayList<>();
        
        // 方法1: 通过hadoop fs命令读取
        ProcessBuilder pb = new ProcessBuilder("hdfs", "dfs", "-cat", hdfsPath);
        pb.redirectErrorStream(true);
        Process process = pb.start();
        
        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(process.getInputStream()))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (!line.contains("INFO") && !line.trim().isEmpty()) {
                    lines.add(line);
                }
            }
        }
        
        return lines;
    }
    
    /**
     * 导出分类统计数据为JSON
     */
    public static void exportCategoryData(String outputPath) throws IOException {
        List<String> lines = readFromHDFS("/output/category_count/part-00000");
        StringBuilder json = new StringBuilder("[\n");
        
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            String[] parts = line.split("\\s+");
            if (parts.length >= 2) {
                String category = parts[0];
                int count = Integer.parseInt(parts[1]);
                json.append(String.format("  {\"name\": \"%s\", \"value\": %d}", 
                    category, count));
                if (i < lines.size() - 1) json.append(",");
                json.append("\n");
            }
        }
        json.append("]");
        
        writeToFile(outputPath, json.toString());
        System.out.println("分类数据已导出: " + outputPath);
    }
    
    /**
     * 导出价格统计数据为JSON
     */
    public static void exportPriceData(String outputPath) throws IOException {
        List<String> lines = readFromHDFS("/output/price_stats/part-00000");
        StringBuilder json = new StringBuilder("[\n");
        
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            String[] parts = line.split("\\s+");
            if (parts.length >= 5) {
                String category = parts[0];
                int count = Integer.parseInt(parts[1]);
                double avg = Double.parseDouble(parts[2]);
                double min = Double.parseDouble(parts[3]);
                double max = Double.parseDouble(parts[4]);
                
                json.append(String.format(
                    "  {\"category\": \"%s\", \"count\": %d, \"avg\": %.2f, \"min\": %.2f, \"max\": %.2f}",
                    category, count, avg, min, max));
                if (i < lines.size() - 1) json.append(",");
                json.append("\n");
            }
        }
        json.append("]");
        
        writeToFile(outputPath, json.toString());
        System.out.println("价格数据已导出: " + outputPath);
    }
    
    /**
     * 导出出版社数据为JSON
     */
    public static void exportPublisherData(String outputPath) throws IOException {
        List<String> lines = readFromHDFS("/output/publisher_count/part-00000");
        StringBuilder json = new StringBuilder("[\n");
        
        // 按数量排序
        lines.sort((a, b) -> {
            int countA = Integer.parseInt(a.trim().split("\\s+")[1]);
            int countB = Integer.parseInt(b.trim().split("\\s+")[1]);
            return Integer.compare(countB, countA);
        });
        
        // 只取Top 10
        int limit = Math.min(10, lines.size());
        for (int i = 0; i < limit; i++) {
            String line = lines.get(i).trim();
            String[] parts = line.split("\\s+", 2);
            if (parts.length >= 2) {
                String publisher = parts[0];
                int count = Integer.parseInt(parts[1].trim().split("\\s+")[0]);
                json.append(String.format("  {\"name\": \"%s\", \"value\": %d}", 
                    publisher, count));
                if (i < limit - 1) json.append(",");
                json.append("\n");
            }
        }
        json.append("]");
        
        writeToFile(outputPath, json.toString());
        System.out.println("出版社数据已导出: " + outputPath);
    }
    
    /**
     * 导出评论量分档数据为JSON
     */
    public static void exportCommentData(String outputPath) throws IOException {
        List<String> lines = readFromHDFS("/output/comment_tier/part-00000");
        StringBuilder json = new StringBuilder("[\n");
        
        for (int i = 0; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            String[] parts = line.split("\\s+");
            if (parts.length >= 5) {
                String tier = parts[0];
                int count = Integer.parseInt(parts[1]);
                double avgPrice = Double.parseDouble(parts[2]);
                double minPrice = Double.parseDouble(parts[3]);
                double maxPrice = Double.parseDouble(parts[4]);
                
                json.append(String.format(
                    "  {\"tier\": \"%s\", \"count\": %d, \"avgPrice\": %.2f, \"minPrice\": %.2f, \"maxPrice\": %.2f}",
                    tier, count, avgPrice, minPrice, maxPrice));
                if (i < lines.size() - 1) json.append(",");
                json.append("\n");
            }
        }
        json.append("]");
        
        writeToFile(outputPath, json.toString());
        System.out.println("评论量数据已导出: " + outputPath);
    }
    
    private static void writeToFile(String path, String content) throws IOException {
        try (BufferedWriter writer = new BufferedWriter(new FileWriter(path))) {
            writer.write(content);
        }
    }
    
    public static void main(String[] args) {
        try {
            String basePath = "data/";
            
            // 创建数据目录
            new File(basePath).mkdirs();
            
            // 导出所有数据
            exportCategoryData(basePath + "category_data.json");
            exportPriceData(basePath + "price_data.json");
            exportPublisherData(basePath + "publisher_data.json");
            exportCommentData(basePath + "comment_data.json");
            
            System.out.println("\n所有数据导出完成！");
            
        } catch (Exception e) {
            System.err.println("导出失败: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
