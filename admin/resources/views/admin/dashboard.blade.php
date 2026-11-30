@extends('layouts.admin')

@section('title', 'Dasbor Admin — SIAKAR')
@section('header', 'Dasbor Operasional HR')

@section('content')
    <div class="space-y-6">
        {{-- Banner Sambutan Ringkas --}}
        <div class="bg-surface border border-outline rounded-card px-5 py-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <div>
                <h2 class="text-base font-bold text-navy">Selamat Datang di Panel Admin SIAKAR</h2>
                <p class="text-sm text-muted mt-0.5">
                    Ringkasan kehadiran wajah, persetujuan izin, dan pemantauan operasional karyawan secara real-time.
                </p>
            </div>
            <div class="inline-flex items-center gap-2 px-3 py-1.5 rounded-input bg-tint border border-outline text-xs font-semibold text-navy shrink-0 self-start sm:self-auto">
                <svg class="w-4 h-4 text-primary shrink-0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                    <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                    <line x1="16" y1="2" x2="16" y2="6"></line>
                    <line x1="8" y1="2" x2="8" y2="6"></line>
                    <line x1="3" y1="10" x2="21" y2="10"></line>
                </svg>
                <span>{{ $todayFormatted }}</span>
            </div>
        </div>

        {{-- Blok A: 4 Kartu Ringkasan (KPI) --}}
        <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            {{-- KPI 1: Karyawan & Wajah Terdaftar --}}
            <a href="{{ route('admin.karyawan.index') }}"
               class="group bg-surface border border-outline rounded-card p-5 hover:border-primary transition flex flex-col justify-between">
                <div class="flex items-start justify-between gap-3">
                    <div>
                        <p class="text-xs font-semibold uppercase tracking-wide text-muted">Karyawan &amp; Wajah Terdaftar</p>
                        <p class="text-3xl font-bold text-navy mt-2">{{ $activeEmployeesCount }}</p>
                    </div>
                    <span class="w-10 h-10 rounded-input bg-tint text-primary flex items-center justify-center shrink-0 group-hover:bg-primary group-hover:text-white transition">
                        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path>
                            <circle cx="9" cy="7" r="4"></circle>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"></path>
                            <path d="M16 3.13a4 4 0 0 1 0 7.75"></path>
                        </svg>
                    </span>
                </div>
                <div class="mt-4 pt-3 border-t border-outline/60 flex items-center justify-between text-xs">
                    <span class="inline-flex items-center px-2 py-0.5 rounded-full font-semibold bg-[#E3F3E7] text-[#1F6B33]">
                        {{ $registeredFacesCount }} wajah terdaftar
                    </span>
                    <span class="text-primary font-semibold group-hover:underline">Kelola &rarr;</span>
                </div>
            </a>

            {{-- KPI 2: Kehadiran Hari Ini & Bulan Ini --}}
            <a href="{{ route('admin.laporan.index') }}"
               class="group bg-surface border border-outline rounded-card p-5 hover:border-primary transition flex flex-col justify-between">
                <div class="flex items-start justify-between gap-3">
                    <div>
                        <p class="text-xs font-semibold uppercase tracking-wide text-muted">Kehadiran Hari Ini</p>
                        <p class="text-3xl font-bold text-navy mt-2">{{ $checkedInTodayCount }}</p>
                    </div>
                    <span class="w-10 h-10 rounded-input bg-[#E3F3E7] text-[#1F6B33] flex items-center justify-center shrink-0 group-hover:bg-primary group-hover:text-white transition">
                        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
                            <polyline points="22 4 12 14.01 9 11.01"></polyline>
                        </svg>
                    </span>
                </div>
                <div class="mt-4 pt-3 border-t border-outline/60 flex items-center justify-between text-xs">
                    <span class="text-muted">
                        Bulan ini: <strong class="text-navy font-semibold">{{ $monthlyAttendanceRate }}</strong>
                    </span>
                    <span class="text-primary font-semibold group-hover:underline">Rekap &rarr;</span>
                </div>
            </a>

            {{-- KPI 3: Izin Menunggu Persetujuan (Aksen Amber/Kuning) --}}
            <a href="{{ route('admin.laporan.index') }}"
               class="group bg-surface border border-[#E6C98A] rounded-card p-5 hover:border-[#9A5B00] transition flex flex-col justify-between relative overflow-hidden">
                <span class="absolute inset-x-0 top-0 h-1 bg-[#D97706]" aria-hidden="true"></span>
                <div class="flex items-start justify-between gap-3">
                    <div>
                        <p class="text-xs font-semibold uppercase tracking-wide text-[#9A5B00]">Izin Menunggu Persetujuan</p>
                        <p class="text-3xl font-bold text-navy mt-2">{{ $pendingLeavesCount }}</p>
                    </div>
                    <span class="w-10 h-10 rounded-input bg-[#FFF1D6] text-[#9A5B00] flex items-center justify-center shrink-0">
                        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <circle cx="12" cy="12" r="10"></circle>
                            <polyline points="12 6 12 12 16 14"></polyline>
                        </svg>
                    </span>
                </div>
                <div class="mt-4 pt-3 border-t border-outline/60 flex items-center justify-between text-xs">
                    <span class="inline-flex items-center px-2 py-0.5 rounded-full font-semibold bg-[#FFF1D6] text-[#9A5B00]">
                        {{ $pendingLeavesCount > 0 ? 'Menunggu keputusan atasan' : 'Semua izin terproses' }}
                    </span>
                    <span class="text-[#9A5B00] font-semibold group-hover:underline">Detail &rarr;</span>
                </div>
            </a>

            {{-- KPI 4: Perlu Koreksi Absensi --}}
            <a href="{{ route('admin.absensi.index') }}"
               class="group bg-surface border border-outline rounded-card p-5 hover:border-primary transition flex flex-col justify-between">
                <div class="flex items-start justify-between gap-3">
                    <div>
                        <p class="text-xs font-semibold uppercase tracking-wide text-muted">Perlu Koreksi Absensi</p>
                        <p class="text-3xl font-bold {{ $needsCorrectionCount > 0 ? 'text-[#A32121]' : 'text-navy' }} mt-2">
                            {{ $needsCorrectionCount }}
                        </p>
                    </div>
                    <span class="w-10 h-10 rounded-input {{ $needsCorrectionCount > 0 ? 'bg-[#FBE3E3] text-[#A32121]' : 'bg-tint text-navy' }} flex items-center justify-center shrink-0">
                        <svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                            <path d="M12 20h9"></path>
                            <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                        </svg>
                    </span>
                </div>
                <div class="mt-4 pt-3 border-t border-outline/60 flex items-center justify-between text-xs">
                    <span class="{{ $needsCorrectionCount > 0 ? 'text-[#A32121] font-medium' : 'text-muted' }}">
                        {{ $needsCorrectionCount > 0 ? 'Belum absen pulang (< hari ini)' : 'Tidak ada lupa checkout' }}
                    </span>
                    <span class="text-primary font-semibold group-hover:underline">Koreksi &rarr;</span>
                </div>
            </a>
        </div>

        {{-- Blok B: Grafik Batang Bertumpuk (Tren Kehadiran 14 Hari Kerja Terakhir) --}}
        <x-card>
            <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-5">
                <div>
                    <h2 class="text-base font-semibold text-navy">Tren Kehadiran 14 Hari Kerja Terakhir</h2>
                    <p class="text-xs text-muted mt-0.5">Periode kerja: {{ $chartPeriodLabel }} (Senin–Jumat di luar hari libur nasional)</p>
                </div>

                {{-- Legenda Warna --}}
                <div class="flex flex-wrap items-center gap-3 text-xs font-medium text-navy">
                    <span class="inline-flex items-center gap-1.5">
                        <span class="w-3 h-3 rounded-sm bg-primary inline-block"></span>
                        Hadir
                    </span>
                    <span class="inline-flex items-center gap-1.5">
                        <span class="w-3 h-3 rounded-sm bg-[#D97706] inline-block"></span>
                        Terlambat
                    </span>
                    <span class="inline-flex items-center gap-1.5">
                        <span class="w-3 h-3 rounded-sm bg-[#1F4E8C] inline-block"></span>
                        Izin / Sakit
                    </span>
                    <span class="inline-flex items-center gap-1.5">
                        <span class="w-3 h-3 rounded-sm bg-[#A32121] inline-block"></span>
                        Alpha
                    </span>
                </div>
            </div>

            @if ($hasChartData)
                <div class="pt-4">
                    <div class="flex gap-3">
                        {{-- Label Sumbu Y --}}
                        <div class="flex flex-col justify-between h-48 text-[11px] text-muted font-medium text-right pr-1 select-none shrink-0">
                            <span>{{ $maxDailyTotal }}</span>
                            <span>{{ $chartMidScale }}</span>
                            <span>0</span>
                        </div>

                        {{-- Area Plot Batang Bertumpuk --}}
                        <div class="relative flex-1">
                            {{-- Garis Bantu Horizontal --}}
                            <div class="absolute inset-x-0 top-0 h-48 flex flex-col justify-between pointer-events-none" aria-hidden="true">
                                <div class="border-b border-dashed border-outline"></div>
                                <div class="border-b border-dashed border-outline/70"></div>
                                <div class="border-b border-outline"></div>
                            </div>

                            {{-- 14 Kolom Tanggal Kerja --}}
                            <div class="relative z-10 grid grid-cols-14 gap-1.5 sm:gap-2 items-end h-48 px-1"
                                 style="grid-template-columns: repeat(14, minmax(0, 1fr));">
                                @foreach ($trendDays as $day)
                                    @php
                                        $tooltipSummary = "{$day['fullLabel']} — Hadir: {$day['hadir']}, Terlambat: {$day['terlambat']}, Izin/Sakit: {$day['izin_sakit']}, Alpha: {$day['alpa']} (Total: {$day['total']})";
                                    @endphp
                                    <div class="group relative flex flex-col items-center justify-end h-full"
                                         title="{{ $tooltipSummary }}">
                                        {{-- Tooltip Hover Offline --}}
                                        <div class="hidden group-hover:block absolute bottom-full mb-2 z-20 w-44 p-2.5 rounded-input bg-navy text-white text-[11px] leading-relaxed shadow-lg pointer-events-none">
                                            <p class="font-semibold border-b border-white/15 pb-1 mb-1">{{ $day['fullLabel'] }}</p>
                                            <div class="flex justify-between"><span>Hadir:</span><span class="font-semibold">{{ $day['hadir'] }}</span></div>
                                            <div class="flex justify-between"><span>Terlambat:</span><span class="font-semibold">{{ $day['terlambat'] }}</span></div>
                                            <div class="flex justify-between"><span>Izin/Sakit:</span><span class="font-semibold">{{ $day['izin_sakit'] }}</span></div>
                                            <div class="flex justify-between"><span>Alpha:</span><span class="font-semibold">{{ $day['alpa'] }}</span></div>
                                        </div>

                                        @if ($day['total'] > 0)
                                            <div class="w-full max-w-[34px] rounded-t-md overflow-hidden flex flex-col-reverse shadow-xs group-hover:opacity-90 transition"
                                                 style="height: {{ $day['barHeightPct'] }}%;">
                                                @if ($day['hadir'] > 0)
                                                    <div class="w-full bg-primary"
                                                         style="height: {{ $day['hadirPct'] }}%;"
                                                         title="Hadir: {{ $day['hadir'] }}"></div>
                                                @endif
                                                @if ($day['terlambat'] > 0)
                                                    <div class="w-full bg-[#D97706]"
                                                         style="height: {{ $day['terlambatPct'] }}%;"
                                                         title="Terlambat: {{ $day['terlambat'] }}"></div>
                                                @endif
                                                @if ($day['izin_sakit'] > 0)
                                                    <div class="w-full bg-[#1F4E8C]"
                                                         style="height: {{ $day['izinSakitPct'] }}%;"
                                                         title="Izin/Sakit: {{ $day['izin_sakit'] }}"></div>
                                                @endif
                                                @if ($day['alpa'] > 0)
                                                    <div class="w-full bg-[#A32121]"
                                                         style="height: {{ $day['alpaPct'] }}%;"
                                                         title="Alpha: {{ $day['alpa'] }}"></div>
                                                @endif
                                            </div>
                                        @else
                                            <div class="w-full max-w-[34px] h-1 bg-outline/60 rounded-t" aria-hidden="true"></div>
                                        @endif
                                    </div>
                                @endforeach
                            </div>

                            {{-- Label Tanggal Sumbu X --}}
                            <div class="grid gap-1.5 sm:gap-2 mt-2 px-1"
                                 style="grid-template-columns: repeat(14, minmax(0, 1fr));">
                                @foreach ($trendDays as $day)
                                    <div class="text-[10px] sm:text-[11px] text-muted text-center font-medium truncate"
                                         title="{{ $day['fullLabel'] }}">
                                        {{ $day['shortLabel'] }}
                                    </div>
                                @endforeach
                            </div>
                        </div>
                    </div>
                </div>
            @else
                <div class="rounded-card bg-tint border border-dashed border-outline px-6 py-10 text-center">
                    <svg class="w-9 h-9 text-muted mx-auto mb-2" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
                        <line x1="18" y1="20" x2="18" y2="10"></line>
                        <line x1="12" y1="20" x2="12" y2="4"></line>
                        <line x1="6" y1="20" x2="6" y2="14"></line>
                    </svg>
                    <p class="text-sm font-semibold text-navy">Belum Ada Data Tren Kehadiran</p>
                    <p class="text-xs text-muted mt-1">
                        Grafik batang bertumpuk akan otomatis terisi setelah catatan absensi karyawan tercatat pada hari kerja.
                    </p>
                </div>
            @endif
        </x-card>

        {{-- Grid Bawah 2 Kolom: Aktivitas Absensi Terbaru (Kiri) & Panel Samping (Kanan) --}}
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
            {{-- Blok C: Tabel Aktivitas Absensi Terbaru (Maks. 8 Baris) --}}
            <div class="lg:col-span-2 bg-surface border border-outline rounded-card p-5">
                <div class="flex items-center justify-between gap-2 mb-4">
                    <div>
                        <h2 class="text-base font-semibold text-navy">Aktivitas Absensi Terbaru</h2>
                        <p class="text-xs text-muted mt-0.5">8 catatan kehadiran dan status harian paling mutakhir</p>
                    </div>
                    <a href="{{ route('admin.absensi.index') }}" class="text-xs font-semibold text-primary hover:underline shrink-0">
                        Lihat Semua &rarr;
                    </a>
                </div>

                <x-table :headers="['Nama Karyawan', 'Departemen', 'Tanggal', 'Jam Masuk / Pulang', 'Status', 'Skor Wajah']">
                    @forelse ($recentAttendances as $item)
                        <tr class="hover:bg-tint">
                            <td class="px-4 py-3">
                                <div class="font-semibold text-navy">{{ $item->karyawan?->nama ?? '-' }}</div>
                                @if ($item->karyawan?->nik)
                                    <div class="text-xs text-muted">{{ $item->karyawan->nik }}</div>
                                @endif
                            </td>
                            <td class="px-4 py-3 text-muted">
                                {{ $item->karyawan?->departemen?->nama_departemen ?? '-' }}
                            </td>
                            <td class="px-4 py-3 whitespace-nowrap">
                                {{ $item->tanggal?->format('Y-m-d') ?? '-' }}
                            </td>
                            <td class="px-4 py-3 whitespace-nowrap font-mono text-xs">
                                {{ $item->jam_masuk ? substr((string) $item->jam_masuk, 0, 5) : '-' }}
                                <span class="text-muted">/</span>
                                {{ $item->jam_pulang ? substr((string) $item->jam_pulang, 0, 5) : '-' }}
                            </td>
                            <td class="px-4 py-3">
                                <x-status-badge :status="$item->status" />
                            </td>
                            <td class="px-4 py-3 font-mono text-xs">
                                @if ($item->skor_wajah !== null)
                                    <span class="px-2 py-0.5 rounded bg-tint text-navy font-semibold">
                                        {{ number_format((float) $item->skor_wajah, 4) }}
                                    </span>
                                @else
                                    <span class="text-muted">-</span>
                                @endif
                            </td>
                        </tr>
                    @empty
                        <tr>
                            <td colspan="6" class="px-4 py-8 text-center text-muted">
                                Belum ada aktivitas absensi terbaru.
                            </td>
                        </tr>
                    @endforelse
                </x-table>
            </div>

            {{-- Blok D: Panel Samping Kanan --}}
            <div class="space-y-6">
                {{-- Panel Kanan 1: Perlu Koreksi Cepat --}}
                <x-card>
                    <div class="flex items-center justify-between gap-2 mb-3">
                        <div class="flex items-center gap-2">
                            <h2 class="text-base font-semibold text-navy">Perlu Koreksi Cepat</h2>
                            @if ($needsCorrectionCount > 0)
                                <span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold bg-[#FBE3E3] text-[#A32121]">
                                    {{ $needsCorrectionCount }}
                                </span>
                            @endif
                        </div>
                        <a href="{{ route('admin.absensi.index') }}" class="text-xs font-semibold text-primary hover:underline">
                            Semua
                        </a>
                    </div>
                    <p class="text-xs text-muted mb-4">Catatan absensi lampau tanpa jam pulang (lupa checkout).</p>

                    @if ($needsCorrectionList->isNotEmpty())
                        <ul class="divide-y divide-outline">
                            @foreach ($needsCorrectionList as $missingItem)
                                <li class="py-3 first:pt-0 last:pb-0 flex items-center justify-between gap-3">
                                    <div class="min-w-0">
                                        <p class="text-sm font-semibold text-navy truncate">
                                            {{ $missingItem->karyawan?->nama ?? '-' }}
                                        </p>
                                        <p class="text-xs text-muted mt-0.5">
                                            {{ $missingItem->tanggal?->format('Y-m-d') }}
                                            &middot; Masuk {{ substr((string) $missingItem->jam_masuk, 0, 5) }}
                                        </p>
                                    </div>
                                    <a href="{{ route('admin.absensi.edit', $missingItem) }}"
                                       class="inline-flex items-center justify-center px-3 py-1.5 rounded-input bg-primary text-white text-xs font-semibold hover:bg-primary-dark transition shrink-0">
                                        Koreksi
                                    </a>
                                </li>
                            @endforeach
                        </ul>
                    @else
                        <div class="rounded-input bg-tint border border-outline px-4 py-4 text-xs text-muted text-center">
                            Semua catatan absensi lampau sudah memiliki jam pulang lengkap.
                        </div>
                    @endif
                </x-card>

                {{-- Panel Kanan 2: Hari Libur Terdekat --}}
                <x-card>
                    <div class="flex items-center justify-between gap-2 mb-3">
                        <h2 class="text-base font-semibold text-navy">Hari Libur Terdekat</h2>
                        <a href="{{ route('admin.hari-libur.index') }}" class="text-xs font-semibold text-primary hover:underline">
                            Kelola
                        </a>
                    </div>
                    <p class="text-xs text-muted mb-4">Jadwal hari libur nasional mulai hari ini ke depan.</p>

                    @if ($upcomingHolidays->isNotEmpty())
                        <ul class="divide-y divide-outline">
                            @foreach ($upcomingHolidays as $libur)
                                <li class="py-3 first:pt-0 last:pb-0 flex items-start gap-3">
                                    <div class="px-2.5 py-1.5 rounded-input bg-tint border border-outline text-center shrink-0 min-w-[56px]">
                                        <div class="text-xs font-bold text-primary leading-tight">
                                            {{ $libur->tanggal?->format('d M') }}
                                        </div>
                                        <div class="text-[10px] text-muted leading-tight mt-0.5">
                                            {{ $libur->tanggal?->format('Y') }}
                                        </div>
                                    </div>
                                    <div class="min-w-0">
                                        <p class="text-sm font-semibold text-navy leading-snug">
                                            {{ $libur->keterangan }}
                                        </p>
                                        <p class="text-xs text-muted mt-0.5">
                                            {{ $libur->tanggal?->format('Y-m-d') }}
                                        </p>
                                    </div>
                                </li>
                            @endforeach
                        </ul>
                    @else
                        <div class="rounded-input bg-tint border border-outline px-4 py-4 text-xs text-muted text-center">
                            Belum ada hari libur mendatang yang terdaftar.
                        </div>
                    @endif
                </x-card>
            </div>
        </div>
    </div>
@endsection
