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
 * Job3: 出版社图书数量Top10
 * 运行: hadoop jar mr.jar Job3PublisherTop10 <input> <output>
 */
public class Job3PublisherTop10 {

    // Mapper: 出版社 -> 1
    public static class PublisherTop10Mapper extends Mapper<LongWritable, Text, Text, LongWritable> {
        private Text outKey = new Text();
        private LongWritable outVal = new LongWritable(1L);

        @Override
        protected void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (key.get() == 0 && line.contains("book_name")) return;

            String[] fields = parseCsv(line);
            if (fields.length > 6) {
                String publisher = fields[6].trim();
                if (!publisher.isEmpty()) {
                    outKey.set(publisher);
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

    // Reducer: 聚合后取Top10
    public static class PublisherTop10Reducer extends Reducer<Text, LongWritable, Text, LongWritable> {
        private TreeMap<Long, List<String>> topMap = new TreeMap<>(Collections.reverseOrder());

        @Override
        protected void reduce(Text key, Iterable<LongWritable> values, Context context)
                throws IOException, InterruptedException {
            long sum = 0;
            for (LongWritable v : values) sum += v.get();

            if (!topMap.containsKey(sum)) topMap.put(sum, new ArrayList<>());
            topMap.get(sum).add(key.toString());

            // 控制只保留前10
            if (topMap.size() > 10) {
                Long lastKey = topMap.lastKey();
                List<String> list = topMap.get(lastKey);
                if (list.size() > 1) list.remove(list.size() - 1);
                else topMap.remove(lastKey);
            }
        }

        @Override
        protected void cleanup(Context context) throws IOException, InterruptedException {
            LongWritable outVal = new LongWritable();
            int rank = 0;
            for (Map.Entry<Long, List<String>> entry : topMap.entrySet()) {
                for (String publisher : entry.getValue()) {
                    if (rank >= 10) return;
                    outVal.set(entry.getKey());
                    context.write(new Text(publisher), outVal);
                    rank++;
                }
            }
        }
    }

    // Driver
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: Job3PublisherTop10 <input path> <output path>");
            System.exit(-1);
        }

        Configuration conf = new Configuration();
        Job job = Job.getInstance(conf, "Publisher Top10");
        job.setJarByClass(Job3PublisherTop10.class);
        job.setMapperClass(PublisherTop10Mapper.class);
        job.setReducerClass(PublisherTop10Reducer.class);
        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(LongWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(LongWritable.class);
        job.setNumReduceTasks(1);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
