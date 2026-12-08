import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.MessageFormat;

/** Compare two time-unit expressions using Java's MessageFormat. */
public class TimeUnitFormatCompare {

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println(
                "Usage: java TimeUnitFormatCompare.java <comparison.tsv>"
            );
            System.exit(2);
        }

        try (var reader = Files.newBufferedReader(
                Path.of(args[0]), StandardCharsets.UTF_8)) {

            String line;

            while ((line = reader.readLine()) != null) {
                String[] fields = line.split("\t", -1);

                if (fields.length != 5) {
                    throw new IllegalArgumentException(
                        "Expected five fields"
                    );
                }

                String locale = fields[0];
                String unit = fields[1];
                int quantity = Integer.parseInt(fields[2]);

                try {
                    String upstream = MessageFormat.format(
                        fields[3], quantity
                    );

                    String generated = MessageFormat.format(
                        fields[4], quantity
                    );

                    String status = upstream.equals(generated)
                        ? "EQUIVALENT"
                        : "CHANGED";

                    System.out.printf(
                        "%s\t%s\t%d\t%s\t%s\t%s%n",
                        locale, unit, quantity,
                        status, upstream, generated
                    );

                } catch (IllegalArgumentException e) {
                    System.out.printf(
                        "%s\t%s\t%d\tERROR\t%s\t%n",
                        locale, unit, quantity,
                        e.getMessage()
                    );
                }
            }
        }
    }
}