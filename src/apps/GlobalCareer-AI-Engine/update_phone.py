import csv
import os

def update_phone_in_files(phone=os.environ.get("CANDIDATE_PHONE", "")):
    files_to_update = [
        "GlobalCareer-AI-Engine/data/global_migration_jobs_150plus.csv",
        "GlobalCareer-AI-Engine/data/verified_real_migration_jobs.csv",
        "GlobalCareer-AI-Engine/data/verified_real_migration_jobs_150.csv",
        "GlobalCareer-AI-Engine/data/new_outreach_log.csv"
    ]

    print(f"Updating phone number ({phone}) across outreach databases and logs...")

    for fpath in files_to_update:
        if not os.path.exists(fpath):
            continue

        with open(fpath, mode="r", encoding="utf-8") as f:
            lines = f.readlines()

        updated_lines = []
        for i, line in enumerate(lines):
            if i == 0:
                if "Phone" not in line.strip():
                    line = line.strip() + ",Candidate_Phone\n"
                updated_lines.append(line)
            else:
                line = line.strip()
                if line and not line.endswith(phone):
                    line = line + f",{phone}"
                updated_lines.append(line + "\n")

        with open(fpath, mode="w", encoding="utf-8") as f:
            f.writelines(updated_lines)

        print(f"Updated: {fpath}")

if __name__ == "__main__":
    update_phone_in_files()
