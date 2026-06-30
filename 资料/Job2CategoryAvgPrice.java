import java.io.IOException;
import java.util.*;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/**
 * Job2: 分类平均价格
 * 运行: hadoop jar mr.jar Job2CategoryAvgPrice <input> <output>
 */
public class Job2CategoryAvgPrice {

    // Mapper: 分类 -> 价格*100
    public static class CategoryAvgPriceMapper extends Mapper<LongWritable, Text, Text, LongWritable> {
        private Text outKey = new Text();
        private LongWritable outVal = new LongWritable();

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (key.get() == 0 && line.contains("book_name")) return;

            String[] fields = parseCsv(line);
            if (fields.length > 8) {
                String category = fields[8].trim();
                String priceStr = fields[1].trim();
                if (!category.isEmpty() && !priceStr.isEmpty()) {
                    try {
                        double price = Double.parseDouble(priceStr);
                        long priceScaled = Math.round(price * 100);
                        outKey.set(category);
                        outVal.set(priceScaled);
                        context.write(outKey, outVal);
                    } catch (NumberFormatException ignore) {}
                }
            }
        }

        private String[] parseCsv(String line) {
            List<String> result = new ArrayList<>();
            boolean inQuotes = false;
            StringBuilder sb = new StringBuilder();
            for (int i = 0; i < line.length(); i++) {
                char c = line.charAt(i);
                if (c == '"') inQuotes = !inQuotes;
                else if (c == ',' && !inQuotes) { result.add(sb.toString()); sb = new StringBuilder(); }
                else sb.append(c);
            }
            result.add(sb.toString());
            return result.toArray(new String[0]);
        }
    }

    // Reducer: 分类 -> 平均价格
    public static class CategoryAvgPriceReducer extends Reducer<Text, LongWritable, Text, Text> {
        private Text outVal = new Text();

        @Override
        protected void reduce(Text key, Iterable<LongWritable> values, Context context)
                throws IOException, InterruptedException {
            long sum = 0;
            int count = 0;
            for (LongWritable v : values) { sum += v.get(); count++; }
            double avg = sum / 100.0 / count;
            avg = Math.round(avg * 100.0) / 100.0;
            outVal.set(String.format("%.2f", avg));
            context.write(key, outVal);
        }
    }

    // Driver
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: Job2CategoryAvgPrice <input path> <output path>");
            System.exit(-1);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "Category Avg Price");
        job.setJarByClass(Job2CategoryAvgPrice.class);
        job.setMapperClass(CategoryAvgPriceMapper.class);
        job.setReducerClass(CategoryAvgPriceReducer.class);
        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(LongWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
