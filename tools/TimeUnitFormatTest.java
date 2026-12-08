import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.MessageFormat;

/** Verify literal unit forms against Java's MessageFormat implementation. */
public class TimeUnitFormatTest {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println("Usage: java TimeUnitFormatTest.java <fixture.tsv>");
            System.exit(2);
        }
        int total = 0;
        int failures = 0;
        try (var reader = Files.newBufferedReader(Path.of(args[0]), StandardCharsets.UTF_8)) {
            String line;
            while ((line = reader.readLine()) != null) {
                total++;
                try {
                    String[] fields = line.split("\t", -1);
                    if (fields.length != 3) throw new IllegalArgumentException("Expected three fields");
                    int quantity = Integer.parseInt(fields[1]);
                    if (quantity < 0) throw new IllegalArgumentException("Negative quantity");
                    String actual = MessageFormat.format(fields[0], quantity);
                    if (!actual.equals(fields[2])) {
                        failures++;
                        System.err.printf("Line %d, quantity %d: expected [%s], got [%s]%n",
                                total, quantity, fields[2], actual);
                    }
                } catch (IllegalArgumentException e) {
                    failures++;
                    System.err.printf("Line %d: %s%n", total, e.getMessage());
                }
            }
        }
        System.out.printf("%d cases, %d passed, %d failed%n", total, total - failures, failures);
        if (total == 0 || failures != 0) System.exit(1);
    }
}
