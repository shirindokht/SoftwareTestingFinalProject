import java.text.ParseException;
import java.text.SimpleDateFormat;
import java.util.Locale;
import java.util.TimeZone;

// Standalone excerpt of DateHelper.java (kosh20111). Only the two formats
// used by the converter are included. main is a comparison harness.
public class DateHelperReference {
    enum DateFormats {
        D_YYYYMMDD("yyyy-MM-dd"), S_DDMMYYYY("dd/MM/yyyy");

        private final String dateFormat;

        DateFormats(String dateFormat) {
            this.dateFormat = dateFormat;
        }

        public String getDateFormat() {
            return dateFormat;
        }
    }

    public static long parseDate(String date, DateFormats dateFormats) {
        SimpleDateFormat format = new SimpleDateFormat(dateFormats.getDateFormat(), Locale.getDefault());
        try {
            return format.parse(date).getTime();
        } catch (ParseException e) {
            e.printStackTrace();
        }

        return 0;
    }

    public static String getDesiredFormat(DateFormats formats, long date) {
        SimpleDateFormat format = new SimpleDateFormat(formats.getDateFormat(), Locale.getDefault());
        return format.format(date);
    }

    public static void main(String[] args) {
        Locale.setDefault(Locale.US);
        TimeZone.setDefault(TimeZone.getTimeZone("UTC"));
        for (String input : args) {
            long millis = parseDate(input, DateFormats.D_YYYYMMDD);
            System.out.printf("%s -> %s (%d)%n", input,
                    getDesiredFormat(DateFormats.S_DDMMYYYY, millis), millis);
        }
    }
}
