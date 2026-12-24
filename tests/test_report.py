"""The exported report has to be complete, honest about what it is, and consistent with the data."""

import io
import zipfile

import pytest

from riskcase import report, risk
from riskcase.ai_review import build_ai_review
from riskcase.summary import build_summary, to_page


@pytest.fixture(scope="module")
def blocks():
    return report.build_report()


def test_every_format_says_what_it_is(blocks):
    assert "not an audit" in report.to_markdown(blocks)
    assert "not an audit" in report.to_html(blocks)
    document = zipfile.ZipFile(io.BytesIO(report.to_word(blocks))).read("word/document.xml").decode("utf-8")
    assert "not an audit" in document


def test_every_risk_and_action_is_in_the_report(blocks):
    text = report.to_markdown(blocks)
    register = risk.load_register()
    for risk_id in register["risk_id"]:
        assert f"### {risk_id} " in text
    for action_id in risk.load_actions(register)["action_id"]:
        assert f"| {action_id} |" in text


def test_the_saved_report_is_up_to_date(blocks):
    saved = (report.settings.ROOT / "docs" / "grc-assessment.md").read_text(encoding="utf-8")
    assert saved == report.to_markdown(blocks), "Run: python -m riskcase.report"


def test_the_saved_ai_review_is_up_to_date():
    saved = (report.settings.ROOT / "docs" / "ai-governance.md").read_text(encoding="utf-8")
    assert saved == report.to_markdown(build_ai_review()), "Run: python -m riskcase.report"


def test_the_saved_one_page_summary_is_up_to_date():
    saved = (report.settings.ROOT / "docs" / "one-page-summary.md").read_text(encoding="utf-8")
    assert saved == report.to_markdown(build_summary()), "Run: python -m riskcase.report"
    assert report.CREDIT in saved and report.CREDIT in to_page()


def test_dashboard_progress_reaches_the_report():
    register = risk.load_register()
    done = {a: "Done" for a in risk.load_actions(register)["action_id"]}
    text = report.to_markdown(report.build_report(done))
    assert f"Right now that is {len(register)} of {len(register)}." in text


def test_html_escapes_what_it_is_given():
    page = report.to_html([("p", "<script>alert(1)</script>")])
    assert "<script>" not in page
