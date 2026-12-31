import subprocess
import sys


def run_psql(sql: str) -> str:
    cmd = [
        "kubectl", "exec", "-i", "-n", "tow-dispatch", "deploy/postgres", "--",
        "psql", "-U", "towadmin", "-d", "towdispatch", "-t", "-A", "-c", sql
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def run_check():
    print("=== [SMOKE TEST] PostgreSQL (towdispatch) ===")
    try:
        version = run_psql("SELECT version();").split(",")[0]
        print(f"  [PASS] Connected -> {version}")

        expected_tables = ["trucks", "jobs", "job_events"]
        for table in expected_tables:
            count = run_psql(f"SELECT COUNT(*) FROM {table};")
            print(f"  [PASS] Table '{table}' exists -> {count} rows")

        sample = run_psql("SELECT plate_number || ' (' || truck_type || ' - ' || status || ')' FROM trucks LIMIT 2;")
        if sample:
            print(f"  [INFO] Sample trucks:\n         " + "\n         ".join(sample.splitlines()))

        print("RESULT: PASS\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  [FAIL] psql error: {e.stderr.strip()}")
        print("  [TIP]  Check pod status: kubectl get pods -n tow-dispatch")
        print("RESULT: FAIL\n")
        return False
    except Exception as e:
        print(f"  [FAIL] {e}")
        print("RESULT: FAIL\n")
        return False


if __name__ == "__main__":
    sys.exit(0 if run_check() else 1)
