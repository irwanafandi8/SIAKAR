<?php

namespace Tests\Feature;

use Tests\TestCase;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Database\Seeders\DatabaseSeeder;
use Database\Seeders\DemoDataSeeder;
use App\Models\Departemen;
use App\Models\Jabatan;
use App\Models\Karyawan;
use App\Models\Pengguna;
use App\Models\Shift;
use App\Models\LokasiKantor;
use App\Models\JadwalKaryawan;
use App\Models\HariLibur;
use App\Models\Absensi;
use App\Models\PengajuanIzin;
use Carbon\Carbon;

class DemoDataSeederTest extends TestCase
{
    use RefreshDatabase;

    public function test_demo_data_seeder_runs_cleanly_after_database_seeder(): void
    {
        $this->seed(DatabaseSeeder::class);
        $this->seed(DemoDataSeeder::class);

        // 1. Departemen, Jabatan, Shift, Lokasi
        $this->assertGreaterThanOrEqual(4, Departemen::count());
        $this->assertGreaterThanOrEqual(6, Jabatan::count());
        $this->assertGreaterThanOrEqual(3, Shift::count());
        $this->assertGreaterThanOrEqual(3, LokasiKantor::count());

        // Lokasi cabang jauh untuk demo penolakan geofence
        $farOffice = LokasiKantor::where('nama_lokasi', 'like', '%Surabaya%')->first();
        $this->assertNotNull($farOffice);
        $this->assertEquals(100, $farOffice->radius_meter);

        // 2. Hari Libur Nasional 2026
        $this->assertGreaterThanOrEqual(17, HariLibur::count());

        // 3. Karyawan & Akun Pengguna
        $this->assertGreaterThanOrEqual(16, Karyawan::count());
        $this->assertGreaterThanOrEqual(16, Pengguna::count());

        // Verifikasi akun fiktif dapat login dengan password123
        $dewi = Pengguna::where('username', 'dewi.lestari')->first();
        $this->assertNotNull($dewi);
        $this->assertTrue(Hash::check('password123', $dewi->password_hash));

        // 4. Pengajuan Izin: 3 Pending leaves yang dapat disetujui atasan
        $atasan = Karyawan::where('nik', 'ATS-001')->first();
        $this->assertNotNull($atasan);

        $pendingApprovals = PengajuanIzin::where('status', PengajuanIzin::STATUS_MENUNGGU)
            ->whereHas('karyawan', fn ($q) => $q->where('id_atasan', $atasan->id_karyawan))
            ->get();
        $this->assertCount(3, $pendingApprovals);

        // Verifikasi izin lampau disetujui dan ditolak
        $approvedLeaves = PengajuanIzin::where('status', PengajuanIzin::STATUS_DISETUJUI)->count();
        $this->assertGreaterThanOrEqual(3, $approvedLeaves);
        $rejectedLeaves = PengajuanIzin::where('status', PengajuanIzin::STATUS_DITOLAK)->count();
        $this->assertGreaterThanOrEqual(2, $rejectedLeaves);

        // 5. Absensi Historis & Rekaman Lupa Checkout (jam_pulang null)
        $missingCheckouts = Absensi::whereNotNull('jam_masuk')
            ->whereNull('jam_pulang')
            ->get();
        $this->assertGreaterThanOrEqual(3, $missingCheckouts->count());

        // Seluruh skor wajah hadir/terlambat di atas threshold 0.2167
        $presentRecords = Absensi::whereIn('status', [Absensi::STATUS_HADIR, Absensi::STATUS_TERLAMBAT])
            ->whereNotNull('skor_wajah')
            ->get();
        $this->assertNotEmpty($presentRecords);
        foreach ($presentRecords as $record) {
            $this->assertGreaterThanOrEqual(0.2167, (float) $record->skor_wajah);
        }

        // 6. Kondisi Bersih Akun Demo Utama
        $karKaryawan1 = Karyawan::where('nik', 'KRY-001')->first();
        $this->assertNotNull($karKaryawan1);

        // karyawan1 memiliki riwayat absensi lampau
        $pastAttendanceCount = Absensi::where('id_karyawan', $karKaryawan1->id_karyawan)->count();
        $this->assertGreaterThanOrEqual(5, $pastAttendanceCount);

        // karyawan1 dan karyawan2 TIDAK memiliki absensi today()
        $todayAttendanceKaryawan1 = Absensi::where('id_karyawan', $karKaryawan1->id_karyawan)
            ->whereDate('tanggal', Carbon::today())
            ->count();
        $this->assertSame(0, $todayAttendanceKaryawan1);

        $karKaryawan2 = Karyawan::where('nik', 'KRY-002')->first();
        $this->assertNotNull($karKaryawan2);
        $todayAttendanceKaryawan2 = Absensi::where('id_karyawan', $karKaryawan2->id_karyawan)
            ->whereDate('tanggal', Carbon::today())
            ->count();
        $this->assertSame(0, $todayAttendanceKaryawan2);

        // Jadwal hari ini ada untuk seluruh akun demo
        $todayStr = Carbon::today()->toDateString();
        $this->assertTrue(JadwalKaryawan::where('id_karyawan', $karKaryawan1->id_karyawan)->whereDate('tanggal', $todayStr)->exists());
        $this->assertTrue(JadwalKaryawan::where('id_karyawan', $karKaryawan2->id_karyawan)->whereDate('tanggal', $todayStr)->exists());
        $this->assertTrue(JadwalKaryawan::where('id_karyawan', $atasan->id_karyawan)->whereDate('tanggal', $todayStr)->exists());
    }

    public function test_demo_data_seeder_is_idempotent(): void
    {
        $this->seed(DemoDataSeeder::class);
        $firstEmployeeCount = Karyawan::count();
        $firstAbsensiCount  = Absensi::count();

        // Jalankan seeder sekali lagi untuk membuktikan idempoten tanpa duplikasi
        $this->seed(DemoDataSeeder::class);
        $this->assertSame($firstEmployeeCount, Karyawan::count());
        $this->assertSame($firstAbsensiCount, Absensi::count());
    }
}
