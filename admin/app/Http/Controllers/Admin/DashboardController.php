<?php

namespace App\Http\Controllers\Admin;

use App\Http\Controllers\Controller;
use App\Models\Absensi;
use App\Models\HariLibur;
use App\Models\Karyawan;
use App\Models\PengajuanIzin;
use Carbon\Carbon;
use Illuminate\View\View;

class DashboardController extends Controller
{
    private const TIMEZONE = 'Asia/Jakarta';

    public function index(): View
    {
        $today = Carbon::today(self::TIMEZONE);
        $todayStr = $today->toDateString();
        $startOfMonthStr = $today->copy()->startOfMonth()->toDateString();
        $endOfMonthStr = $today->copy()->endOfMonth()->toDateString();

        // 1. KPI: Karyawan Aktif & Wajah Terdaftar
        $activeEmployeesCount = Karyawan::where('status_aktif', true)->count();
        $registeredFacesCount = Karyawan::where('status_aktif', true)
            ->whereHas('dataWajah')
            ->count();

        // 2. KPI: Kehadiran Hari Ini & Persentase Kehadiran Bulan Berjalan
        $checkedInTodayCount = Absensi::whereDate('tanggal', $todayStr)
            ->whereNotNull('jam_masuk')
            ->count();

        $monthlyStats = Absensi::whereDate('tanggal', '>=', $startOfMonthStr)
            ->whereDate('tanggal', '<=', $endOfMonthStr)
            ->selectRaw("
                COUNT(*) as total_records,
                SUM(CASE WHEN status IN ('hadir', 'terlambat') THEN 1 ELSE 0 END) as present_records
            ")
            ->first();

        $monthlyTotal = (int) ($monthlyStats?->total_records ?? 0);
        $monthlyPresent = (int) ($monthlyStats?->present_records ?? 0);
        $monthlyRateValue = $monthlyTotal > 0
            ? round(($monthlyPresent / $monthlyTotal) * 100, 1)
            : 0.0;
        $monthlyAttendanceRate = $monthlyTotal === 0
            ? '0%'
            : rtrim(rtrim(number_format($monthlyRateValue, 1, '.', ''), '0'), '.') . '%';

        // 3. KPI: Pengajuan Izin Menunggu Persetujuan
        $pendingLeavesCount = PengajuanIzin::where('status', PengajuanIzin::STATUS_MENUNGGU)->count();

        // 4. KPI: Perlu Koreksi Absensi (sebelum hari ini, punya jam_masuk, belum punya jam_pulang)
        $needsCorrectionCount = Absensi::whereDate('tanggal', '<', $todayStr)
            ->whereNotNull('jam_masuk')
            ->whereNull('jam_pulang')
            ->count();

        // 5. Grafik Batang Bertumpuk: Tren Kehadiran 14 Hari Kerja Terakhir
        $holidayStrings = HariLibur::whereDate('tanggal', '>=', $today->copy()->subDays(45)->toDateString())
            ->whereDate('tanggal', '<=', $todayStr)
            ->pluck('tanggal')
            ->map(static fn ($d): string => Carbon::parse($d)->toDateString())
            ->all();
        $holidayLookup = array_flip($holidayStrings);

        /** @var list<Carbon> $workingDays */
        $workingDays = [];
        $cursor = $today->copy();
        while (count($workingDays) < 14 && $cursor->diffInDays($today) <= 45) {
            $cursorStr = $cursor->toDateString();
            if (!$cursor->isWeekend() && !isset($holidayLookup[$cursorStr])) {
                $workingDays[] = $cursor->copy();
            }
            $cursor->subDay();
        }
        $workingDays = array_reverse($workingDays);

        $chartStartStr = $workingDays[0]->toDateString();
        $chartEndStr = $workingDays[count($workingDays) - 1]->toDateString();

        $chartRecords = Absensi::whereDate('tanggal', '>=', $chartStartStr)
            ->whereDate('tanggal', '<=', $chartEndStr)
            ->get(['tanggal', 'status']);

        $dailyBuckets = [];
        foreach ($workingDays as $day) {
            $dailyBuckets[$day->toDateString()] = [
                'date'       => $day->toDateString(),
                'shortLabel' => $day->format('d/m'),
                'fullLabel'  => $day->format('d M Y'),
                'hadir'      => 0,
                'terlambat'  => 0,
                'izin_sakit' => 0,
                'alpa'       => 0,
                'total'      => 0,
            ];
        }

        $totalChartRecords = 0;
        foreach ($chartRecords as $record) {
            $dateKey = $record->tanggal?->toDateString();
            if ($dateKey === null || !isset($dailyBuckets[$dateKey])) {
                continue;
            }

            switch ($record->status) {
                case Absensi::STATUS_HADIR:
                    $dailyBuckets[$dateKey]['hadir']++;
                    break;
                case Absensi::STATUS_TERLAMBAT:
                    $dailyBuckets[$dateKey]['terlambat']++;
                    break;
                case Absensi::STATUS_IZIN:
                case Absensi::STATUS_SAKIT:
                case Absensi::STATUS_CUTI:
                    $dailyBuckets[$dateKey]['izin_sakit']++;
                    break;
                case Absensi::STATUS_ALPA:
                    $dailyBuckets[$dateKey]['alpa']++;
                    break;
            }

            $dailyBuckets[$dateKey]['total']++;
            $totalChartRecords++;
        }

        $maxDailyTotal = 1;
        foreach ($dailyBuckets as $bucket) {
            if ($bucket['total'] > $maxDailyTotal) {
                $maxDailyTotal = $bucket['total'];
            }
        }

        $trendDays = array_values(array_map(static function (array $bucket) use ($maxDailyTotal): array {
            $barHeightPct = $bucket['total'] > 0
                ? round(($bucket['total'] / $maxDailyTotal) * 100, 2)
                : 0.0;

            $total = max(1, $bucket['total']);
            $bucket['barHeightPct'] = $barHeightPct;
            $bucket['hadirPct'] = round(($bucket['hadir'] / $total) * 100, 2);
            $bucket['terlambatPct'] = round(($bucket['terlambat'] / $total) * 100, 2);
            $bucket['izinSakitPct'] = round(($bucket['izin_sakit'] / $total) * 100, 2);
            $bucket['alpaPct'] = round(($bucket['alpa'] / $total) * 100, 2);

            return $bucket;
        }, $dailyBuckets));

        // 6. Aktivitas Absensi Terbaru (maks. 8 baris)
        $recentAttendances = Absensi::with(['karyawan.departemen'])
            ->orderByDesc('tanggal')
            ->orderByRaw('CASE WHEN jam_masuk IS NULL THEN 1 ELSE 0 END ASC')
            ->orderByDesc('jam_masuk')
            ->orderByDesc('id_absensi')
            ->limit(8)
            ->get();

        // 7. Panel Kanan: Perlu Koreksi Cepat (maks. 5 baris tanpa jam_pulang sebelum hari ini)
        $needsCorrectionList = Absensi::with(['karyawan.departemen'])
            ->whereDate('tanggal', '<', $todayStr)
            ->whereNotNull('jam_masuk')
            ->whereNull('jam_pulang')
            ->orderByDesc('tanggal')
            ->orderByDesc('jam_masuk')
            ->orderByDesc('id_absensi')
            ->limit(5)
            ->get();

        // 8. Panel Kanan: Hari Libur Terdekat (maks. 3 entri mulai hari ini ke depan)
        $upcomingHolidays = HariLibur::whereDate('tanggal', '>=', $todayStr)
            ->orderBy('tanggal')
            ->limit(3)
            ->get();

        return view('admin.dashboard', [
            'todayFormatted'        => $today->locale('id')->translatedFormat('l, d F Y'),
            'monthFormatted'        => $today->locale('id')->translatedFormat('F Y'),
            'activeEmployeesCount'  => $activeEmployeesCount,
            'registeredFacesCount'  => $registeredFacesCount,
            'checkedInTodayCount'   => $checkedInTodayCount,
            'monthlyAttendanceRate' => $monthlyAttendanceRate,
            'monthlyPresentCount'   => $monthlyPresent,
            'monthlyTotalCount'     => $monthlyTotal,
            'pendingLeavesCount'    => $pendingLeavesCount,
            'needsCorrectionCount'  => $needsCorrectionCount,
            'hasChartData'          => $totalChartRecords > 0,
            'maxDailyTotal'         => $maxDailyTotal,
            'chartMidScale'         => (int) ceil($maxDailyTotal / 2),
            'trendDays'             => $trendDays,
            'chartPeriodLabel'      => $workingDays[0]->format('d M Y') . ' – ' . $workingDays[count($workingDays) - 1]->format('d M Y'),
            'recentAttendances'     => $recentAttendances,
            'needsCorrectionList'   => $needsCorrectionList,
            'upcomingHolidays'      => $upcomingHolidays,
        ]);
    }
}
