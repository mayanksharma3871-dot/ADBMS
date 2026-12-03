"""
CartNova: Online Shopping Management System (ADBMS Capstone Project)
File: scripts/package_submission.py

Assembles the complete ready-to-upload submission directory `Name_RollNo/` and
compressed archive `Name_RollNo.zip` inside the project root, containing:
  - Name_RollNo_Report.docx
  - Name_RollNo_Report.pdf
  - Name_RollNo_Presentation.pptx
  - README_Submission.txt
  - sql/, mongodb/, diagrams/, screenshots/, app/
"""

import os
import shutil
import zipfile

PROJ_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUB_DIR = os.path.join(PROJ_ROOT, "Name_RollNo")
ZIP_PATH = os.path.join(PROJ_ROOT, "Name_RollNo.zip")


def copy_tree_clean(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.log"))


def main():
    os.makedirs(SUB_DIR, exist_ok=True)
    for folder in ["sql", "mongodb", "diagrams", "screenshots", "app"]:
        copy_tree_clean(os.path.join(PROJ_ROOT, folder), os.path.join(SUB_DIR, folder))

    readme_txt = os.path.join(SUB_DIR, "README_Submission.txt")
    with open(readme_txt, "w", encoding="utf-8") as f:
        f.write(
            "CartNova: Online Shopping Management System — ADBMS Capstone Project\n"
            "====================================================================\n\n"
            "Before uploading to Google Drive, replace 'Name_RollNo' in filenames with your\n"
            "actual Name and Roll Number (e.g., Rahul_Sharma_23.zip or Rahul_Sharma_23.pdf).\n\n"
            "Included Deliverables:\n"
            "  1. Name_RollNo_Report.docx & Name_RollNo_Report.pdf  (Full Project Report)\n"
            "  2. Name_RollNo_Presentation.pptx                     (12-Slide Presentation)\n"
            "  3. sql/                                              (MySQL 8.0 DDL, Data, Queries, Benchmarks)\n"
            "  4. mongodb/                                          (MongoDB 9.0 Setup, Pipelines, Benchmarks)\n"
            "  5. diagrams/                                         (ER Diagram, Schema, Charts & Logs)\n"
            "  6. screenshots/                                      (4 Live Dashboard Screenshots)\n"
            "  7. app/                                              (Flask + HTML5 Polyglot Web Application)\n"
        )

    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(SUB_DIR):
            for fname in files:
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, PROJ_ROOT)
                zf.write(full, rel)

    print("Created submission package:", ZIP_PATH, f"({os.path.getsize(ZIP_PATH):,} bytes)")


if __name__ == "__main__":
    main()
