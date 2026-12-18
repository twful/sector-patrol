using System;
using System.Runtime.InteropServices;

public static class NativeDemo {
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true, ExactSpelling = true)]
    private static extern IntPtr LoadLibraryW(string fileName);
    [DllImport("native.dll", CallingConvention = CallingConvention.Cdecl)]
    private static extern void rnd_seed(uint seed);
    [DllImport("native.dll", CallingConvention = CallingConvention.Cdecl)]
    private static extern uint rnd();
    [DllImport("native.dll", CallingConvention = CallingConvention.Cdecl)]
    private static extern double sum([In] double[] values, UIntPtr count);
    [DllImport("native.dll", CallingConvention = CallingConvention.Cdecl)]
    private static extern float rsqrt(float x);
    [DllImport("native.dll", CallingConvention = CallingConvention.Cdecl)]
    private static extern int smooth([In] double[] values, [Out] double[] output,
                                     UIntPtr count, double alpha);

    public static void Run(string dllPath) {
        if (LoadLibraryW(dllPath) == IntPtr.Zero)
            throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
        rnd_seed(1);
        uint r = rnd();
        double[] input = { 1, 2, 3, 4 };
        double s = sum(input, new UIntPtr((uint)input.Length));
        float q = rsqrt(4);
        double[] samples = { 10, 20, 30, 40 };
        double[] output = new double[samples.Length];
        int status = smooth(samples, output, new UIntPtr((uint)samples.Length), 0.5);
        Console.WriteLine("rnd = " + r);
        Console.WriteLine("sum = " + s);
        Console.WriteLine("rsqrt(4) = " + q);
        Console.WriteLine("smooth = " + string.Join(", ", output));
        if (r != 270369 || s != 10 || Math.Abs(q - 0.5) >= 0.002 ||
            status != 0 || output[3] != 31.25)
            throw new Exception("Native binding test failed");
        Console.WriteLine("Task 12 / C#: PASS");
    }
}
