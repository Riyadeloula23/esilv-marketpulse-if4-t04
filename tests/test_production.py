from src.app.dashboard import create_app
from src.app.production import build_report, load_dataset


def test_production_dashboard():
    app = create_app(load_dataset, build_report, preview=False)
    client = app.server.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/_dash-layout").status_code == 200


def test_production_demo_report():
    dataset = load_dataset("demo")
    report = build_report(dataset.prices)
    assert not report.base100.empty
    assert len(report.metrics) == 3
