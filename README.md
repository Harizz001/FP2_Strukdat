# Jalur Timur – Aplikasi Navigasi Multi Tujuan (Python)
 
Proyek 2 – Struktur Data dan Analisa Algoritma (EC234303)
 
Aplikasi desktop untuk memilih satu titik awal dan beberapa titik tujuan di peta skematis Surabaya timur, lalu menampilkan rute yang harus ditempuh. Fitur multi tujuan ini mirip multi stop pada Grab atau Gojek.
 
## Demo
 
- Video simulasi: *(tempel tautan video atau GIF rekaman layar Anda di sini)*
- Simulasi interaktif versi web (opsional): *(tempel tautan jika ikut dikumpulkan)*
 
## Cara menjalankan
 
Syarat: Python 3.8 atau lebih baru. Tidak ada pustaka tambahan, hanya `tkinter` dan `heapq` bawaan Python.
 
```bash
python navigasi.py
```
 
Jika muncul error `No module named tkinter` di Linux:
 
```bash
sudo apt install python3-tk
```
 
## Cara memakai
 
1. Klik satu tempat di peta sebagai **titik awal** (lencana merah S).
2. Klik satu atau lebih tempat lain sebagai **tujuan**. Urutan klik tercatat (1, 2, 3, ...).
3. Pilih cara jalan, lalu tekan **Tampilkan rute**:
   - **Sesuai urutan**: tujuan dikunjungi sesuai urutan klik.
   - **Terdekat dulu (Greedy)**: dari posisi sekarang, selalu menuju tujuan terdekat yang tersisa, lalu ulangi dari titik itu sampai semua tujuan terkunjungi.
4. Tekan **Bandingkan** untuk melihat jarak total kedua cara dan mana yang lebih pendek. Tekan **Ulang** untuk memulai lagi.
 
Untuk kedua cara, aplikasi menampilkan garis rute di peta, urutan kunjungan, jarak tiap ruas beserta jalur yang dilalui, dan jarak total.
 
## Stack
 
| Bagian | Pilihan | Alasan |
|---|---|---|
| Bahasa | Python 3 | Ringkas, cocok untuk menulis algoritma |
| GUI | Tkinter (`Canvas`) | Bawaan Python, tanpa instalasi |
| Priority queue | `heapq` | Min-heap bawaan untuk Dijkstra |
| Peta | Gambar skematis di `Canvas` | Simpul dan ruas mudah digambar dan dianimasikan |
 
Catatan: peta ini skematis dan jarak antar titik adalah perkiraan untuk simulasi, bukan data jalan sebenarnya.
 
## Struktur data
 
**Graf berbobot tak berarah** disimpan sebagai *adjacency list* berupa dictionary.
 
```python
PLACES = {1: ("Asrama Haji", x, y), ...}   # simpul: nama dan koordinat di canvas
EDGES  = [(1, 11, 3.1), ...]               # ruas: (simpul A, simpul B, jarak km)
graph  = {1: [(11, 3.1), (2, 2.4)], ...}   # hasil build_graph()
```
 
- Simpul bernama kosong (`""`) adalah persimpangan: bisa dilewati tetapi tidak bisa dipilih sebagai tujuan.
- Setiap ruas dimasukkan dua kali ke `graph` karena jalan dua arah.
- Titik awal disimpan di `App.start`, tujuan di list `App.dests` sesuai urutan klik.
- Min-heap (`heapq`) menyimpan pasangan `(jarak, simpul)` di dalam Dijkstra.
 
## Algoritma
 
### 1. Dijkstra – jarak terpendek
 
`dijkstra(graph, src)` menghitung jarak terpendek dari `src` ke semua simpul lain.
 
1. Jarak `src` = 0, simpul lain = tak hingga. Masukkan `(0, src)` ke min-heap.
2. Ambil `(d, u)` dengan jarak terkecil dari heap. Jika `d` lebih besar dari `dist[u]`, lewati (entri usang).
3. Untuk tiap tetangga `v` dari `u`: jika `d + bobot < dist[v]`, perbarui `dist[v]`, catat `prev[v] = u`, lalu masukkan ke heap.
4. Ulangi sampai heap kosong.
 
`path_to(prev, src, target)` menyusun jalur dengan menelusuri `prev` mundur dari `target`, lalu membaliknya.
 
Kompleksitas: O((V + E) log V) karena memakai priority queue.
 
### 2. Mode Sesuai urutan
 
`plan_order()` menjalankan Dijkstra untuk tiap pasangan berurutan (awal → tujuan 1 → tujuan 2 → ...) lalu menjumlahkan jaraknya.
 
### 3. Mode Greedy (nearest neighbor)
 
`plan_greedy()`:
 
1. Dari posisi sekarang, jalankan Dijkstra.
2. Dari tujuan yang tersisa, pilih yang jaraknya paling kecil: `min(remaining, key=lambda x: dist[x])`.
3. Pindah ke tujuan itu, hapus dari daftar sisa, ulangi.
 
Greedy memilih yang terbaik **saat ini** tanpa melihat dampaknya ke depan. Hasilnya cepat tetapi **tidak selalu optimal**. Mencari urutan terbaik sebenarnya mirip *Travelling Salesman Problem* yang bersifat NP-hard.
 
Kompleksitas: k tujuan memerlukan k kali Dijkstra, jadi O(k · (V + E) log V).
 
Contoh hasil (Asrama Haji → Pantai Kenjeran, PENS, Pasar Keputih): sesuai urutan 22,2 km, greedy 14,6 km.
 
## Peta kode di `navigasi.py`
 
| Bagian | Fungsi |
|---|---|
| `PLACES`, `EDGES`, `build_graph()` | Data graf dan pembentukan adjacency list |
| `dijkstra()`, `path_to()` | Jarak terpendek dan rekonstruksi jalur |
| `plan_order()`, `plan_greedy()` | Menyusun urutan kunjungan, ruas, jarak total, dan log Greedy |
| `App.redraw()`, `badge()` | Menggambar peta, jarak ruas, dan lencana urutan |
| `App.on_click()`, `pick()` | Menangani klik simpul |
| `App.show()`, `draw_leg()` | Menampilkan rute dengan animasi per ruas dan mengisi panel hasil |
| `App.compare()` | Menjalankan kedua cara dan menandai yang lebih pendek |
 
Algoritma (bagian 2) sengaja dipisah dari GUI, sehingga bisa diuji tanpa tampilan:
 
```python
import navigasi as n
g = n.build_graph()
legs, total, _ = n.plan_order(g, 1, [9, 4, 6])
print(round(total, 1))  # 22.2
```
 
## Materi EAS yang tercakup
 
- **Graph**: peta jalan sebagai graf berbobot (adjacency list)
- **Greedy Algorithm**: mode terdekat dulu
- **Dijkstra**: jarak dan jalur terpendek dengan priority queue
- **BFS, DFS, Tree**: tidak dipakai langsung di aplikasi ini. Untuk belajar, bandingkan BFS (graf tak berbobot, jumlah ruas terkecil) dengan Dijkstra pada graf yang sama.