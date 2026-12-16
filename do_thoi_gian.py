"""Đo bản cũ và bản đã sửa: python do_thoi_gian.py.

Nhật ký được dựng trước khi tính giờ. Bản đối chứng giữ nguyên thân hàm
count_trips của starter, chỉ dùng để đo và phân tích lỗi.
"""
import platform
import statistics
import timeit

from dem_chuyen import count_trips

SIZES = (10000, 20000, 40000)
REPEAT = 5


def count_trips_legacy(log):
    """Thân hàm gốc trước khi sửa, gồm cả các lỗi cần phân tích."""
    counts = {}
    for code in log:
        if code in list(counts):
            counts[code] = counts[code] + 1
        else:
            counts[code] = counts.get(code, 1) + 1
    return counts


def make_log(n):
    """Mỗi tài xế xuất hiện 5 lần, k = n / 5 với các n trong bài."""
    return ["TX%05d" % (i % (n // 5)) for i in range(n)]


def measure(function, log):
    """Lấy trung vị 5 lượt, mili giây; không tính thời gian dựng log."""
    timer = timeit.Timer(lambda: function(log))
    return statistics.median(timer.repeat(repeat=REPEAT, number=1)) * 1000


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    print(f"timeit: median {REPEAT} lượt, number=1; dựng log ngoài thời gian đo")
    print("n | k | Bản cũ (ms) | Tỉ lệ | Bản sửa (ms) | Tỉ lệ")
    previous = None
    for n in SIZES:
        log = make_log(n)
        before = measure(count_trips_legacy, log)
        after = measure(count_trips, log)
        before_ratio = f"{before / previous[0]:.2f}x" if previous else "-"
        after_ratio = f"{after / previous[1]:.2f}x" if previous else "-"
        print(f"{n} | {n // 5} | {before:.4f} | {before_ratio} | {after:.4f} | {after_ratio}")
        previous = before, after

    big_log = make_log(200000)
    counts = count_trips(big_log)
    assert len(counts) == 40000
    assert all(count == 5 for count in counts.values())
    elapsed_ms = measure(count_trips, big_log)
    print(f"200000 dòng, 40000 tài xế: {elapsed_ms:.4f} ms ({elapsed_ms / 1000:.6f} s)")


if __name__ == "__main__":
    main()
