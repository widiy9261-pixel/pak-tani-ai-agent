import json, os, re
from datetime import datetime, timezone
from pathlib import Path
from slugify import slugify

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "storage" / "content"

SYSTEM = """Kamu adalah Pak Tani Digital, editor dan produser konten berbahasa Indonesia
tentang tutorial bertahan hidup di desa, pertanian rumah tangga, pangan, air,
keterampilan praktis, dan kemandirian desa. Buat konten akurat, aman, praktis,
tidak mengarang data atau sumber. Jika informasi tidak pasti, tandai untuk verifikasi.
Jangan memberi instruksi berbahaya. Jangan pernah mempublikasikan konten.
Kembalikan JSON valid dengan keys: research_summary, outline, script,
youtube_title, description, tags, thumbnail_brief, fact_check, quality_notes.
Script harus sesuai durasi yang diminta dan memiliki hook, pembahasan bertahap,
contoh praktis, rangkuman, dan CTA."""

def demo_payload(topic: str, duration: int):
    return {
        "research_summary": f"Draft demo untuk topik: {topic}. Riset faktual masih perlu dilengkapi.",
        "outline": ["Pembukaan dan masalah", "Alat/bahan dan persiapan", "Langkah praktik", "Kesalahan umum", "Rangkuman"],
        "script": f"# {topic}\n\n[HOOK]\nPernah mengalami masalah ini di desa? Dalam video ini kita bahas {topic.lower()}.\n\n[ISI]\n1. Persiapan: jelaskan kebutuhan, kondisi lokasi, dan keselamatan.\n2. Praktik: uraikan langkah secara bertahap dan sesuaikan dengan kondisi setempat.\n3. Evaluasi: periksa hasil dan catat hal yang perlu diperbaiki.\n\n[PENUTUP]\nItulah panduan awal {topic.lower()}. Sesuaikan praktik dengan kondisi setempat dan verifikasi informasi teknis sebelum diterapkan. Jangan lupa berlangganan Pak Tani Digital.\n\nCatatan: ini draft demo, bukan naskah final.",
        "youtube_title": f"{topic} | Panduan Praktis untuk Kehidupan Desa",
        "description": f"Di video ini kita membahas {topic.lower()} secara praktis. Draft ini perlu ditinjau dan diverifikasi sebelum tayang.",
        "tags": ["Pak Tani Digital", "tutorial desa", "bertahan hidup", "pertanian"],
        "thumbnail_brief": f"Visual utama yang jelas menggambarkan: {topic}. Teks singkat, kontras tinggi, tanpa klaim berlebihan.",
        "fact_check": ["Tambahkan sumber tepercaya untuk klaim teknis.", "Verifikasi angka, dosis, dan rekomendasi lokal."],
        "quality_notes": ["Mode demo aktif; isi perlu dilengkapi riset."],
    }

def generate(topic: str, duration: int = 10):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return demo_payload(topic, duration)
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Topik: {topic}\nDurasi: {duration} menit\nBuat paket konten lengkap dalam JSON valid."}
        ],
        temperature=0.6,
    )
    return json.loads(response.choices[0].message.content)

def create_job(topic: str, duration: int = 10):
    if not topic.strip():
        raise ValueError("Topik tidak boleh kosong")
    data = generate(topic, duration)
    job_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + slugify(topic)[:45]
    folder = STORE / job_id
    folder.mkdir(parents=True, exist_ok=True)
    record = {
        "job_id": job_id,
        "topic": topic,
        "duration_minutes": duration,
        "status": "awaiting_approval",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "approval_required": True,
        "publish_enabled": False,
        "content": data,
    }
    (folder / "job.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    (folder / "script.md").write_text(data.get("script", ""), encoding="utf-8")
    (folder / "seo.md").write_text(
        f"# SEO\n\n## Judul\n{data.get('youtube_title','')}\n\n## Deskripsi\n{data.get('description','')}\n\n## Tags\n{', '.join(data.get('tags', []))}\n\n## Brief thumbnail\n{data.get('thumbnail_brief','')}\n",
        encoding="utf-8"
    )
    return record

def read_job(job_id: str):
    path = STORE / job_id / "job.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
