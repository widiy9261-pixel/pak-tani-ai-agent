# Pak Tani Digital AI Agent

Starter kit untuk pipeline produksi konten semi-autonomous:
Research → Script → SEO → Quality Check → Human Approval → Publish-ready.

## Prinsip keselamatan
- Agent otomatis membuat draft dan laporan.
- Publikasi, pengiriman, penghapusan, pembelian, dan tindakan eksternal selalu membutuhkan persetujuan manusia.
- Simpan API key hanya di GitHub Secrets / environment n8n, jangan di commit.
- Gunakan branch terpisah dan Pull Request untuk perubahan kode.

## Menjalankan lokal
1. Python 3.11+
2. `python -m venv .venv`
3. Aktifkan virtualenv, lalu `pip install -r requirements.txt`
4. Salin `.env.example` menjadi `.env`, isi `OPENAI_API_KEY`.
5. `python -m app.cli --topic "Cara menyimpan air bersih saat kemarau" --duration 10`

Jika `OPENAI_API_KEY` belum diisi, mode demo menghasilkan draft template agar alur dapat diuji.

## Approval
Output disimpan di `storage/content/<slug>/` dengan `status: awaiting_approval`.
Untuk tahap awal, ubah status secara manual setelah review. Workflow ini tidak mempublikasikan konten.

## n8n
Import `n8n/content-pipeline.json` ke n8n. Workflow contoh menerima webhook, memanggil API agent, lalu mengembalikan status draft. Atur `AGENT_API_URL` dan `AGENT_API_TOKEN` di credential/environment n8n.

## API
Jalankan `uvicorn app.api:app --host 0.0.0.0 --port 8000`.
- `POST /jobs` membuat draft.
- `GET /jobs/{job_id}` membaca hasil.
- `GET /health` health check.

## GitHub Actions
Workflow `agent-ci.yml` menjalankan pemeriksaan dasar pada push/PR. Workflow `scheduled-report.yml` hanya memeriksa status dan tidak melakukan publikasi.
