"""CSV contract and dashboard recovery regressions for Week 10."""

import csv
from io import BytesIO, StringIO
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from career_intelligence import data
from career_intelligence.data import DataValidationError, REQUIRED_COLUMNS, load_csv

ROOT = Path(__file__).resolve().parents[1]


def encode(rows, newline="\n", columns=REQUIRED_COLUMNS):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator=newline, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


@pytest.mark.parametrize("newline", ["\n", "\r\n", "\r"], ids=["LF", "CRLF", "CR"])
def test_record_separators_preserve_quotes_unicode_and_literal_na(row, newline):
    expected = dict(row, title='Developer, "Platform"', company="München 東京", data_source="NA")
    result = load_csv(encode([expected], newline))
    assert result.input_rows == 1 and result.dropped_rows == 0
    actual = result.jobs.iloc[0]
    assert actual.title == expected["title"] and actual.company == expected["company"]
    assert actual.data_source == "NA"
    assert actual.salary_mid_usd == 90000


@pytest.mark.parametrize("newline", ["\n", "\r\n", "\r"], ids=["LF", "CRLF", "CR"])
def test_multiline_fields_preserve_text_and_logical_audit_records(row, newline):
    first = dict(row, title="Backend\nDeveloper", company="Example\r\nResearch")
    result = load_csv(encode([first, dict(row, title="Duplicate"), dict(row, job_id="B", title="")], newline))
    assert result.jobs.title.tolist() == ["Backend\nDeveloper"]
    assert result.jobs.company.tolist() == ["Example\r\nResearch"]
    assert result.jobs.source_row.tolist() == [2]
    assert result.input_rows == 3 and result.dropped_rows == 2
    assert set(result.issues.csv_record) == {3, 4}


def test_normalized_duplicate_headers_are_rejected(row):
    raw = encode([dict(row, **{" JOB_ID ": "B"})], columns=(*REQUIRED_COLUMNS, " JOB_ID "))
    with pytest.raises(DataValidationError, match="unique"):
        load_csv(raw)


def test_extra_multiline_column_is_ignored_without_shifting_fields(row):
    raw = encode([dict(row, notes='Line 1, "quoted"\nLine 2')], columns=(*REQUIRED_COLUMNS, "notes"))
    jobs = load_csv(raw).jobs
    assert "notes" not in jobs
    assert jobs.job_id.tolist() == ["A"] and jobs.salary_mid_usd.tolist() == [90000]


@pytest.mark.parametrize("bom", [False, True])
def test_final_record_does_not_require_terminating_newline(row, bom):
    raw = encode([dict(row, company="Café")]).rstrip(b"\n")
    if bom:
        raw = b"\xef\xbb\xbf" + raw
    assert load_csv(raw).jobs.company.tolist() == ["Café"]


@pytest.mark.parametrize("as_path", [False, True], ids=["bytes", "path"])
def test_exact_byte_limit_is_inclusive(row, monkeypatch, tmp_path, as_path):
    raw = encode([row])
    monkeypatch.setattr(data, "MAX_BYTES", len(raw))
    source = raw
    if as_path:
        source = tmp_path / "jobs.csv"
        source.write_bytes(raw)
    assert load_csv(source).input_rows == 1
    monkeypatch.setattr(data, "MAX_BYTES", len(raw) - 1)
    with pytest.raises(DataValidationError, match="10 MiB"):
        load_csv(source)


def test_row_limit_counts_multiline_records_not_physical_lines(row, monkeypatch):
    monkeypatch.setattr(data, "MAX_ROWS", 1)
    multiline = dict(row, title="Backend\nDeveloper\nPlatform")
    assert load_csv(encode([multiline])).input_rows == 1
    with pytest.raises(DataValidationError, match="row limit"):
        load_csv(encode([multiline, dict(row, job_id="B")]))


@pytest.mark.parametrize("case", ["ragged", "quotes", "encoding", "null"])
def test_invalid_upload_hides_stale_results_and_recovers(row, monkeypatch, case):
    valid = encode([dict(row, job_id="RECOVERED")])
    invalid = {
        "ragged": valid + b"short,row\n",
        "quotes": valid + b'"unterminated',
        "encoding": b"\xff",
        "null": valid + b"\x00",
    }[case]
    state = {"raw": invalid}
    monkeypatch.setattr(st, "file_uploader", lambda *args, **kwargs: BytesIO(state["raw"]))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    app.text_input(key="filter_query").set_value("Backend").run()
    app.radio(key="data_source").set_value("Upload CSV").run()
    assert not app.exception
    assert any("Unable to load this dataset" in error.value for error in app.error)
    assert len(app.metric) == 0 and len(app.get("plotly_chart")) == 0
    assert not any(button.label == "Download current view (ZIP)" for button in app.get("download_button"))
    state["raw"] = valid
    app.run()
    assert not app.exception and not app.error
    assert app.metric[0].value == "1" and app.metric[1].value == "$90,000"
    assert app.text_input(key="filter_query").value == ""
    app.radio(key="data_source").set_value("Sample data").run()
    assert not app.exception and app.metric[0].value == "300"


def test_carriage_return_upload_renders_dashboard(row, monkeypatch):
    raw = encode([row, dict(row, job_id="B", salary_min="", salary_max="")], "\r")
    monkeypatch.setattr(st, "file_uploader", lambda *args, **kwargs: BytesIO(raw))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    app.radio(key="data_source").set_value("Upload CSV").run()
    assert not app.exception and not app.error
    assert app.metric[0].value == "2" and app.metric[1].value == "$90,000"
    assert app.metric[2].value == "50.0%"
