using System.Text.RegularExpressions;

namespace ShopApi.Services;

/// <summary>
/// Sorts size labels in a natural order across all categories:
/// shoes "26" … "45", kids "2", "3-4" … "11-12",
/// babies "NB", "0-3M", "3-6M" … and finally one-size "אחידה".
/// </summary>
public static partial class SizeOrder
{
    public static IOrderedEnumerable<string> Sort(IEnumerable<string> sizes) =>
        sizes.OrderBy(FirstNumber).ThenBy(SecondNumber).ThenBy(s => s);

    // "NB" (newborn) comes before everything; labels without a number go last.
    private static int FirstNumber(string size)
    {
        if (size == "NB") return -1;
        var m = Numbers().Match(size);
        return m.Success ? int.Parse(m.Value) : int.MaxValue;
    }

    // Tie-breaker for ranges with the same start: "6-12M" before "6-18M".
    private static int SecondNumber(string size)
    {
        var all = Numbers().Matches(size);
        return all.Count > 1 ? int.Parse(all[1].Value) : 0;
    }

    [GeneratedRegex(@"\d+")]
    private static partial Regex Numbers();
}
