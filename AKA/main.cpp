// FPB (Euclidean) REKURSIF - kompleksitas O(log(min(a,b)))
// Satu program untuk laporan (gabungan versi final dan lengkap).
//
// Dataset       : amazon_delivery.csv (kolom Area dan Delivery_Time)
// Ukuran input  : n = min(a, b)   (ditentukan user)
// Operasi dasar : modulo (a % b)
// Taruh amazon_delivery.csv di folder yang sama dengan program ini.
//
// Bagian 1 : studi kasus dataset (interval tiap rute, lalu FPB-nya)
// Bagian 2 : analisis kasus terbaik, terburuk, batas teori, dan waktu
// Bagian 3 : contoh langkah hitung tangan
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using namespace std::chrono;

int jumlahModulo = 0;            // penghitung operasi dasar (modulo)
bool cetakLangkah = false;       // true -> cetak tiap langkah modulo
volatile long long penahan = 0;  // agar perulangan pengukuran tidak dihapus compiler

// ---------- FPB rekursif ----------
// Basis    : b == 0  -> FPB = a
// Rekurens : FPB(a, b) = FPB(b, a mod b)
long long fpb(long long a, long long b) {
    if (b == 0) return a;
    jumlahModulo++;
    if (cetakLangkah)
        cout << "   " << a << " % " << b << " = " << a % b << "\n";
    return fpb(b, a % b);
}

// ---------- FPB banyak angka, juga rekursif ----------
// FPB(v[i], ..., v[akhir]) = FPB(v[i], FPB(v[i+1], ..., v[akhir]))
long long fpbDaftar(const vector<long long>& v, size_t i) {
    if (i + 1 == v.size()) return v[i];              // basis: tinggal satu angka
    long long sisa = fpbDaftar(v, i + 1);
    jumlahModulo = 0;
    long long hasil = fpb(v[i], sisa);
    cout << "FPB(" << v[i] << ", " << sisa << ") = " << hasil
         << "  -> modulo " << jumlahModulo << " kali\n";
    return hasil;
}

string trim(string s) {
    size_t i = s.find_first_not_of(" \r\n");
    size_t j = s.find_last_not_of(" \r\n");
    if (i == string::npos) return "";
    return s.substr(i, j - i + 1);
}

// ---------- BAGIAN 1: studi kasus dari dataset ----------
void bagianDataset() {
    ifstream file("amazon_delivery.csv");
    if (!file) {
        cout << "File amazon_delivery.csv tidak ditemukan (bagian 1 dilewati)\n";
        return;
    }
    string baris, sel;
    getline(file, baris);
    int posArea = -1, posWaktu = -1, k = 0;
    stringstream judul(baris);
    while (getline(judul, sel, ',')) {
        sel = trim(sel);
        if (sel == "Area") posArea = k;
        if (sel == "Delivery_Time") posWaktu = k;
        k++;
    }

    map<string, double> total;
    map<string, int> jumlah;
    while (getline(file, baris)) {
        stringstream ss(baris);
        vector<string> kolom;
        while (getline(ss, sel, ',')) kolom.push_back(trim(sel));
        if ((int)kolom.size() <= max(posArea, posWaktu)) continue;
        total[kolom[posArea]] += stod(kolom[posWaktu]);
        jumlah[kolom[posArea]]++;
    }
    if (total.empty()) {
        cout << "Tidak ada data yang terbaca (bagian 1 dilewati)\n";
        return;
    }

    // interval tiap Area = rata-rata waktu pengiriman, dibulatkan ke kelipatan 5
    vector<long long> interval;
    cout << left << setw(15) << "Rute (Area)" << setw(11) << "Rata-rata" << "Interval\n";
    for (map<string, double>::iterator p = total.begin(); p != total.end(); p++) {
        double rata = p->second / jumlah[p->first];
        long long iv = llround(rata / 5) * 5;
        interval.push_back(iv);
        cout << left << setw(15) << p->first << setw(11) << fixed << setprecision(2)
             << rata << iv << " menit\n";
    }

    cout << "\nFPB semua rute (rekursif, dari kanan ke kiri):\n";
    long long g = fpbDaftar(interval, 0);
    cout << "FPB semua interval = " << g << " menit\n";
}

// ---------- BAGIAN 2 dan 3: analisis dengan input size dari user ----------
void bagianInputSize() {
    int mode;
    cout << "Pilih ukuran input: 1 = otomatis (bawaan), 2 = isi sendiri : ";
    cin >> mode;

    vector<long long> n;
    if (mode == 2) {
        int banyak;
        cout << "Berapa banyak ukuran input yang diuji? ";
        cin >> banyak;
        for (int i = 0; i < banyak; i++) {
            long long x;
            cout << "Ukuran input ke-" << i + 1 << " (n >= 1): ";
            cin >> x;
            if (x >= 1) n.push_back(x);
            else cout << "   dilewati (n harus >= 1)\n";
        }
    } else {
        // ukuran input bawaan, langsung dipakai tanpa perlu mengisi
        long long bawaan[] = {1, 10, 20, 50, 100, 500, 1000, 5000, 10000,
                              1000000, 1000000000};
        for (int i = 0; i < 11; i++) n.push_back(bawaan[i]);
    }
    if (n.empty()) { cout << "Tidak ada ukuran input yang valid\n"; return; }

    const double PHI = 1.6180339887;   // a = n * PHI -> mendekati kasus terburuk

    cout << "\nKasus terbaik   : a = 2n, b = n  (sisa langsung 0)\n";
    cout << "Kasus terburuk  : a = n * 1,618, b = n  (mendekati Fibonacci berurutan)\n";
    cout << "Batas teori     : ceil(log_phi(n)) + 2\n\n";
    cout << left << setw(14) << "n" << setw(10) << "Terbaik" << setw(10) << "Terburuk"
         << setw(14) << "Batas teori" << "Waktu terburuk (ns)\n";
    cout << string(62, '-') << "\n";

    for (size_t i = 0; i < n.size(); i++) {
        long long b = n[i];
        long long aBaik = 2 * n[i];
        long long aBuruk = llround(n[i] * PHI);

        jumlahModulo = 0;
        fpb(aBaik, b);
        int modBaik = jumlahModulo;

        jumlahModulo = 0;
        fpb(aBuruk, b);
        int modBuruk = jumlahModulo;

        int batas = (int)ceil(log((double)n[i]) / log(PHI)) + 2;

        // ukur waktu kasus terburuk: diulang 1.000.000 kali lalu dirata-rata
        const int ULANG = 1000000;
        steady_clock::time_point mulai = steady_clock::now();
        for (int r = 0; r < ULANG; r++) penahan = fpb(aBuruk, b);
        steady_clock::time_point selesai = steady_clock::now();
        double waktu = duration<double, nano>(selesai - mulai).count() / ULANG;

        cout << left << setw(14) << n[i] << setw(10) << modBaik << setw(10) << modBuruk
             << setw(14) << batas << fixed << setprecision(2) << waktu << "\n";
    }

    // BAGIAN 3: langkah hitung tangan untuk n terkecil yang >= 10
    long long kecil = n[0];
    for (size_t i = 1; i < n.size(); i++) if (n[i] < kecil) kecil = n[i];
    for (size_t i = 0; i < n.size(); i++)
        if (n[i] >= 10 && (kecil < 10 || n[i] < kecil)) kecil = n[i];
    long long a = llround(kecil * PHI), b = kecil;

    cout << "\n=== BAGIAN 3: Langkah hitung tangan, n = " << kecil
         << " -> FPB(" << a << ", " << b << ") ===\n";
    cetakLangkah = true;
    jumlahModulo = 0;
    long long g = fpb(a, b);
    cetakLangkah = false;
    cout << "   % terakhir menghasilkan 0 -> FPB = " << g << "\n";
    cout << "   Jumlah modulo = " << jumlahModulo
         << ", jumlah pemanggilan fungsi = " << jumlahModulo + 1 << "\n";
}

int main() {
    cout << "=== BAGIAN 1: Interval pengiriman dari dataset ===\n";
    bagianDataset();
    cout << "\n=== BAGIAN 2: Analisis O(log(min(a,b))) dengan input size ===\n";
    bagianInputSize();
    return 0;
}
