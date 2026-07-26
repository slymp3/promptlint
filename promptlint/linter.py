from dataclasses import dataclass
from .rules import ALL_RULES, Finding


@dataclass
class LintReport:
    score: int
    findings: list[Finding]

    def to_text(self) -> str:
        lines = [f"promptlint score: {self.score}/100"]
        if not self.findings:
            lines.append("  no issues found — looks solid.")
        for f in sorted(self.findings, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x.severity]):
            lines.append(f"  [{f.severity:6}] {f.rule}: {f.message}")
        return "\n".join(lines)


def lint(prompt_text: str) -> LintReport:
    findings = [f for rule in ALL_RULES if (f := rule(prompt_text)) is not None]
    score = max(0, 100 - sum(f.points for f in findings))
    return LintReport(score=score, findings=findings)
