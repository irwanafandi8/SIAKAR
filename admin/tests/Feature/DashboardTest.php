<?php

namespace Tests\Feature;

use App\Models\Absensi;
use App\Models\DataWajah;
use App\Models\Departemen;
use App\Models\HariLibur;
use App\Models\Jabatan;
use App\Models\Karyawan;
use App\Models\PengajuanIzin;
use App\Models\Pengguna;
use Carbon\Carbon;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class DashboardTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public function test_dashboard_renders_safely_when_database_is_empty(): void
    {
        $admin = Pengguna::create([
            'id_karyawan'   => null,
            'username'      => 'admin_empty',
            'password_hash' => Hash::make('secret123'),
            'role'          => Pengguna::ROLE_ADMIN,
        ]);

        $response = $this->actingAs($admin)->get(route('admin.dashboard'));

        $response->assertStatus(200)
            ->assertSee('Selamat Datang di Panel Admin SIAKAR')
            ->assertViewHas('activeEmployeesCount', 0)
            ->assertViewHas('registeredFacesCount', 0)
            ->assertViewHas('checkedInTodayCount', 0)
            ->assertViewHas('monthlyAttendanceRate', '0%')
            ->assertViewHas('pendingLeavesCount', 0)
            ->assertViewHas('needsCorrectionCount', 0)
            ->assertViewHas('hasChartData', false)
            ->assertSee('0 wajah terdaftar')
            ->assertSee('0%')
            ->assertSee('Belum Ada Data Tren Kehadiran')
            ->assertSee('Belum ada aktivitas absensi terbaru.')
            ->assertSee('Semua catatan absensi lampau sudah memiliki jam pulang lengkap.')
            ->assertSee('Belum ada hari libur mendatang yang terdaftar.');
    }

    public function test_dashboard_displays_accurate_kpis_chart_recent_activity_corrections_and_upcoming_holidays(): void
    {
        Carbon::setTestNow(Carbon::create(2026, 11, 26, 10, 30, 0, 'Asia/Jakarta'));

        $admin = Pengguna::create([
            'id_karyawan'   => null,
            'username'      => 'admin_hr',
            'password_hash' => Hash::make('secret123'),
            'role'          => Pengguna::ROLE_ADMIN,
        ]);

        $deptTI = Departemen::create(['nama_departemen' => 'Teknologi Informasi']);
        $deptOps = Departemen::create(['nama_departemen' => 'Operasional']);
        $jabStaff = Jabatan::create(['nama_jabatan' => 'Staff']);

        $sinta = Karyawan::create([
            'nik'           => 'KRY-801',
            'nama'          => 'Sinta Maharani',
            'jenis_kelamin' => 'P',
            'tanggal_lahir' => '1997-02-10',
            'tanggal_masuk' => '2023-01-10',
            'id_departemen' => $deptTI->id_departemen,
            'id_jabatan'    => $jabStaff->id_jabatan,
            'status_aktif'  => true,
        ]);

        $dimas = Karyawan::create([
            'nik'           => 'KRY-802',
            'nama'          => 'Dimas Prakoso',
            'jenis_kelamin' => 'L',
            'tanggal_lahir' => '1995-06-20',
            'tanggal_masuk' => '2022-05-01',
            'id_departemen' => $deptOps->id_departemen,
            'id_jabatan'    => $jabStaff->id_jabatan,
            'status_aktif'  => true,
        ]);

        $rina = Karyawan::create([
            'nik'           => 'KRY-803',
            'nama'          => 'Rina Oktaviani',
            'jenis_kelamin' => 'P',
            'tanggal_lahir' => '1998-09-14',
            'tanggal_masuk' => '2024-02-01',
            'id_departemen' => $deptTI->id_departemen,
            'id_jabatan'    => $jabStaff->id_jabatan,
            'status_aktif'  => true,
        ]);

        $nonaktif = Karyawan::create([
            'nik'           => 'KRY-804',
            'nama'          => 'Karyawan Nonaktif',
            'jenis_kelamin' => 'L',
            'tanggal_lahir' => '1990-01-01',
            'tanggal_masuk' => '2020-01-01',
            'id_departemen' => $deptOps->id_departemen,
            'id_jabatan'    => $jabStaff->id_jabatan,
            'status_aktif'  => false,
        ]);

        // 2 karyawan aktif dengan wajah aktif; 1 wajah nonaktif; 1 milik karyawan nonaktif
        DataWajah::create([
            'id_karyawan'    => $sinta->id_karyawan,
            'embedding'      => 'enc-1',
            'foto_referensi' => 'faces/801/ref.png',
            'tanggal_daftar' => Carbon::now('Asia/Jakarta'),
            'aktif'          => true,
        ]);
        DataWajah::create([
            'id_karyawan'    => $dimas->id_karyawan,
            'embedding'      => 'enc-2',
            'foto_referensi' => 'faces/802/ref.png',
            'tanggal_daftar' => Carbon::now('Asia/Jakarta'),
            'aktif'          => true,
        ]);
        DataWajah::create([
            'id_karyawan'    => $rina->id_karyawan,
            'embedding'      => 'enc-3',
            'foto_referensi' => 'faces/803/ref.png',
            'tanggal_daftar' => Carbon::now('Asia/Jakarta'),
            'aktif'          => false,
        ]);
        DataWajah::create([
            'id_karyawan'    => $nonaktif->id_karyawan,
            'embedding'      => 'enc-4',
            'foto_referensi' => 'faces/804/ref.png',
            'tanggal_daftar' => Carbon::now('Asia/Jakarta'),
            'aktif'          => true,
        ]);

        // Absensi hari ini (2026-11-26): 2 check-in (Sinta belum pulang hari ini -> TIDAK masuk perlu koreksi)
        Absensi::create([
            'id_karyawan' => $sinta->id_karyawan,
            'tanggal'     => '2026-11-26',
            'jam_masuk'   => '07:55:00',
            'jam_pulang'  => null,
            'skor_wajah'  => 0.9123,
            'status'      => Absensi::STATUS_HADIR,
        ]);
        Absensi::create([
            'id_karyawan' => $dimas->id_karyawan,
            'tanggal'     => '2026-11-26',
            'jam_masuk'   => '08:15:00',
            'jam_pulang'  => '16:05:00',
            'skor_wajah'  => 0.8450,
            'status'      => Absensi::STATUS_TERLAMBAT,
        ]);

        // Absensi kemarin (2026-11-25): Rina lupa checkout (masuk perlu koreksi), Sinta alpa
        $rinaMissingCheckout = Absensi::create([
            'id_karyawan' => $rina->id_karyawan,
            'tanggal'     => '2026-11-25',
            'jam_masuk'   => '08:02:00',
            'jam_pulang'  => null,
            'skor_wajah'  => 0.8800,
            'status'      => Absensi::STATUS_HADIR,
        ]);
        Absensi::create([
            'id_karyawan' => $sinta->id_karyawan,
            'tanggal'     => '2026-11-25',
            'jam_masuk'   => null,
            'jam_pulang'  => null,
            'skor_wajah'  => null,
            'status'      => Absensi::STATUS_ALPA,
        ]);

        // Pengajuan izin: 2 menunggu, 1 disetujui
        PengajuanIzin::create([
            'id_karyawan'       => $sinta->id_karyawan,
            'jenis'             => PengajuanIzin::JENIS_CUTI,
            'tanggal_mulai'     => '2026-12-01',
            'tanggal_selesai'   => '2026-12-02',
            'alasan'            => 'Acara keluarga',
            'status'            => PengajuanIzin::STATUS_MENUNGGU,
            'tanggal_pengajuan' => Carbon::now('Asia/Jakarta'),
        ]);
        PengajuanIzin::create([
            'id_karyawan'       => $dimas->id_karyawan,
            'jenis'             => PengajuanIzin::JENIS_SAKIT,
            'tanggal_mulai'     => '2026-11-27',
            'tanggal_selesai'   => '2026-11-27',
            'alasan'            => 'Kontrol dokter',
            'status'            => PengajuanIzin::STATUS_MENUNGGU,
            'tanggal_pengajuan' => Carbon::now('Asia/Jakarta'),
        ]);
        PengajuanIzin::create([
            'id_karyawan'       => $rina->id_karyawan,
            'jenis'             => PengajuanIzin::JENIS_IZIN,
            'tanggal_mulai'     => '2026-11-20',
            'tanggal_selesai'   => '2026-11-20',
            'alasan'            => 'Urusan dokumen',
            'status'            => PengajuanIzin::STATUS_DISETUJUI,
            'tanggal_pengajuan' => Carbon::now('Asia/Jakarta')->subDays(7),
        ]);

        // Hari libur: 1 lampau + 4 mendatang (hanya 3 terdekat yang tampil)
        HariLibur::create(['tanggal' => '2026-08-17', 'keterangan' => 'Libur Lampau Kemerdekaan']);
        HariLibur::create(['tanggal' => '2026-12-24', 'keterangan' => 'Cuti Bersama Natal']);
        HariLibur::create(['tanggal' => '2026-12-25', 'keterangan' => 'Hari Raya Natal']);
        HariLibur::create(['tanggal' => '2026-12-31', 'keterangan' => 'Libur Akhir Tahun']);
        HariLibur::create(['tanggal' => '2027-01-01', 'keterangan' => 'Tahun Baru 2027']);

        $response = $this->actingAs($admin)->get(route('admin.dashboard'));

        // Total absensi bulan ini = 4 (3 hadir/terlambat, 1 alpa) => 75%
        $response->assertStatus(200)
            ->assertSee('Selamat Datang di Panel Admin SIAKAR')
            ->assertViewHas('activeEmployeesCount', 3)
            ->assertViewHas('registeredFacesCount', 2)
            ->assertViewHas('checkedInTodayCount', 2)
            ->assertViewHas('monthlyAttendanceRate', '75%')
            ->assertViewHas('pendingLeavesCount', 2)
            ->assertViewHas('needsCorrectionCount', 1)
            ->assertViewHas('hasChartData', true)
            ->assertSee('2 wajah terdaftar')
            ->assertSee('75%')
            ->assertSee('Sinta Maharani')
            ->assertSee('Dimas Prakoso')
            ->assertSee('Rina Oktaviani')
            ->assertSee('Teknologi Informasi')
            ->assertSee('0.9123')
            ->assertSee(route('admin.karyawan.index'), false)
            ->assertSee(route('admin.laporan.index'), false)
            ->assertSee(route('admin.absensi.index'), false)
            ->assertSee(route('admin.absensi.edit', $rinaMissingCheckout), false)
            ->assertSee('Cuti Bersama Natal')
            ->assertSee('Hari Raya Natal')
            ->assertSee('Libur Akhir Tahun')
            ->assertDontSee('Libur Lampau Kemerdekaan')
            ->assertDontSee('Tahun Baru 2027');
    }
}
