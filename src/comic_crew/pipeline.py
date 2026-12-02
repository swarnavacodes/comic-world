"""End-to-end canonical finalisation stage.

Ordering matters:

1. Audit the incoming draft so mechanical issues are recorded.
2. Rebuild every prompt from canonical references (provider-specific).
3. Re-audit the repaired script and merge findings.
4. Build the separate lettering/page-assembly plan.
"""

from __future__ import annotations

from typing import Optional, Sequence

from . import config
from .page import build_page_assembly
from .prompts import assemble_all_prompts, get_provider
from .qa import PROMPT_CATEGORIES, audit_and_fix, audit_script, merge_qa_reports
from .schemas import ComicScriptOutput, QAFinding, QAReport


def _mark_prompt_fixes(report: QAReport) -> None:
    for finding in report.findings:
        if finding.category in PROMPT_CATEGORIES:
            finding.auto_fixed = True


def finalize_script(
    script: ComicScriptOutput,
    *,
    provider: Optional[str] = None,
    include_lettering: Optional[bool] = None,
    expected_panels: Optional[int] = None,
    extra_findings: Optional[Sequence[QAFinding]] = None,
    auto_fix: bool = True,
) -> ComicScriptOutput:
    """Apply canonical prompt assembly, QA, and page assembly to a draft."""
    provider_name = provider or config.DEFAULT_PROMPT_PROVIDER
    provider_config = get_provider(provider_name)
    lettering_in_image = (
        config.LETTERING_IN_IMAGE if include_lettering is None else include_lettering
    )

    draft_report = audit_script(script, expected_panels=expected_panels)
    _mark_prompt_fixes(draft_report)
    if lettering_in_image:
        draft_report.findings = [
            finding
            for finding in draft_report.findings
            if finding.category != "prompt_lettering"
        ]

    working = assemble_all_prompts(
        script,
        provider=provider_config,
        include_lettering=lettering_in_image,
    )
    working, repaired_report = audit_and_fix(
        working,
        expected_panels=expected_panels,
        auto_fix=auto_fix,
        provider_lettering_supported=lettering_in_image,
    )

    merged = merge_qa_reports(draft_report, repaired_report)
    if extra_findings:
        merged = merge_qa_reports(merged, QAReport(findings=list(extra_findings)))

    working.page_assembly = build_page_assembly(working, provider=provider_config)
    working.qa_report = merged
    return working
