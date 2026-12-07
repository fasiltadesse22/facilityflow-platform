import java.util.function.Supplier;

/** E04: fixed inputs with independently specified expected values. Not application code. */
public final class NumericProbe {
    private static int checks;
    private static int marks;
    private static String trace = "";
    private static int mark(int n) { trace += n; return n; }
    private static boolean touched() { marks++; return true; }
    private static void check(String name, String expected, Supplier<?> operation) {
        String actual;
        try { actual = String.valueOf(operation.get()); }
        catch (ArithmeticException e) { actual = e.getClass().getSimpleName(); }
        System.out.println("CASE " + name + " | expected=" + expected + " | actual=" + actual);
        if (!expected.equals(actual)) throw new AssertionError(name + ": " + actual);
        checks++;
    }
    public static void main(String[] args) {
        check("byte-range", "-128:127", () -> Byte.MIN_VALUE + ":" + Byte.MAX_VALUE);
        check("short-range", "-32768:32767", () -> Short.MIN_VALUE + ":" + Short.MAX_VALUE);
        check("char-range", "0:65535", () -> (int) Character.MIN_VALUE + ":" + (int) Character.MAX_VALUE);
        check("int-range", "-2147483648:2147483647", () -> Integer.MIN_VALUE + ":" + Integer.MAX_VALUE);
        check("long-range", "-9223372036854775808:9223372036854775807", () -> Long.MIN_VALUE + ":" + Long.MAX_VALUE);
        int max = Integer.MAX_VALUE, min = Integer.MIN_VALUE, one = 1, zero = 0;
        long lmax = Long.MAX_VALUE, lmin = Long.MIN_VALUE;
        check("int-max-plus-one", "-2147483648", () -> max + one);
        check("int-min-minus-one", "2147483647", () -> min - one);
        check("long-max-plus-one", "-9223372036854775808", () -> lmax + one);
        check("long-min-minus-one", "9223372036854775807", () -> lmin - one);
        check("int-exact-add", "ArithmeticException", () -> Math.addExact(max, one));
        check("int-exact-subtract", "ArithmeticException", () -> Math.subtractExact(min, one));
        check("long-exact-add", "ArithmeticException", () -> Math.addExact(lmax, 1L));
        check("exact-valid", "2147483647", () -> Math.addExact(max - one, one));
        check("long-assignment-too-late", "-2147483648", () -> { long result = max + one; return result; });
        check("widen-before-add", "2147483648", () -> (long) max + one);
        check("multiply-before-widen", "-1794967296", () -> { int a = 50000, b = 50000; long result = a*b; return result; });
        check("widen-before-multiply", "2500000000", () -> 50000L * 50000);
        check("exact-multiply", "ArithmeticException", () -> Math.multiplyExact(50000, 50000));
        check("narrow-byte", "-126", () -> (byte) 130);
        check("narrow-char", "65535", () -> (int) (char) -1);
        check("narrow-long", "0", () -> (int) 4294967296L);
        check("exact-narrow", "ArithmeticException", () -> Math.toIntExact(4294967296L));
        check("float-widen-loss", "16777216", () -> (int) (float) 16777217);
        check("positive-truncation", "3", () -> (int) 3.9);
        check("negative-truncation", "-3", () -> (int) -3.9);
        check("floating-nan-to-int", "0", () -> (int) Double.NaN);
        check("floating-large-to-int", "2147483647", () -> (int) 1e30);
        byte a=120, b=10;
        check("byte-promotion", "130", () -> a+b);
        check("constant-narrowing", "127", () -> { byte value=100+27; return value; });
        check("char-promotion", "66", () -> 'A'+1);
        check("boolean-not-numeric", "true", () -> !false);
        check("literal-hex-int", "-1", () -> 0xffffffff);
        check("literal-hex-long", "4294967295", () -> 0xffffffffL);
        int[][] divisions={{7,3,2,1},{-7,3,-2,-1},{7,-3,-2,1},{-7,-3,2,-1},{min,-1,min,0}};
        for (int i=0;i<divisions.length;i++) {
            int[] d=divisions[i];
            check("division-"+i, d[2]+":"+d[3], () -> (d[0]/d[1])+":"+(d[0]%d[1]));
        }
        check("divide-zero", "ArithmeticException", () -> one/zero);
        check("remainder-zero", "ArithmeticException", () -> one%zero);
        check("exact-divide-min", "ArithmeticException", () -> Math.divideExact(min,-1));
        check("precedence-and-order", "7:123", () -> { trace=""; int value=mark(1)+mark(2)*mark(3); return value+":"+trace; });
        check("parenthesized", "9:123", () -> { trace=""; int value=(mark(1)+mark(2))*mark(3); return value+":"+trace; });
        check("short-circuit-and", "false:0", () -> { marks=0; boolean result=false&&touched(); return result+":"+marks; });
        check("short-circuit-or", "true:0", () -> { marks=0; boolean result=true||touched(); return result+":"+marks; });
        check("eager-boolean-and", "false:1", () -> { marks=0; boolean result=false&touched(); return result+":"+marks; });
        check("increment", "5:7:7", () -> { int x=5; int first=x++; int second=++x; return first+":"+second+":"+x; });
        check("compound-narrowing", "-126", () -> { byte value=120; value+=10; return value; });
        check("compound-evaluated-once", "1:15:20", () -> { int[] values={10,20}; int index=0; values[index++]+=5; return index+":"+values[0]+":"+values[1]; });
        check("booking-fragile", "true", () -> { int reserved=max, requested=1; return reserved+requested<=100; });
        check("booking-widened", "false", () -> { int reserved=max, requested=1; return reserved>=0 && requested>=0 && (long)reserved+requested<=100; });
        check("booking-exact", "ArithmeticException", () -> Math.addExact(max,1)<=100);
        check("booking-adjacent-boundary", "true", () -> 99+1<=100);
        check("booking-invalid-negative", "false", () -> { int reserved=99, requested=-1; return reserved>=0 && requested>=0 && (long)reserved+requested<=100; });
        System.out.println("E04 JAVA PASS: "+checks+" checks");
    }
}
