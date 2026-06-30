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
 * Job1: 分类图书数量统计
 * 运行: hadoop jar mr.jar Job1CategoryCount <input> <output>
 */
public class Job1CategoryCount {

    // Mapper: 分类 -> 1
    public static class CategoryCountMapper extends Mapper<LongWritable, Text, Text, LongWritable> {
        private Text outKey = new Text();
        private LongWritable outVal = new LongWritable(1L);

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (key.get() == 0 && line.contains("book_name")) return;

            String[] fields = parseCsv(line);
            if (fields.length > 8) {
                String category = fields[8].trim();
                if (!category.isEmpty()) {
                    outKey.set(category);
                    context.write(outKey, outVal);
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

    // Reducer: 分类 -> 总数
    public static class CategoryCountReducer extends Reducer<Text, LongWritable, Text, LongWritable> {
        private LongWritable outVal = new LongWritable();

        @Override
        protected void reduce(Text key, Iterable<LongWritable> values, Context context)
                throws IOException, InterruptedException {
            long sum = 0;
            for (LongWritable v : values) sum += v.get();
            outVal.set(sum);
            context.write(key, outVal);
        }
    }

    // Driver
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: Job1CategoryCount <input path> <output path>");
            System.exit(-1);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "Category Count");
        job.setJarByClass(Job1CategoryCount.class);
        job.setMapperClass(CategoryCountMapper.class);
        job.setReducerClass(CategoryCountReducer.class);
        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(LongWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(LongWritable.class);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
