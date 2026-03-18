import subprocess
import sys

steps = [
    ("Ingestion", "pipeline/ingest.py"),
    ("Transformation", "pipeline/transform.py"),
    ("Quality Checks","pipeline/quality.py")
]

if __name__ == "__main__":
    print(f"\nStarting ETL pipeline...\n{'='*40}")
    print(f"Boston Housing Data ETL Pipeline\n{'='*40}")
    print(f"Pipeline steps:")

    for step_name, script in steps:
        print(f"\n>>> {step_name} Step")
        result = subprocess.run([sys.executable, script])

        if result.returncode !=0:
            print(f"Error in {step_name} step. Exiting pipeline.")
            sys.exit(1)

    print("\n" + "="*30)
    print("ETL Pipeline completed successfully!")
    print("="*30)