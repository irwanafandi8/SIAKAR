<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;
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

class DemoDataSeeder extends Seeder
{
    public function run(): void
    {
        // 0. Pastikan DatabaseSeeder dasar sudah dijalankan jika akun bawaan belum ada
        if (Karyawan::where('nik', 'ADM-001')->doesntExist()) {
            $this->call(DatabaseSeeder::class);
        }

        // Helper fungsi idempoten berbasis whereDate untuk kompatibilitas penuh SQLite & MySQL
        $recordHoliday = static function (string $tanggal, string $keterangan): void {
            $exists = HariLibur::whereDate('tanggal', $tanggal)->exists();
            if (!$exists) {
                HariLibur::create([
                    'tanggal'    => $tanggal,
                    'keterangan' => $keterangan,
                ]);
            }
        };

        $recordSchedule = static function (int $idKaryawan, int $idShift, string $dateStr): void {
            $exists = JadwalKaryawan::where('id_karyawan', $idKaryawan)
                ->whereDate('tanggal', $dateStr)
                ->exists();
            if (!$exists) {
                JadwalKaryawan::create([
                    'id_karyawan' => $idKaryawan,
                    'id_shift'    => $idShift,
                    'tanggal'     => $dateStr,
                ]);
            }
        };

        $recordAttendance = static function (array $attributes): void {
            $exists = Absensi::where('id_karyawan', $attributes['id_karyawan'])
                ->whereDate('tanggal', $attributes['tanggal'])
                ->exists();
            if (!$exists) {
                Absensi::create($attributes);
            }
        };

        $recordLeave = static function (array $attributes): void {
            $exists = PengajuanIzin::where('id_karyawan', $attributes['id_karyawan'])
                ->whereDate('tanggal_mulai', $attributes['tanggal_mulai'])
                ->whereDate('tanggal_selesai', $attributes['tanggal_selesai'])
                ->exists();
            if (!$exists) {
                PengajuanIzin::create($attributes);
            }
        };

        // 1. Data Master: Departemen (Minimal 4, dibuat 5 realistis)
        $deptTI  = Departemen::firstOrCreate(['nama_departemen' => 'Teknologi Informasi']);
        $deptSDM = Departemen::firstOrCreate(['nama_departemen' => 'Sumber Daya Manusia']);
        $deptOps = Departemen::firstOrCreate(['nama_departemen' => 'Operasional']);
        $deptKeu = Departemen::firstOrCreate(['nama_departemen' => 'Keuangan & Akuntansi']);
        $deptMkt = Departemen::firstOrCreate(['nama_departemen' => 'Pemasaran & Penjualan']);

        // 2. Data Master: Jabatan (Total 6 realistis)
        $jabDirektur    = Jabatan::firstOrCreate(['nama_jabatan' => 'Direktur Utama']);
        $jabManager     = Jabatan::firstOrCreate(['nama_jabatan' => 'Manager']);
        $jabSupervisor  = Jabatan::firstOrCreate(['nama_jabatan' => 'Supervisor']);
        $jabStaffSenior = Jabatan::firstOrCreate(['nama_jabatan' => 'Staff Senior']);
        $jabStaffJunior = Jabatan::firstOrCreate(['nama_jabatan' => 'Staff Junior']);
        $jabSpesialis   = Jabatan::firstOrCreate(['nama_jabatan' => 'Spesialis Teknis']);

        // 3. Data Master: Shift (Minimal 3, dibuat 4 realistis)
        $shiftReguler = Shift::firstOrCreate(
            ['nama_shift' => 'Reguler'],
            [
                'jam_masuk'       => '08:00:00',
                'jam_pulang'      => '16:00:00',
                'toleransi_menit' => 10,
            ]
        );
        $shiftPagi = Shift::firstOrCreate(
            ['nama_shift' => 'Shift Pagi'],
            [
                'jam_masuk'       => '07:00:00',
                'jam_pulang'      => '15:00:00',
                'toleransi_menit' => 15,
            ]
        );
        $shiftSiang = Shift::firstOrCreate(
            ['nama_shift' => 'Shift Siang'],
            [
                'jam_masuk'       => '13:00:00',
                'jam_pulang'      => '21:00:00',
                'toleransi_menit' => 15,
            ]
        );
        $shiftManajemen = Shift::firstOrCreate(
            ['nama_shift' => 'Shift Manajemen'],
            [
                'jam_masuk'       => '08:30:00',
                'jam_pulang'      => '17:30:00',
                'toleransi_menit' => 10,
            ]
        );

        // 4. Data Master: Lokasi Kantor (Pertahankan kantor utama + 1 kantor cabang jauh untuk demo penolakan geofence)
        $lokasiPusat = LokasiKantor::firstOrCreate(
            ['nama_lokasi' => 'Kantor Pusat'],
            [
                'latitude'     => -6.32770000,
                'longitude'    => 108.32000000,
                'radius_meter' => 100,
            ]
        );
        $lokasiCabang = LokasiKantor::firstOrCreate(
            ['nama_lokasi' => 'Kantor Cabang'],
            [
                'latitude'     => -6.33000000,
                'longitude'    => 108.32500000,
                'radius_meter' => 150,
            ]
        );
        $lokasiSurabaya = LokasiKantor::firstOrCreate(
            ['nama_lokasi' => 'Kantor Regional Surabaya (Jauh)'],
            [
                'latitude'     => -7.25750000,
                'longitude'    => 112.75210000,
                'radius_meter' => 100,
            ]
        );

        // 5. Data Master: Hari Libur Nasional Indonesia Tahun 2026 Lengkap
        $holidays2026 = [
            ['tanggal' => '2026-01-01', 'keterangan' => 'Tahun Baru Masehi'],
            ['tanggal' => '2026-01-16', 'keterangan' => 'Isra Mikraj Nabi Muhammad SAW'],
            ['tanggal' => '2026-02-17', 'keterangan' => 'Tahun Baru Imlek 2577 Kongzili'],
            ['tanggal' => '2026-03-19', 'keterangan' => 'Hari Suci Nyepi (Tahun Baru Saka 1948)'],
            ['tanggal' => '2026-03-20', 'keterangan' => 'Hari Raya Idul Fitri 1447 Hijriah'],
            ['tanggal' => '2026-03-21', 'keterangan' => 'Hari Raya Idul Fitri 1447 Hijriah (Hari Kedua)'],
            ['tanggal' => '2026-04-03', 'keterangan' => 'Wafat Yesus Kristus'],
            ['tanggal' => '2026-04-05', 'keterangan' => 'Kebangkitan Yesus Kristus (Paskah)'],
            ['tanggal' => '2026-05-01', 'keterangan' => 'Hari Buruh Internasional'],
            ['tanggal' => '2026-05-14', 'keterangan' => 'Kenaikan Yesus Kristus'],
            ['tanggal' => '2026-05-27', 'keterangan' => 'Hari Raya Idul Adha 1447 Hijriah'],
            ['tanggal' => '2026-05-31', 'keterangan' => 'Hari Raya Waisak 2570 BE'],
            ['tanggal' => '2026-06-01', 'keterangan' => 'Hari Lahir Pancasila'],
            ['tanggal' => '2026-06-17', 'keterangan' => 'Tahun Baru Islam 1448 Hijriah'],
            ['tanggal' => '2026-08-17', 'keterangan' => 'Hari Kemerdekaan Republik Indonesia'],
            ['tanggal' => '2026-08-25', 'keterangan' => 'Maulid Nabi Muhammad SAW'],
            ['tanggal' => '2026-12-25', 'keterangan' => 'Hari Raya Natal'],
        ];

        foreach ($holidays2026 as $h) {
            $recordHoliday($h['tanggal'], $h['keterangan']);
        }

        // 6. Ambil Akun Utama Bawaan DatabaseSeeder
        $karAdmin     = Karyawan::where('nik', 'ADM-001')->first();
        $karAtasan    = Karyawan::where('nik', 'ATS-001')->first();
        $karKaryawan1 = Karyawan::where('nik', 'KRY-001')->first();
        $karKaryawan2 = Karyawan::where('nik', 'KRY-002')->first();

        // 7. 12 Karyawan Fiktif Realistis Baru Lengkap dengan Akun Login
        $fictionalDefinitions = [
            [
                'nik'           => 'KRY-003',
                'nama'          => 'Dewi Lestari',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1996-04-12',
                'email'         => 'dewi.lestari@siakar.local',
                'no_hp'         => '081234567803',
                'alamat'        => 'Jl. Anggrek No. 12, Indramayu',
                'tanggal_masuk' => '2022-08-01',
                'id_departemen' => $deptTI->id_departemen,
                'id_jabatan'    => $jabStaffSenior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'dewi.lestari',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-004',
                'nama'          => 'Bambang Pamungkas',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1994-09-18',
                'email'         => 'bambang.pamungkas@siakar.local',
                'no_hp'         => '081234567804',
                'alamat'        => 'Jl. Mawar No. 4, Indramayu',
                'tanggal_masuk' => '2023-01-15',
                'id_departemen' => $deptTI->id_departemen,
                'id_jabatan'    => $jabStaffJunior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'bambang.pamungkas',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-005',
                'nama'          => 'Eka Nurhayati',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1997-01-25',
                'email'         => 'eka.nurhayati@siakar.local',
                'no_hp'         => '081234567805',
                'alamat'        => 'Jl. Kenanga No. 8, Indramayu',
                'tanggal_masuk' => '2023-04-01',
                'id_departemen' => $deptTI->id_departemen,
                'id_jabatan'    => $jabSpesialis->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'eka.nurhayati',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-006',
                'nama'          => 'Fajar Nugraha',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1993-07-30',
                'email'         => 'fajar.nugraha@siakar.local',
                'no_hp'         => '081234567806',
                'alamat'        => 'Jl. Cempaka No. 17, Indramayu',
                'tanggal_masuk' => '2021-11-01',
                'id_departemen' => $deptOps->id_departemen,
                'id_jabatan'    => $jabSupervisor->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'fajar.nugraha',
                'shift'         => $shiftPagi,
            ],
            [
                'nik'           => 'KRY-007',
                'nama'          => 'Gita Savitri',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1998-12-05',
                'email'         => 'gita.savitri@siakar.local',
                'no_hp'         => '081234567807',
                'alamat'        => 'Jl. Melati No. 23, Indramayu',
                'tanggal_masuk' => '2022-09-01',
                'id_departemen' => $deptOps->id_departemen,
                'id_jabatan'    => $jabStaffSenior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'gita.savitri',
                'shift'         => $shiftPagi,
            ],
            [
                'nik'           => 'KRY-008',
                'nama'          => 'Hendra Gunawan',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1995-03-14',
                'email'         => 'hendra.gunawan@siakar.local',
                'no_hp'         => '081234567808',
                'alamat'        => 'Jl. Dahlia No. 5, Indramayu',
                'tanggal_masuk' => '2023-03-01',
                'id_departemen' => $deptOps->id_departemen,
                'id_jabatan'    => $jabStaffJunior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'hendra.gunawan',
                'shift'         => $shiftSiang,
            ],
            [
                'nik'           => 'KRY-009',
                'nama'          => 'Indah Kusuma',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1996-08-22',
                'email'         => 'indah.kusuma@siakar.local',
                'no_hp'         => '081234567809',
                'alamat'        => 'Jl. Flamboyan No. 31, Indramayu',
                'tanggal_masuk' => '2022-02-15',
                'id_departemen' => $deptKeu->id_departemen,
                'id_jabatan'    => $jabSupervisor->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'indah.kusuma',
                'shift'         => $shiftManajemen,
            ],
            [
                'nik'           => 'KRY-010',
                'nama'          => 'Joko Prabowo',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1992-10-10',
                'email'         => 'joko.prabowo@siakar.local',
                'no_hp'         => '081234567810',
                'alamat'        => 'Jl. Teratai No. 9, Indramayu',
                'tanggal_masuk' => '2021-06-01',
                'id_departemen' => $deptKeu->id_departemen,
                'id_jabatan'    => $jabStaffSenior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'joko.prabowo',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-011',
                'nama'          => 'Kartika Sari',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1999-05-19',
                'email'         => 'kartika.sari@siakar.local',
                'no_hp'         => '081234567811',
                'alamat'        => 'Jl. Bougenville No. 14, Indramayu',
                'tanggal_masuk' => '2023-08-01',
                'id_departemen' => $deptKeu->id_departemen,
                'id_jabatan'    => $jabStaffJunior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'kartika.sari',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-012',
                'nama'          => 'Lukman Hakim',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1994-11-03',
                'email'         => 'lukman.hakim@siakar.local',
                'no_hp'         => '081234567812',
                'alamat'        => 'Jl. Kamboja No. 19, Indramayu',
                'tanggal_masuk' => '2022-05-10',
                'id_departemen' => $deptMkt->id_departemen,
                'id_jabatan'    => $jabSupervisor->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'lukman.hakim',
                'shift'         => $shiftManajemen,
            ],
            [
                'nik'           => 'KRY-013',
                'nama'          => 'Maya Anggraini',
                'jenis_kelamin' => 'P',
                'tanggal_lahir' => '1997-06-15',
                'email'         => 'maya.anggraini@siakar.local',
                'no_hp'         => '081234567813',
                'alamat'        => 'Jl. Sakura No. 7, Indramayu',
                'tanggal_masuk' => '2023-05-01',
                'id_departemen' => $deptMkt->id_departemen,
                'id_jabatan'    => $jabStaffSenior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'maya.anggraini',
                'shift'         => $shiftReguler,
            ],
            [
                'nik'           => 'KRY-014',
                'nama'          => 'Nugroho Adiputra',
                'jenis_kelamin' => 'L',
                'tanggal_lahir' => '1995-02-28',
                'email'         => 'nugroho.adiputra@siakar.local',
                'no_hp'         => '081234567814',
                'alamat'        => 'Jl. Tulip No. 2, Indramayu',
                'tanggal_masuk' => '2023-09-01',
                'id_departemen' => $deptMkt->id_departemen,
                'id_jabatan'    => $jabStaffJunior->id_jabatan,
                'id_atasan'     => $karAtasan?->id_karyawan,
                'username'      => 'nugroho.adiputra',
                'shift'         => $shiftReguler,
            ],
        ];

        /** @var array<int, array{karyawan: Karyawan, shift: Shift, username: string}> $createdEmployees */
        $createdEmployees = [];

        foreach ($fictionalDefinitions as $def) {
            $kar = Karyawan::firstOrCreate(
                ['nik' => $def['nik']],
                [
                    'nama'          => $def['nama'],
                    'jenis_kelamin' => $def['jenis_kelamin'],
                    'tanggal_lahir' => $def['tanggal_lahir'],
                    'email'         => $def['email'],
                    'no_hp'         => $def['no_hp'],
                    'alamat'        => $def['alamat'],
                    'tanggal_masuk' => $def['tanggal_masuk'],
                    'id_departemen' => $def['id_departemen'],
                    'id_jabatan'    => $def['id_jabatan'],
                    'id_atasan'     => $def['id_atasan'],
                    'status_aktif'  => true,
                ]
            );

            Pengguna::firstOrCreate(
                ['username' => $def['username']],
                [
                    'id_karyawan'   => $kar->id_karyawan,
                    'password_hash' => Hash::make('password123'),
                    'role'          => Pengguna::ROLE_KARYAWAN,
                    'device_id'     => null,
                ]
            );

            $createdEmployees[] = [
                'karyawan' => $kar,
                'shift'    => $def['shift'],
                'username' => $def['username'],
            ];
        }

        // 8. Hitung Rentang 21 Hari Kerja Terakhir Sebelum Hari Ini (Senin-Jumat, Bukan Libur Nasional)
        $holidayDateStrings = HariLibur::pluck('tanggal')
            ->map(static fn ($d) => Carbon::parse($d)->toDateString())
            ->all();

        /** @var list<Carbon> $workingDates */
        $workingDates = [];
        $cursor = Carbon::today()->subDay();

        while (count($workingDates) < 21 && $cursor->diffInDays(Carbon::today()) <= 60) {
            $dateStr = $cursor->toDateString();
            if (!$cursor->isWeekend() && !in_array($dateStr, $holidayDateStrings, true)) {
                $workingDates[] = $cursor->copy();
            }
            $cursor->subDay();
        }

        // Urutkan kronologis dari paling lampau ke paling baru
        usort($workingDates, static fn (Carbon $a, Carbon $b): int => $a->timestamp <=> $b->timestamp);

        // 9. Isi Jadwal Karyawan untuk Rentang Kerja Lampau dan Mendatang (today() s/d +14 hari)
        $allKaryawanWithShift = [];
        if ($karAdmin) {
            $allKaryawanWithShift[] = ['karyawan' => $karAdmin, 'shift' => $shiftReguler];
        }
        if ($karAtasan) {
            $allKaryawanWithShift[] = ['karyawan' => $karAtasan, 'shift' => $shiftReguler];
        }
        if ($karKaryawan1) {
            $allKaryawanWithShift[] = ['karyawan' => $karKaryawan1, 'shift' => $shiftReguler];
        }
        if ($karKaryawan2) {
            $allKaryawanWithShift[] = ['karyawan' => $karKaryawan2, 'shift' => $shiftReguler];
        }
        foreach ($createdEmployees as $item) {
            $allKaryawanWithShift[] = $item;
        }

        $earliestWorkingDate = $workingDates[0] ?? Carbon::today()->subDays(30);
        $scheduleEndDate     = Carbon::today()->addDays(14);

        for ($d = $earliestWorkingDate->copy(); $d->lte($scheduleEndDate); $d->addDay()) {
            if ($d->dayOfWeek === Carbon::SUNDAY) {
                continue;
            }
            $dStr = $d->toDateString();
            foreach ($allKaryawanWithShift as $item) {
                $recordSchedule($item['karyawan']->id_karyawan, $item['shift']->id_shift, $dStr);
            }
        }

        // 10. Buat Data Historis Absensi untuk 12 Karyawan Baru pada 21 Hari Kerja
        $baseLat = -6.32770000;
        $baseLng = 108.32000000;

        foreach ($createdEmployees as $empIdx => $item) {
            $emp = $item['karyawan'];
            $sh  = $item['shift'];

            foreach ($workingDates as $dayIdx => $wDate) {
                $wDateStr = $wDate->toDateString();

                // Pola variasi terstruktur dan deterministik
                $patternMod = ($empIdx * 7 + $dayIdx) % 20;

                // Koordinat dengan jitter realistis sekitar 10–35 meter
                $jitterLatIn  = $baseLat + ((($empIdx * 3 + $dayIdx) % 7 - 3) * 0.00007);
                $jitterLngIn  = $baseLng + ((($empIdx * 5 + $dayIdx) % 7 - 3) * 0.00007);
                $jitterLatOut = $baseLat + ((($empIdx * 2 + $dayIdx) % 7 - 3) * 0.00007);
                $jitterLngOut = $baseLng + ((($empIdx * 4 + $dayIdx) % 7 - 3) * 0.00007);

                // Skor kemiripan wajah di atas threshold (0.2167)
                $faceScore = round(0.78 + (($empIdx + $dayIdx) % 15) * 0.011, 4);

                // Kasus Khusus: 3 Rekaman Lupa Checkout (Jam masuk ada, jam pulang kosong)
                if ($empIdx === 1 && $dayIdx === 20) {
                    // Bambang Pamungkas pada hari kerja terakhir
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => $lokasiPusat->id_lokasi,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => '08:02:15',
                        'jam_pulang'  => null,
                        'lat_masuk'   => $jitterLatIn,
                        'long_masuk'  => $jitterLngIn,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => 'attendance/demo_in.jpg',
                        'foto_pulang' => null,
                        'skor_wajah'  => $faceScore,
                        'status'      => Absensi::STATUS_HADIR,
                        'keterangan'  => 'Lupa melakukan presensi pulang',
                    ]);
                    continue;
                }

                if ($empIdx === 3 && $dayIdx === 19) {
                    // Fajar Nugraha pada 2 hari kerja lalu
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => $lokasiPusat->id_lokasi,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => '07:58:30',
                        'jam_pulang'  => null,
                        'lat_masuk'   => $jitterLatIn,
                        'long_masuk'  => $jitterLngIn,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => 'attendance/demo_in.jpg',
                        'foto_pulang' => null,
                        'skor_wajah'  => $faceScore,
                        'status'      => Absensi::STATUS_HADIR,
                        'keterangan'  => 'Belum checkout (tugas luar kantor mendadak)',
                    ]);
                    continue;
                }

                if ($empIdx === 5 && $dayIdx === 18) {
                    // Hendra Gunawan pada 3 hari kerja lalu
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => $lokasiPusat->id_lokasi,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => '13:04:10',
                        'jam_pulang'  => null,
                        'lat_masuk'   => $jitterLatIn,
                        'long_masuk'  => $jitterLngIn,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => 'attendance/demo_in.jpg',
                        'foto_pulang' => null,
                        'skor_wajah'  => $faceScore,
                        'status'      => Absensi::STATUS_HADIR,
                        'keterangan'  => 'Lupa melakukan checkout saat pergantian shift',
                    ]);
                    continue;
                }

                // Terlambat (patternMod == 15)
                if ($patternMod === 15) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => $lokasiPusat->id_lokasi,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => '08:24:12',
                        'jam_pulang'  => '16:32:40',
                        'lat_masuk'   => $jitterLatIn,
                        'long_masuk'  => $jitterLngIn,
                        'lat_pulang'  => $jitterLatOut,
                        'long_pulang' => $jitterLngOut,
                        'foto_masuk'  => 'attendance/demo_in.jpg',
                        'foto_pulang' => 'attendance/demo_out.jpg',
                        'skor_wajah'  => $faceScore,
                        'status'      => Absensi::STATUS_TERLAMBAT,
                        'keterangan'  => 'Terlambat akibat kendala kemacetan',
                    ]);
                    continue;
                }

                // Izin / Sakit yang disetujui (dihubungkan dengan pengajuan izin lampau)
                if ($empIdx === 0 && $dayIdx === 5) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => null,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => null,
                        'jam_pulang'  => null,
                        'lat_masuk'   => null,
                        'long_masuk'  => null,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => null,
                        'foto_pulang' => null,
                        'skor_wajah'  => null,
                        'status'      => Absensi::STATUS_SAKIT,
                        'keterangan'  => 'Sakit flu & demam (Disetujui Atasan)',
                    ]);
                    continue;
                }

                if ($empIdx === 1 && $dayIdx === 9) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => null,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => null,
                        'jam_pulang'  => null,
                        'lat_masuk'   => null,
                        'long_masuk'  => null,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => null,
                        'foto_pulang' => null,
                        'skor_wajah'  => null,
                        'status'      => Absensi::STATUS_IZIN,
                        'keterangan'  => 'Izin urusan dokumen kependudukan (Disetujui Atasan)',
                    ]);
                    continue;
                }

                if ($empIdx === 6 && $dayIdx === 13) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => null,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => null,
                        'jam_pulang'  => null,
                        'lat_masuk'   => null,
                        'long_masuk'  => null,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => null,
                        'foto_pulang' => null,
                        'skor_wajah'  => null,
                        'status'      => Absensi::STATUS_CUTI,
                        'keterangan'  => 'Cuti tahunan keperluan keluarga (Disetujui Atasan)',
                    ]);
                    continue;
                }

                if ($empIdx === 10 && $dayIdx === 15) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => null,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => null,
                        'jam_pulang'  => null,
                        'lat_masuk'   => null,
                        'long_masuk'  => null,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => null,
                        'foto_pulang' => null,
                        'skor_wajah'  => null,
                        'status'      => Absensi::STATUS_IZIN,
                        'keterangan'  => 'Izin menghadiri wisuda keluarga (Disetujui Atasan)',
                    ]);
                    continue;
                }

                // Alpa tanpa keterangan (patternMod == 19)
                if ($patternMod === 19) {
                    $recordAttendance([
                        'id_karyawan' => $emp->id_karyawan,
                        'id_shift'    => $sh->id_shift,
                        'id_lokasi'   => null,
                        'tanggal'     => $wDateStr,
                        'jam_masuk'   => null,
                        'jam_pulang'  => null,
                        'lat_masuk'   => null,
                        'long_masuk'  => null,
                        'lat_pulang'  => null,
                        'long_pulang' => null,
                        'foto_masuk'  => null,
                        'foto_pulang' => null,
                        'skor_wajah'  => null,
                        'status'      => Absensi::STATUS_ALPA,
                        'keterangan'  => 'Tidak hadir tanpa keterangan',
                    ]);
                    continue;
                }

                // Mayoritas: Hadir Tepat Waktu
                $recordAttendance([
                    'id_karyawan' => $emp->id_karyawan,
                    'id_shift'    => $sh->id_shift,
                    'id_lokasi'   => $lokasiPusat->id_lokasi,
                    'tanggal'     => $wDateStr,
                    'jam_masuk'   => '07:51:30',
                    'jam_pulang'  => '16:05:45',
                    'lat_masuk'   => $jitterLatIn,
                    'long_masuk'  => $jitterLngIn,
                    'lat_pulang'  => $jitterLatOut,
                    'long_pulang' => $jitterLngOut,
                    'foto_masuk'  => 'attendance/demo_in.jpg',
                    'foto_pulang' => 'attendance/demo_out.jpg',
                    'skor_wajah'  => $faceScore,
                    'status'      => Absensi::STATUS_HADIR,
                    'keterangan'  => 'Presensi tepat waktu',
                ]);
            }
        }

        // 11. Pengajuan Izin Masa Lalu (Disetujui & Ditolak)
        if ($karAtasan) {
            // Disetujui
            if (isset($createdEmployees[0]['karyawan'], $workingDates[5])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[0]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_SAKIT,
                    'tanggal_mulai'     => $workingDates[5]->toDateString(),
                    'tanggal_selesai'   => $workingDates[5]->toDateString(),
                    'alasan'            => 'Demam dan flu berat (surat dokter terlampir)',
                    'lampiran'          => 'attachments/surat_dokter_dewi.pdf',
                    'status'            => PengajuanIzin::STATUS_DISETUJUI,
                    'tanggal_pengajuan' => $workingDates[5]->copy()->subDay()->setTime(19, 0),
                ]);
            }

            if (isset($createdEmployees[1]['karyawan'], $workingDates[9])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[1]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_IZIN,
                    'tanggal_mulai'     => $workingDates[9]->toDateString(),
                    'tanggal_selesai'   => $workingDates[9]->toDateString(),
                    'alasan'            => 'Mengurus perpanjangan SIM dan dokumen kependudukan',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_DISETUJUI,
                    'tanggal_pengajuan' => $workingDates[9]->copy()->subDay()->setTime(18, 30),
                ]);
            }

            if (isset($createdEmployees[6]['karyawan'], $workingDates[13])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[6]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_CUTI,
                    'tanggal_mulai'     => $workingDates[13]->toDateString(),
                    'tanggal_selesai'   => $workingDates[13]->toDateString(),
                    'alasan'            => 'Cuti tahunan keperluan keluarga besar',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_DISETUJUI,
                    'tanggal_pengajuan' => $workingDates[13]->copy()->subDays(2)->setTime(10, 15),
                ]);
            }

            if (isset($createdEmployees[10]['karyawan'], $workingDates[15])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[10]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_IZIN,
                    'tanggal_mulai'     => $workingDates[15]->toDateString(),
                    'tanggal_selesai'   => $workingDates[15]->toDateString(),
                    'alasan'            => 'Menghadiri wisuda adik kandung di Bandung',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_DISETUJUI,
                    'tanggal_pengajuan' => $workingDates[15]->copy()->subDays(2)->setTime(14, 0),
                ]);
            }

            // Ditolak
            if (isset($createdEmployees[4]['karyawan'], $workingDates[7])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[4]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_CUTI,
                    'tanggal_mulai'     => $workingDates[7]->toDateString(),
                    'tanggal_selesai'   => $workingDates[7]->toDateString(),
                    'alasan'            => 'Cuti mendadak untuk rekreasi pribadi',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_DITOLAK,
                    'tanggal_pengajuan' => $workingDates[7]->copy()->subDay()->setTime(21, 10),
                ]);
            }

            if (isset($createdEmployees[7]['karyawan'], $workingDates[11])) {
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[7]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_IZIN,
                    'tanggal_mulai'     => $workingDates[11]->toDateString(),
                    'tanggal_selesai'   => $workingDates[11]->toDateString(),
                    'alasan'            => 'Izin urusan pribadi tanpa keterangan lengkap',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_DITOLAK,
                    'tanggal_pengajuan' => $workingDates[11]->copy()->subDay()->setTime(20, 45),
                ]);
            }

            // 12. Tiga (3) Data Pengajuan Izin Aktif Berstatus MENUNGGU untuk Demo Approval
            // Ditujukan kepada Ahmad Fauzi ($karAtasan), dengan pemohon bawahan langsung
            if (isset($createdEmployees[0]['karyawan'])) {
                // Dewi Lestari: Cuti tahunan mendatang
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[0]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_CUTI,
                    'tanggal_mulai'     => Carbon::today()->addDays(2)->toDateString(),
                    'tanggal_selesai'   => Carbon::today()->addDays(4)->toDateString(),
                    'alasan'            => 'Cuti tahunan untuk menghadiri pernikahan saudara di Yogyakarta',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_MENUNGGU,
                    'tanggal_pengajuan' => Carbon::now()->subHours(6),
                ]);
            }

            if (isset($createdEmployees[1]['karyawan'])) {
                // Bambang Pamungkas: Izin sakit rawat jalan mendatang
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[1]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_SAKIT,
                    'tanggal_mulai'     => Carbon::today()->addDay()->toDateString(),
                    'tanggal_selesai'   => Carbon::today()->addDays(2)->toDateString(),
                    'alasan'            => 'Pemeriksaan kesehatan rawat jalan dan masa pemulihan medis',
                    'lampiran'          => 'attachments/surat_rujukan_demo.pdf',
                    'status'            => PengajuanIzin::STATUS_MENUNGGU,
                    'tanggal_pengajuan' => Carbon::now()->subHours(3),
                ]);
            }

            if (isset($createdEmployees[2]['karyawan'])) {
                // Eka Nurhayati: Izin keperluan administrasi kependudukan
                $recordLeave([
                    'id_karyawan'       => $createdEmployees[2]['karyawan']->id_karyawan,
                    'id_penyetuju'      => $karAtasan->id_karyawan,
                    'jenis'             => PengajuanIzin::JENIS_IZIN,
                    'tanggal_mulai'     => Carbon::today()->addDays(3)->toDateString(),
                    'tanggal_selesai'   => Carbon::today()->addDays(3)->toDateString(),
                    'alasan'            => 'Keperluan administrasi kependudukan di kantor Dinas Kependudukan dan Catatan Sipil',
                    'lampiran'          => null,
                    'status'            => PengajuanIzin::STATUS_MENUNGGU,
                    'tanggal_pengajuan' => Carbon::now()->subHour(),
                ]);
            }
        }

        // 13. Akun Demo Utama (karyawan1, karyawan2, atasan, admin):
        // Pastikan akun bersih untuk gladi demo hari ini (JANGAN ada absensi today())
        // Berikan riwayat absensi 6 hari lampau pada karyawan1 agar menu Riwayat terisi.
        if ($karKaryawan1) {
            // Hapus absensi today() jika ada
            Absensi::where('id_karyawan', $karKaryawan1->id_karyawan)
                ->whereDate('tanggal', Carbon::today())
                ->delete();

            // 6 hari kerja lampau
            $recentWorkingDates = array_slice($workingDates, -6);
            foreach ($recentWorkingDates as $idx => $rDate) {
                $rDateStr = $rDate->toDateString();
                $isLate   = ($idx === 2);

                $recordAttendance([
                    'id_karyawan' => $karKaryawan1->id_karyawan,
                    'id_shift'    => $shiftReguler->id_shift,
                    'id_lokasi'   => $lokasiPusat->id_lokasi,
                    'tanggal'     => $rDateStr,
                    'jam_masuk'   => $isLate ? '08:16:30' : '07:54:12',
                    'jam_pulang'  => '16:06:50',
                    'lat_masuk'   => -6.32771000,
                    'long_masuk'  => 108.32001000,
                    'lat_pulang'  => -6.32769000,
                    'long_pulang' => 108.32002000,
                    'foto_masuk'  => 'attendance/karyawan1_demo_in.jpg',
                    'foto_pulang' => 'attendance/karyawan1_demo_out.jpg',
                    'skor_wajah'  => 0.8950,
                    'status'      => $isLate ? Absensi::STATUS_TERLAMBAT : Absensi::STATUS_HADIR,
                    'keterangan'  => $isLate ? 'Terlambat kendala lalu lintas' : 'Presensi tepat waktu',
                ]);
            }
        }

        if ($karKaryawan2) {
            // Hapus absensi today() jika ada agar siap digunakan
            Absensi::where('id_karyawan', $karKaryawan2->id_karyawan)
                ->whereDate('tanggal', Carbon::today())
                ->delete();
        }

        // Pastikan jadwal today() tersedia untuk seluruh akun demo
        $todayStr = Carbon::today()->toDateString();
        foreach ([$karAdmin, $karAtasan, $karKaryawan1, $karKaryawan2] as $karDemo) {
            if ($karDemo) {
                $recordSchedule($karDemo->id_karyawan, $shiftReguler->id_shift, $todayStr);
            }
        }
    }
}
