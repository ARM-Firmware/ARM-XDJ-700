// Offline alternative parser for the existing XDJ LZSS byte format only.
// Decoder ABI: 4096-byte space-filled ring, initial write4078, LSB-first flags,
// literal1byte or match2bytes containing 12-bit ring index / length3..18.
// Match history is populated at every input offset, independently of parsing.
// Dynamic programming minimizes 9bits/literal and 17bits/match, which yields
// payloadBytes + ceil(tokenCount/8) after rounding the total bit cost to bytes.
using System;
using System.IO;
using System.Diagnostics;
using System.Security.Cryptography;

internal static class LzssOptimal
{
    private const int Window = 4096;
    private const int InitialWrite = 4078;
    private static int Hash3(byte[] source, int at)
    {
        return ((source[at] * 257 + source[at + 1]) * 257 + source[at + 2]) & 65535;
    }
    private static int Longest(byte[] source, int at, int[] head, int[] previous,
                               out int bestPosition)
    {
        int maximum = Math.Min(source.Length - at, 18);
        int best = 0;
        bestPosition = 0;
        if (maximum < 3) return 0;
        int candidate = head[Hash3(source, at)];
        while (candidate >= 0 && candidate < at && at - candidate <= Window)
        {
            int length = 0;
            // This also admits valid overlapping matches: equality of the
            // supplied input prefix proves the decoder's repeated copy bytes.
            while (length < maximum && source[candidate + length] == source[at + length]) length++;
            if (length > best)
            {
                best = length;
                bestPosition = candidate;
                if (length == maximum) break;
            }
            int next = previous[candidate & (Window - 1)];
            if (next >= candidate) break;
            candidate = next;
        }
        // Reuse the legacy encoder's conservative proof for an untouched
        // space seed. Other initial-ring matches need no new decoder feature.
        if (at + 18 <= Window)
        {
            int length = 0;
            while (length < maximum && source[at + length] == (byte)' ') length++;
            if (length > best) { best = length; bestPosition = -18; }
        }
        return best;
    }
    private static string Hash(byte[] bytes)
    {
        using (SHA256 algorithm = SHA256.Create())
            return BitConverter.ToString(algorithm.ComputeHash(bytes)).Replace("-", "").ToLowerInvariant();
    }
    private static int Main(string[] arguments)
    {
        if (arguments.Length != 2)
        {
            Console.Error.WriteLine("usage: lzss_optimal INPUT OUTPUT (output must not already exist)");
            return 2;
        }
        try
        {
            if (File.Exists(arguments[1])) throw new IOException("Refusing to overwrite existing output.");
            long inputSize = new FileInfo(arguments[0]).Length;
            if (inputSize < 0 || inputSize > 64L * 1024 * 1024) throw new IOException("Input exceeds64MiB limit.");
            byte[] source = File.ReadAllBytes(arguments[0]);
            if (source.LongLength != inputSize) throw new IOException("Input changed while reading.");
            string inputHash = Hash(source);
            Stopwatch clock = Stopwatch.StartNew();
            int length = source.Length;
            byte[] longest = new byte[length];
            ushort[] positions = new ushort[length];
            byte[] choices = new byte[length];
            int[] head = new int[65536], previous = new int[Window];
            for (int h = 0; h < head.Length; h++) head[h] = -1;
            for (int p = 0; p < previous.Length; p++) previous[p] = -1;
            for (int at = 0; at < length; at++)
            {
                int position;
                longest[at] = (byte)Longest(source, at, head, previous, out position);
                positions[at] = (ushort)((InitialWrite + position) & (Window - 1));
                if (at + 2 < length)
                {
                    int hash = Hash3(source, at);
                    previous[at & (Window - 1)] = head[hash];
                    head[hash] = at;
                }
            }
            Console.WriteLine("Matches prepared in{0:F3}s", clock.Elapsed.TotalSeconds);
            // Every transition reaches at most18bytes ahead. Ring19 retains
            // the complete cost recurrence with no full-size integer array.
            int[] costs = new int[19];
            costs[length % 19] = 0;
            for (int at = length - 1; at >= 0; at--)
            {
                int best = 9 + costs[(at + 1) % 19];
                int count = 1;
                for (int match = 3; match <= longest[at]; match++)
                {
                    int cost = 17 + costs[(at + match) % 19];
                    // Prefer longer matches for deterministic equal costs.
                    if (cost <= best) { best = cost; count = match; }
                }
                choices[at] = (byte)count;
                costs[at % 19] = best;
            }
            int bitCost = costs[0];
            int expectedBytes = (bitCost + 7) / 8;
            byte[] output = new byte[expectedBytes];
            int used = 0, flagPosition = 0, flagBit = 0, literalCount = 0, matchCount = 0;
            for (int at = 0; at < length; )
            {
                if (flagBit == 0) { flagPosition = used++; output[flagPosition] = 0; }
                int count = choices[at];
                if (count >= 3)
                {
                    int position = positions[at];
                    output[used++] = (byte)position;
                    output[used++] = (byte)(((position >> 4) & 0xf0) | (count - 3));
                    matchCount++;
                }
                else
                {
                    output[flagPosition] |= (byte)(1 << flagBit);
                    output[used++] = source[at];
                    literalCount++;
                }
                at += count;
                flagBit = (flagBit + 1) & 7;
            }
            int exactBytes = literalCount + 2 * matchCount + (literalCount + matchCount + 7) / 8;
            if (used != expectedBytes || used != exactBytes || bitCost != literalCount * 9 + matchCount * 17)
                throw new IOException("Cost/parser consistency check failed.");
            if (Hash(source) != inputHash) throw new IOException("Input buffer changed.");
            using (FileStream destination = new FileStream(arguments[1], FileMode.CreateNew, FileAccess.Write, FileShare.None))
                destination.Write(output, 0, used);
            Console.WriteLine("{0} -> {1} bytes; literals={2}; matches={3}; bits={4}; seconds={5:F3}", length, used, literalCount, matchCount, bitCost, clock.Elapsed.TotalSeconds);
            Console.WriteLine("input_sha256={0}", inputHash);
            Console.WriteLine("output_sha256={0}", Hash(output));
            return 0;
        }
        catch (Exception error) { Console.Error.WriteLine(error.Message); return 1; }
    }
}
