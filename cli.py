import argparse, json
from dotenv import load_dotenv
from app.pipeline import create_job

def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", required=True)
    parser.add_argument("--duration", type=int, default=10)
    args = parser.parse_args()
    result = create_job(args.topic, args.duration)
    print(json.dumps({"job_id": result["job_id"], "status": result["status"],
                      "script": f"storage/content/{result['job_id']}/script.md",
                      "seo": f"storage/content/{result['job_id']}/seo.md"},
                     ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
