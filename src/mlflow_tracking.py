from pathlib import Path
import subprocess
import mlflow

PROJECT = Path(__file__).resolve().parents[1]
MLFLOW_DB = PROJECT / "mlflow.db"

def log_run(run_name, params, metrics, artifact_paths=None):
    mlflow.set_tracking_uri(f"sqlite:///{MLFLOW_DB.as_posix()}")
    mlflow.set_experiment("CivicPulse Forecasting")

    try:
        git_commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=PROJECT,
            text=True
        ).strip()
    except Exception:
        git_commit = "unknown"

    with mlflow.start_run(run_name=run_name):
        mlflow.log_params(params)
        mlflow.log_param("git_commit", git_commit)
        mlflow.set_tag("git_commit", git_commit)

        mlflow.log_metrics(metrics)

        for file_path in artifact_paths or []:
            file_path = Path(file_path)
            if file_path.exists():
                mlflow.log_artifact(str(file_path))

    print(f"MLflow logged: {run_name} | Git commit: {git_commit}")
