import javafx.application.Application;
import javafx.scene.Scene;
import javafx.scene.web.WebView;
import javafx.stage.Stage;
import javafx.concurrent.Worker;

public class BookAnalysisApp extends Application {
    
    @Override
    public void start(Stage primaryStage) {
        WebView webView = new WebView();
        
        // 数据准备 - 从HDFS结果整理
        String categoryData = "[\n" +
            "{name: '小说', value: 9868},\n" +
            "{name: '文学', value: 8895},\n" +
            "{name: '科技', value: 8560},\n" +
            "{name: '历史', value: 7517},\n" +
            "{name: '散文', value: 7413},\n" +
            "{name: '旅游', value: 5764},\n" +
            "{name: '美食', value: 5550},\n" +
            "{name: '美容', value: 5219},\n" +
            "{name: '情感', value: 4558},\n" +
            "{name: '生活', value: 4008}\n" +
            "]";
        
        String priceData = "[\n" +
            "{category: '音乐', avg: 79.84, min: 9.00, max: 921.60},\n" +
            "{category: '教育', avg: 79.67, min: 1.20, max: 7600.00},\n" +
            "{category: '科技', avg: 74.17, min: 2.10, max: 6664.00},\n" +
            "{category: '经管', avg: 73.99, min: 4.17, max: 684.00},\n" +
            "{category: '外文', avg: 58.05, min: 4.00, max: 2199.10},\n" +
            "{category: '小说', avg: 53.06, min: 2.10, max: 935.20},\n" +
            "{category: '传记', avg: 50.54, min: 7.30, max: 553.60},\n" +
            "{category: '考研', avg: 50.16, min: 1.00, max: 949.00},\n" +
            "{category: '情感', avg: 48.97, min: 3.04, max: 640.00},\n" +
            "{category: '散文', avg: 47.13, min: 1.80, max: 2920.40}\n" +
            "]";
        
        String publisherData = "[\n" +
            "{name: '人民邮电出版社', value: 2294},\n" +
            "{name: '清华大学出版社', value: 2068},\n" +
            "{name: '化学工业出版社', value: 1982},\n" +
            "{name: '江苏凤凰文艺出版社', value: 1745},\n" +
            "{name: '中信出版社', value: 1587},\n" +
            "{name: '湖南文艺出版社', value: 1556},\n" +
            "{name: '机械工业出版社', value: 1384},\n" +
            "{name: '中国纺织出版社', value: 1307},\n" +
            "{name: '河南科学技术出版社', value: 1302},\n" +
            "{name: '电子工业出版社', value: 1260}\n" +
            "]";
        
        String commentData = "[\n" +
            "{tier: '零评论', count: 32779, avgPrice: 37.62},\n" +
            "{tier: '低评论(1-1千)', count: 35689, avgPrice: 57.09},\n" +
            "{tier: '中评论(1千-1万)', count: 13949, avgPrice: 57.20},\n" +
            "{tier: '高评论(1-10万)', count: 5865, avgPrice: 47.90},\n" +
            "{tier: '热门图书(≥10万)', count: 1030, avgPrice: 42.77}\n" +
            "]";
        
        String html = "<!DOCTYPE html>\n" +
            "<html>\n" +
            "<head>\n" +
            "    <meta charset=\"UTF-8\">\n" +
            "    <title>当当图书数据分析可视化</title>\n" +
            "    <script src=\"https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js\"></script>\n" +
            "    <style>\n" +
            "        body { font-family: 'Microsoft YaHei', sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }\n" +
            "        h1 { text-align: center; color: #333; margin-bottom: 30px; }\n" +
            "        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; max-width: 1400px; margin: 0 auto; }\n" +
            "        .chart-container { background: white; border-radius: 8px; padding: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }\n" +
            "        .chart { width: 100%; height: 350px; }\n" +
            "        .full-width { grid-column: 1 / -1; }\n" +
            "        .stats { background: #e3f2fd; padding: 15px; border-radius: 8px; margin-bottom: 20px; }\n" +
            "        .stats h3 { margin: 0 0 10px 0; color: #1976d2; }\n" +
            "        .stats p { margin: 5px 0; color: #555; }\n" +
            "    </style>\n" +
            "</head>\n" +
            "<body>\n" +
            "    <h1>📚 当当图书数据分析可视化报告</h1>\n" +
            "    \n" +
            "    <div class=\"stats\">\n" +
            "        <h3>📊 数据概览</h3>\n" +
            "        <p><strong>总数据量：</strong>89,313 本图书（清洗后）</p>\n" +
            "        <p><strong>分析维度：</strong>分类统计、价格分析、出版社排名、评论量分档</p>\n" +
            "        <p><strong>数据来源：</strong>当当网 22 个分类，100,000+ 原始数据经 MapReduce 清洗</p>\n" +
            "    </div>\n" +
            "    \n" +
            "    <div class=\"grid\">\n" +
            "        <div class=\"chart-container\">\n" +
            "            <div id=\"chart1\" class=\"chart\"></div>\n" +
            "        </div>\n" +
            "        <div class=\"chart-container\">\n" +
            "            <div id=\"chart2\" class=\"chart\"></div>\n" +
            "        </div>\n" +
            "        <div class=\"chart-container full-width\">\n" +
            "            <div id=\"chart3\" class=\"chart\"></div>\n" +
            "        </div>\n" +
            "        <div class=\"chart-container\">\n" +
            "            <div id=\"chart4\" class=\"chart\"></div>\n" +
            "        </div>\n" +
            "        <div class=\"chart-container\">\n" +
            "            <div id=\"chart5\" class=\"chart\"></div>\n" +
            "        </div>\n" +
            "    </div>\n" +
            "    \n" +
            "    <script>\n" +
            "        // 分类统计 - 饼图\n" +
            "        var chart1 = echarts.init(document.getElementById('chart1'));\n" +
            "        var categoryData = " + categoryData + ";\n" +
            "        chart1.setOption({\n" +
            "            title: { text: '图书分类分布', left: 'center' },\n" +
            "            tooltip: { trigger: 'item', formatter: '{b}: {c}本 ({d}%)' },\n" +
            "            legend: { orient: 'vertical', left: 'left', top: 'middle' },\n" +
            "            series: [{\n" +
            "                type: 'pie',\n" +
            "                radius: ['40%', '70%'],\n" +
            "                avoidLabelOverlap: false,\n" +
            "                itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },\n" +
            "                label: { show: false },\n" +
            "                emphasis: { label: { show: true, fontSize: 16, fontWeight: 'bold' } },\n" +
            "                data: categoryData\n" +
            "            }]\n" +
            "        });\n" +
            "        \n" +
            "        // 价格统计 - 柱状图\n" +
            "        var chart2 = echarts.init(document.getElementById('chart2'));\n" +
            "        var priceData = " + priceData + ";\n" +
            "        chart2.setOption({\n" +
            "            title: { text: '各分类图书均价对比', left: 'center' },\n" +
            "            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },\n" +
            "            xAxis: { type: 'category', data: priceData.map(d => d.category), axisLabel: { rotate: 45 } },\n" +
            "            yAxis: { type: 'value', name: '均价(元)' },\n" +
            "            series: [{\n" +
            "                data: priceData.map(d => d.avg),\n" +
            "                type: 'bar',\n" +
            "                itemStyle: {\n" +
            "                    color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [\n" +
            "                        { offset: 0, color: '#83bff6' },\n" +
            "                        { offset: 0.5, color: '#188df0' },\n" +
            "                        { offset: 1, color: '#188df0' }\n" +
            "                    ])\n" +
            "                }\n" +
            "            }]\n" +
            "        });\n" +
            "        \n" +
            "        // 出版社排名 - 横向柱状图\n" +
            "        var chart3 = echarts.init(document.getElementById('chart3'));\n" +
            "        var publisherData = " + publisherData + ";\n" +
            "        chart3.setOption({\n" +
            "            title: { text: '出版社图书数量 Top 10', left: 'center' },\n" +
            "            tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },\n" +
            "            xAxis: { type: 'value', name: '图书数量' },\n" +
            "            yAxis: { type: 'category', data: publisherData.map(d => d.name).reverse() },\n" +
            "            series: [{\n" +
            "                data: publisherData.map(d => d.value).reverse(),\n" +
            "                type: 'bar',\n" +
            "                itemStyle: { color: '#5470c6' },\n" +
            "                label: { show: true, position: 'right' }\n" +
            "            }]\n" +
            "        });\n" +
            "        \n" +
            "        // 评论量分档 - 柱状图\n" +
            "        var chart4 = echarts.init(document.getElementById('chart4'));\n" +
            "        var commentData = " + commentData + ";\n" +
            "        chart4.setOption({\n" +
            "            title: { text: '评论量分档统计', left: 'center' },\n" +
            "            tooltip: { trigger: 'axis' },\n" +
            "            xAxis: { type: 'category', data: commentData.map(d => d.tier), axisLabel: { rotate: 30 } },\n" +
            "            yAxis: { type: 'value', name: '图书数量' },\n" +
            "            series: [{\n" +
            "                data: commentData.map(d => d.count),\n" +
            "                type: 'bar',\n" +
            "                itemStyle: { color: '#91cc75' },\n" +
            "                label: { show: true, position: 'top' }\n" +
            "            }]\n" +
            "        });\n" +
            "        \n" +
            "        // 评论量与均价关系 - 折线图\n" +
            "        var chart5 = echarts.init(document.getElementById('chart5'));\n" +
            "        chart5.setOption({\n" +
            "            title: { text: '评论量与均价关系', left: 'center' },\n" +
            "            tooltip: { trigger: 'axis' },\n" +
            "            xAxis: { type: 'category', data: commentData.map(d => d.tier), axisLabel: { rotate: 30 } },\n" +
            "            yAxis: { type: 'value', name: '均价(元)' },\n" +
            "            series: [{\n" +
            "                data: commentData.map(d => d.avgPrice),\n" +
            "                type: 'line',\n" +
            "                smooth: true,\n" +
            "                itemStyle: { color: '#fac858' },\n" +
            "                lineStyle: { width: 3 },\n" +
            "                symbol: 'circle',\n" +
            "                symbolSize: 10,\n" +
            "                label: { show: true, position: 'top', formatter: '{c}元' }\n" +
            "            }]\n" +
            "        });\n" +
            "        \n" +
            "        // 响应式调整\n" +
            "        window.addEventListener('resize', function() {\n" +
            "            chart1.resize();\n" +
            "            chart2.resize();\n" +
            "            chart3.resize();\n" +
            "            chart4.resize();\n" +
            "            chart5.resize();\n" +
            "        });\n" +
            "    </script>\n" +
            "</body>\n" +
            "</html>";
        
        webView.getEngine().loadContent(html);
        
        // 等待页面加载完成后截图
        webView.getEngine().getLoadWorker().stateProperty().addListener((obs, oldState, newState) -> {
            if (newState == Worker.State.SUCCEEDED) {
                System.out.println("页面加载完成，可以截图保存");
            }
        });
        
        Scene scene = new Scene(webView, 1400, 900);
        primaryStage.setTitle("当当图书数据分析可视化");
        primaryStage.setScene(scene);
        primaryStage.show();
    }
    
    public static void main(String[] args) {
        launch(args);
    }
}
